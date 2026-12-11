import re
import os
import json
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
#memory (v1.3): remember(text) one fact, hear(said, replied) short-term memory, add_rule(rule) standing instructions,
#save() / load() so it all lasts after a restart, clear() forgets everything
#v1.3.2 nightingale: episodes keep only the users words, corrections replace the old fact (forget), one copy of qwen
#speed fix: old keys are kept (keys_for) and the bank settles all slots at once, adding a fact 3.7s -> 0.06s, same results

name = "Qwen/Qwen2.5-0.5B"   #change the model here
K = 3                         #facts per prompt
gate = {"question": 9999, "other": 9999}   #set by calibrate
if name == encoder.name:
    tokenizer = encoder.tokenizer;   #same model as the encoder, so share its copy (saves about 1 GB)
    model = encoder.lm;
else:
    tokenizer = AutoTokenizer.from_pretrained(name);
    tokenizer.pad_token = tokenizer.eos_token;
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
    words = [];
    for m in re.finditer(r"[^\s.,;:!?\"()]+", text):
        words.append((m.start(), m.end(), m.group()))
    caps = [];
    for s, e, w in words:
        if w[0].isupper() and w.lower() not in STOP:
            caps.append((s, e))
    if caps:
        return caps
    spans = [];
    for s, e, w in words:
        if w.lower() not in STOP and re.search(r"[A-Za-z0-9]", w):
            spans.append((s, e))
    return spans

@torch.no_grad()
def subject_raw(texts):
    #layer 0 (word embeddings) of the subject tokens, averaged
    emb = encoder.model.get_input_embeddings()
    out = [];
    for i in range(0, len(texts), 64):
        chunk = texts[i:i + 64]
        b = encoder.tokenizer(chunk, return_tensors="pt", padding=True, truncation=True, return_offsets_mapping=True)
        offs = b["offset_mapping"];
        mask = b["attention_mask"];
        h = emb(b["input_ids"].to("cuda")).float()
        keep = torch.zeros(mask.shape)
        for r in range(len(chunk)):
            spans = subject_spans(chunk[r])
            for t in range(offs.size(1)):
                s, e = offs[r, t].tolist()
                if mask[r, t] == 1 and e > s:
                    for ss, se in spans:
                        if s < se and e > ss:
                            keep[r, t] = 1;
            if keep[r].sum() == 0:
                keep[r] = mask[r].float()   #no subject found so use all tokens but the first
                keep[r, 0] = 0;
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
    whole = [];
    for i in range(0, len(texts), 50):
        whole.append(encode(texts[i:i + 50]))
    whole = torch.cat(whole);
    return torch.cat([whole, subject_key(texts)], dim=1) * 0.5 ** 0.5   #equal weight, length 1

key_of = {}   #joined key of every text already worked out
#a key only depends on its own text (qwen, tmean and smean never change), so old keys are kept, not built again

def keys_for(texts):
    # INPUT : texts
    # OUTPUT: their joined keys, only texts not seen before go through qwen
    new = [];
    for t in texts:
        if t not in key_of and t not in new:
            new.append(t)
    if len(new) > 0:
        keys = joined_key(new)
        for i in range(len(new)):
            key_of[new[i]] = keys[i]
    out = [];
    for t in texts:
        out.append(key_of[t])
    return torch.stack(out)


fact_keys = None    #joined keys of the stored facts (no questions)
fact_labels = []    #their texts
saved_facts = []    #every text given to store, in order (to rebuild the bank after a restart)
taught_ex = []      #gate examples from the last calibrate, kept so remember() can reset the gate
real_ex = [];
episodes = []       #chat memories ("the user said .. and uno answered .."), kept apart from stated facts
ep_keys = None      #joined keys of the episodes found in the bank
ep_labels = []      #their texts, same order as ep_keys

def store(texts):
    global fact_keys, fact_labels, ep_keys, ep_labels
    for text in texts:
        saved_facts.append(text)
    keys = [];
    for i in range(0, len(texts), 50):
        keys.append(encode(texts[i:i + 50]))
    keys = torch.cat(keys)
    bank.route(keys, texts, bank.cutoff, bank.pool_min, bank.bank, bank.pool)
    bank.settle(bank.bank)
    bank.splits.clear();
    #keep the facts for the gate and the search (slots stay on the old key)
    l = [];
    e = [];
    for s in bank.bank:
        for i in range(len(s.keys)):
            if typ(s.labels[i]) == "other":
                if s.labels[i] in episodes:
                    e.append(s.labels[i])   #episodes are searched apart, so chat lines cant push out the facts
                else:
                    l.append(s.labels[i])
    if len(e) > 0:
        ep_keys = keys_for(e);   #old keys kept, only the new texts are encoded
        ep_labels = e;
    if len(l) == 0:
        return   #only questions so far, nothing to search
    fact_keys = keys_for(l);
    fact_labels = l;


def distance(text):
    #distance to the nearest fact (joined key for both types)
    #episodes dont count: stored chat questions let other general questions through the gate
    if fact_keys is None:
        return 9999
    return (fact_keys - joined_key([text])[0]).norm(dim=1).min().item()

def near(text):
    #same as distance() but keeps the key, calibrate sees the same examples again every time a fact is added
    if fact_keys is None:
        return 9999
    return (fact_keys - keys_for([text])[0]).norm(dim=1).min().item()

def calibrate(taught, real):
    # INPUT : taught = texts the bank should answer, real = texts for plain qwen
    #for each type pick the distance that splits them best
    global taught_ex, real_ex
    taught_ex = list(taught)
    real_ex = list(real)
    for t in ["other", "question"]:
        pos = [];
        neg = [];
        for text in taught:
            if typ(text) == t:
                pos.append(near(text))
        for text in real:
            if typ(text) == t:
                neg.append(near(text))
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


#memory (v1.3, benchmark results same as v1.2), like the brain: short term = last few messages, long term = the bank, rules = skill memory
#none of this changes answer() or the gate

MEMORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memory.json")
SHORT = 6       #messages kept in short-term memory, also how often they move to the bank
recent = []     #short-term memory [(who, text)], who = "user" or "uno"
pending = []    #messages not yet moved to the bank
rules = []      #standing instructions [{"rule": ..., "until": stop word or None}]
SMALL_TALK = set("hi hello hey thanks thank ok okay yes no yeah nope lol bye cool nice sure please sorry correct good".split())


def small_talk(text):
    # INPUT : text
    # OUTPUT: True if its too short to keep ("yes?", "ok thanks"), a longer "no your name is uno" is kept
    words = text.lower().split()
    if len(words) < 3:
        return True
    return len(words) < 4 and words[0].strip(",.!?") in SMALL_TALK


CORRECT = set("no nope nah actually wrong not".split())   #words that start a correction
replaced = []   #facts the last remember() replaced (for showing it)


def core(text):
    # INPUT : a stored text, maybe wrapped like  The user said: "no, my dog is called Rex".
    # OUTPUT: its words, lowercase, without the wrapper and leading correction words
    if text.count("\"") >= 2:
        text = text[text.index("\"") + 1:text.rindex("\"")]
    words = [];
    for w in text.lower().replace(",", " ").split():
        w = w.strip(".!?")
        if len(w) > 0:
            words.append(w)
    while len(words) > 0 and words[0] in CORRECT:
        words = words[1:]
    return words


def same_but_last(a, b):
    #same fact with a new value: same words except the last one ("my dog is called rex" / "my dog is called torol")
    if len(a) != len(b) or len(a) < 3:
        return False
    for i in range(len(a) - 1):
        if a[i] != b[i]:
            return False
    return a[-1] != b[-1]


def forget(text):
    # INPUT : a stored fact or episode
    # OUTPUT: True if it was there
    #the bank is rebuilt without it (short-term memory and rules stay)
    global fact_keys, fact_labels, saved_facts, taught_ex, ep_keys, ep_labels
    if text not in saved_facts:
        return False
    keep = [];
    for t in saved_facts:
        if t != text:
            keep.append(t)
    words = text.rstrip(".").split()
    start = " ".join(words[:-1])
    ex = [];
    for t in taught_ex:
        if t != text and t != start:
            ex.append(t)
    taught_ex = ex
    if text in episodes:
        episodes.remove(text)
    bank.bank.clear();
    bank.pool.clear();
    bank.splits.clear();
    bank.seen = 0;
    fact_keys = None;
    fact_labels = [];
    ep_keys = None;
    ep_labels = [];
    saved_facts = [];
    if len(keep) > 0:
        store(keep)
    if len(real_ex) > 0:
        calibrate(taught_ex, real_ex)
    save()
    return True


def remember(text, question=None, teach=True, episode=False):
    # INPUT : one fact, question = a question it answers (helps the gate), teach = use it as a gate example,
    #         episode = a chat memory, not a stated fact
    # OUTPUT: True if stored, False if already known
    #stores it and resets the gate, a fact with a new value replaces the old one (updating)
    text = text.strip()
    if text in fact_labels or text in episodes:
        return False   #already known
    replaced.clear()
    if not episode:
        new = core(text)
        old = [];
        for t in saved_facts:
            if t not in episodes and same_but_last(core(t), new):
                old.append(t)
        for t in old:
            forget(t)
            replaced.append(t)
    if episode:
        episodes.append(text)
    store([text])
    if teach:
        taught_ex.append(text)
        words = text.rstrip(".").split()
        if len(words) > 2:
            taught_ex.append(" ".join(words[:-1]))   #its start, like "The moon Zol was discovered by"
        if question:
            taught_ex.append(question)
    if len(real_ex) > 0:
        calibrate(taught_ex, real_ex)
    save()
    return True


def hear(said, replied, used=False):
    # INPUT : what the user said, what uno replied, used = the reply came from memory
    # OUTPUT: how many exchanges moved to the bank (0 most of the time)
    #every SHORT messages short term moves to the bank
    recent.append(("user", said));
    recent.append(("uno", replied));
    pending.append((said, replied, used));   #one exchange = 2 messages
    del recent[:-SHORT]   #older messages leave short-term memory
    if len(pending) * 2 >= SHORT:
        return consolidate()
    return 0


def consolidate():
    # OUTPUT: how many exchanges were stored
    #short term to long term, each exchange becomes one episode (small talk skipped)
    #only the users words are kept: uno's own answers can be made up, and kept they came back as memories
    added = 0
    for said, got, used in pending:
        said = said.replace("\n", " ").strip()
        if small_talk(said):
            continue
        if used:
            continue   #answered from memory, nothing new
        known = False
        for f in fact_labels:
            if "\"" + said.rstrip("!. ") + "\"" in f:
                known = True   #already stored as a fact
        if known:
            continue
        if typ(said) == "question":
            text = "The user asked \"" + said + "\"."
        else:
            text = "The user said \"" + said + "\"."
        #not a gate example, chat lines as examples let every question in
        if remember(text, teach=False, episode=True):
            added += 1
    pending.clear()
    return added


def add_rule(rule):
    # INPUT : an instruction ("reply in one word until i say enough")
    # OUTPUT: its stop word, or None if it has none
    until = None
    if "until i say " in rule.lower():
        until = rule.lower().split("until i say ", 1)[1].split()[0].strip("\"'.,!")
    rules.append({"rule": rule, "until": until})
    save()
    return until


def stop_rules(text):
    # INPUT : what the user said
    # OUTPUT: the rules that ended (a rule ends when its stop word is said)
    words = text.lower().replace(",", " ").replace(".", " ").replace("!", " ").split()
    ended = []
    i = 0
    while i < len(rules):
        if rules[i]["until"] and rules[i]["until"] in words:
            ended.append(rules[i]["rule"])
            del rules[i]
        else:
            i += 1
    if len(ended) > 0:
        save()
    return ended


def rules_text():
    #rules for the prompt
    if len(rules) == 0:
        return ""
    t = "Rules for every reply:\n"
    for r in rules:
        t = t + "- " + r["rule"] + "\n"
    return t + "\n"


def recent_text():
    #short term memory for the prompt
    t = ""
    for who, text in recent:
        if who == "user":
            t = t + "User: " + text + "\n"
        else:
            t = t + "Uno: " + text + "\n"
    if len(t) > 0:
        t = t + "\n"
    return t


def save(path=None):
    # INPUT : file (default memory.json next to uno.py)
    #facts, gate, gate examples and rules are saved, the bank is rebuilt from the facts on load
    global MEMORY
    if path:
        MEMORY = path
    state = {"facts": saved_facts, "episodes": episodes, "taught": taught_ex, "real": real_ex, "gate": gate, "rules": rules}
    with open(MEMORY, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1)


def empty():
    #empty everything in memory (files are not touched)
    global fact_keys, fact_labels, saved_facts, taught_ex, real_ex, episodes, ep_keys, ep_labels
    bank.bank.clear();
    bank.pool.clear();
    bank.splits.clear();
    bank.seen = 0;
    fact_keys = None;
    fact_labels = [];
    episodes = [];
    ep_keys = None;
    ep_labels = [];
    saved_facts = [];
    taught_ex = [];
    real_ex = [];
    rules.clear();
    recent.clear();
    pending.clear();
    key_of.clear();
    gate["question"] = 9999;
    gate["other"] = 9999;


def load(path=None):
    # INPUT : file (default memory.json next to uno.py)
    #rebuilds the bank, the gate and the rules, call it yourself (not on import, so tests start empty)
    global MEMORY, taught_ex, real_ex
    if path:
        MEMORY = path
    empty()
    if not os.path.exists(MEMORY):
        return
    with open(MEMORY, encoding="utf-8") as f:
        state = json.load(f)
    if "episodes" in state:
        for t in state["episodes"]:
            episodes.append(t)   #before store, so they go back to the episode list
    if len(state["facts"]) > 0:
        store(state["facts"])
    taught_ex = state["taught"]
    real_ex = state["real"]
    gate["question"] = state["gate"]["question"]
    gate["other"] = state["gate"]["other"]
    for r in state["rules"]:
        rules.append(r)


def clear():
    #forget everything, also in the file
    empty()
    save()


@torch.no_grad()
def gen(prompt):
    prompt = rules_text() + recent_text() + prompt   #both empty unless the memory above is used
    ids = tokenizer(prompt, return_tensors="pt").input_ids.to("cuda")
    out = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=12, do_sample=False, pad_token_id=tokenizer.pad_token_id);
    return tokenizer.decode(out[0, ids.size(1):], skip_special_tokens=True);

def answer(text):
    t = typ(text)
    if distance(text) >= gate[t]:
        return gen(text)   #not close so plain qwen
    #K nearest facts out of all stored facts (flat search beat the closest slot, freeze 4)
    key = joined_key([text])[0]
    facts = ""
    if fact_keys is not None:
        dist = (fact_keys - key).norm(dim=1)
        near = dist.argsort()[:K]
        for i in near:
            facts = facts + fact_labels[i] + "\n"
    #plus the 1 nearest episode, if there are any (none in the benchmarks, so they are unchanged)
    if ep_keys is not None:
        i = (ep_keys - key).norm(dim=1).argmin()
        facts = facts + ep_labels[i] + "\n"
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
