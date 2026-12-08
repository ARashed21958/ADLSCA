import re
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from datasets import load_dataset
import bank
import encoder
from encoder import encode

#adlsca uno: store texts in the bank then answer from it
#store(texts) puts texts in the bank
#calibrate(taught, real) sets the gate
#answer(text) uses the bank if its close, if not plain qwen

name = "Qwen/Qwen2.5-0.5B"   #change the model here
K = 3                         #facts per prompt
gate = {"question": 9999, "other": 9999}   #set by calibrate
tokenizer = AutoTokenizer.from_pretrained(name);
tokenizer.pad_token = tokenizer.eos_token
model = AutoModelForCausalLM.from_pretrained(name).to("cuda").eval();


def typ(text):
    #ends in ? = question, anything else = other
    if text.strip().endswith("?"):
        return "question"
    return "other"

#v1.2 joined key = [whole sentence key ; subject key] (freeze 6)
#whole key says what is said, subject key says who its about

STOP = set("""who what which when where how why whom whose does do did is are was were be been the a an of in on at by to for
from with as that this these those it its often many much every exactly mainly first""".split())

def subject_spans(text):
    #subject words = capitalised words not in STOP, if none then content words
    words = []
    for m in re.finditer(r"[^\s.,;:!?\"()]+", text):
        words.append((m.start(), m.end(), m.group()))
    caps = []
    for s, e, w in words:
        if w[0].isupper() and w.lower() not in STOP:
            caps.append((s, e))
    if caps:
        return caps
    spans = []
    for s, e, w in words:
        if w.lower() not in STOP and re.search(r"[A-Za-z0-9]", w):
            spans.append((s, e))
    return spans

@torch.no_grad()
def subject_raw(texts):
    #layer 0 (word embeddings) of the subject tokens, averaged
    emb = encoder.model.get_input_embeddings()
    out = []
    for i in range(0, len(texts), 64):
        chunk = texts[i:i + 64]
        b = encoder.tokenizer(chunk, return_tensors="pt", padding=True, truncation=True, return_offsets_mapping=True)
        offs = b["offset_mapping"]
        mask = b["attention_mask"]
        h = emb(b["input_ids"].to("cuda")).float()
        keep = torch.zeros(mask.shape)
        for r in range(len(chunk)):
            spans = subject_spans(chunk[r])
            for t in range(offs.size(1)):
                s, e = offs[r, t].tolist()
                if mask[r, t] == 1 and e > s:
                    for ss, se in spans:
                        if s < se and e > ss:
                            keep[r, t] = 1
            if keep[r].sum() == 0:
                keep[r] = mask[r].float()   #no subject found so use all tokens but the first
                keep[r, 0] = 0
        keep = keep.to("cuda").unsqueeze(-1)
        out.append((h * keep).sum(1) / keep.sum(1).clamp(min=1))
    return torch.cat(out)

news = []
for row in load_dataset("fancyzhx/ag_news", split="train").select(range(10000, 10300)):
    news.append(row["text"])
smean = subject_raw(news).mean(0);   #like tmean but for the subject key

def subject_key(texts):
    key = subject_raw(texts) - smean
    return key / key.norm(dim=1, keepdim=True)

def joined_key(texts):
    whole = []
    for i in range(0, len(texts), 50):
        whole.append(encode(texts[i:i + 50]))
    whole = torch.cat(whole)
    return torch.cat([whole, subject_key(texts)], dim=1) * 0.5 ** 0.5   #equal weight, length 1


fact_keys = None    #joined keys of the stored facts (no questions)
fact_labels = []    #their texts

def store(texts):
    global fact_keys, fact_labels
    keys = []
    for i in range(0, len(texts), 50):
        keys.append(encode(texts[i:i + 50]))
    keys = torch.cat(keys)
    bank.route(keys, texts, bank.cutoff, bank.pool_min, bank.bank, bank.pool)
    bank.settle(bank.bank)
    bank.splits.clear()
    #keep the facts for the gate and the search (slots stay on the old key)
    l = []
    for s in bank.bank:
        for i in range(len(s.keys)):
            if typ(s.labels[i]) == "other":
                l.append(s.labels[i])
    fact_keys = joined_key(l)
    fact_labels = l


def distance(text):
    #distance to the nearest fact (joined key for both types)
    return (fact_keys - joined_key([text])[0]).norm(dim=1).min().item()

def calibrate(taught, real):
    # INPUT : taught = texts the bank should answer, real = texts for plain qwen
    #for each type pick the distance that splits them best
    for t in ["other", "question"]:
        pos = []
        neg = []
        for text in taught:
            if typ(text) == t:
                pos.append(distance(text))
        for text in real:
            if typ(text) == t:
                neg.append(distance(text))
        pos = torch.tensor(pos)
        neg = torch.tensor(neg)
        cands = torch.cat([pos, neg]).sort().values
        best = -1
        for i in range(len(cands) - 1):
            cut = (cands[i] + cands[i + 1]).item() / 2
            score = ((pos < cut).float().mean() + (neg >= cut).float().mean()).item() / 2
            if score > best:
                best = score
                gate[t] = cut


@torch.no_grad()
def gen(prompt):
    ids = tokenizer(prompt, return_tensors="pt").input_ids.to("cuda")
    out = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=12, do_sample=False, pad_token_id=tokenizer.pad_token_id);
    return tokenizer.decode(out[0, ids.size(1):], skip_special_tokens=True);

def answer(text):
    t = typ(text)
    if distance(text) >= gate[t]:
        return gen(text)   #not close so plain qwen
    #K nearest facts out of all stored facts (flat search beat the closest slot, freeze 4)
    key = joined_key([text])[0]
    dist = (fact_keys - key).norm(dim=1)
    near = dist.argsort()[:K]
    facts = ""
    for i in near:
        facts = facts + fact_labels[i] + "\n"
    #prompt depends on the type
    if t == "question":
        return gen("Facts:\n" + facts + "\nQuestion: " + text + "\nThe answer, copied word for word from the facts above:")
    return gen("Facts:\n" + facts + "\n" + text)



if __name__ == "__main__":
    #example, only runs when this file is run directly (not on import)
    store(["The moon Zol was discovered by Teslo.", "The dish Bayan is made mainly from rice."])
    calibrate(taught=["The moon Zol was discovered by", "Who discovered the moon Zol?"],
              real=["The capital of France is", "What is the capital of France?"])
    print(answer("Who discovered the moon Zol?"))
    print(answer("What is the capital of France?"))