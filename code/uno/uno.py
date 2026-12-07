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

#content key (only for the question gate): same as encode but skips small words and punctuation

STOP = set("""who what which when where how why whom whose does do did is are was were be been the a an of in on at by to for
from with as that this these those it its often many much every exactly mainly first""".split())

@torch.no_grad()
def content_raw(texts):
    out = []
    for i in range(0, len(texts), 32):
        b = encoder.tokenizer(texts[i:i + 32], return_tensors="pt", padding=True, truncation=True).to("cuda")
        h = torch.stack(encoder.model(**b, output_hidden_states=True).hidden_states).mean(0).float()
        mask = b["attention_mask"].clone()
        mask[:, 0] = 0
        keep = mask.clone()
        for r in range(keep.size(0)):
            for t in range(keep.size(1)):
                if keep[r, t] == 1:
                    word = encoder.tokenizer.decode([int(b["input_ids"][r, t])]).strip().lower()
                    if word in STOP or not re.search(r"[a-z0-9]", word):
                        keep[r, t] = 0
            if keep[r].sum() == 0:
                keep[r] = mask[r]   #nothing left so use all tokens
        keep = keep.unsqueeze(-1).float()
        out.append((h * keep).sum(1) / keep.sum(1).clamp(min=1))
    return torch.cat(out)

news = []
for row in load_dataset("fancyzhx/ag_news", split="train").select(range(10000, 10300)):
    news.append(row["text"])
cmean = content_raw(news).mean(0);   #like tmean but for the content key

def content_key(texts):
    key = content_raw(texts) - cmean
    return key / key.norm(dim=1, keepdim=True)


fact_keys = None    #keys of the stored facts (no questions)
fact_ckeys = None   #their content keys

def store(texts):
    global fact_keys, fact_ckeys
    keys = []
    for i in range(0, len(texts), 50):
        keys.append(encode(texts[i:i + 50]))
    keys = torch.cat(keys)
    bank.route(keys, texts, bank.cutoff, bank.pool_min, bank.bank, bank.pool)
    bank.settle(bank.bank)
    bank.splits.clear()
    #keep the facts for the gate
    k = []
    l = []
    for s in bank.bank:
        for i in range(len(s.keys)):
            if typ(s.labels[i]) == "other":
                k.append(s.keys[i])
                l.append(s.labels[i])
    fact_keys = torch.stack(k)
    fact_ckeys = content_key(l)


def distance(text):
    #distance to the nearest fact (questions use the content key)
    if typ(text) == "question":
        return (fact_ckeys - content_key([text])[0]).norm(dim=1).min().item()
    return (fact_keys - encode(text)[0]).norm(dim=1).min().item()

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
    #closest slot like add() but doesnt store
    key = encode(text)[0]
    best = -1
    best_dist = bank.cutoff
    for n in range(len(bank.bank)):
        dist = (key - bank.bank[n].key).norm().item()
        if dist < best_dist:
            best_dist = dist
            best = n
    if best == -1:
        return gen(text)
    #K nearest facts in the slot (skip questions)
    s = bank.bank[best]
    found = []
    for i in range(len(s.keys)):
        if typ(s.labels[i]) == "other":
            found.append(((s.keys[i] - key).norm().item(), s.labels[i]))
    if len(found) == 0:
        return gen(text)
    found.sort(key=lambda x: x[0])
    facts = ""
    for d, label in found[:K]:
        facts = facts + label + "\n"
    #prompt depends on the type
    if t == "question":
        return gen("Facts:\n" + facts + "\nQuestion: " + text + "\nThe answer, copied word for word from the facts above:")
    return gen("Facts:\n" + facts + "\n" + text)
