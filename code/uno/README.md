# ADLSCA Uno - how to use it

**Release: Nightingale (v1.3.2)**, the better base of the First Light stage.

Uno is a memory bank that sits on top of a language model (Qwen2.5-0.5B).
Text goes in, becomes a key, and the bank groups it into "slots" of memory on its own: slots form, split and settle
without labels. To answer, a gate checks whether the input is close to anything stored. If it is, the 3 nearest
stored facts go into the prompt and Qwen answers from them. If not, plain Qwen answers alone, so what Qwen already
knows is never damaged.

Idea and design: Ahmed H. Rashed.

---

## Files

| File | What it is |
|---|---|
| `encoder.py` | Text to key. Always Qwen2.5-0.5B. Loads once on import. |
| `bank.py` | The bank: slots, the pool, pool decay, split, the second pass (`settle`), types, save/load. |
| `uno.py` | The system: `store()`, `calibrate()`, `answer()`, and the memory functions (v1.3). |
| `memory.json` | Made by `uno.save()`: stored facts, gate, gate examples, rules. Delete it (or `uno.clear()`) to forget. |
| `tmean.pt` | The saved centring mean. **Never delete, change or regenerate it.** Every key depends on it. |
| `bank_state.pt` | The saved bank (made by `bank.save()`). Delete it for an empty bank. |
| `frozen_settings.txt` | The settings, written down before every final run. |

Keep the files in one folder. They find each other by their own location, so it works from any folder.

---

## Quick start

```python
import uno

uno.store(["The moon Zol was discovered by Teslo.", "The dish Bayan is made mainly from rice."])
uno.calibrate(taught=["The moon Zol was discovered by", "Who discovered the moon Zol?"],
              real=["The capital of France is", "What is the capital of France?"])
print(uno.answer("Who discovered the moon Zol?"))     # -> Teslo
print(uno.answer("What is the capital of France?"))   # -> plain Qwen answers
```

Run it from a normal `.py` file. The first import is slow: two copies of Qwen load onto the GPU.
`calibrate` needs examples of both kinds; with only a couple of each, the gate is rough.

---

## The functions

**`uno.store(texts)`** encodes the texts, routes them into the bank, runs the second pass, and remembers every
stored fact for the gate. Store facts in blocks (one call per block), the way the tests do.

**`uno.calibrate(taught, real)`** sets the gate. `taught` = inputs the bank should answer, `real` = inputs it should
leave to plain Qwen. For questions and for everything else separately, it picks the distance that splits the two best.

**`uno.answer(text)`**:
1. The type: a text ending in `?` is a question, anything else is "other".
2. The gate: the distance to the nearest stored fact, on the joined key (v1.2).
   Not under the gate distance -> plain Qwen answers.
3. The 3 stored facts nearest to the input on the joined key, searched over all stored facts (flat search). Stored questions are
   skipped. This used to search only inside the closest slot, but flat search was as good or better on all 6
   fresh seeds of freeze 4 (questions 72% vs 57%), so the slots now organise the bank but are not used to answer.
4. The prompt by type: a question gets "The answer, copied word for word from the facts above:", the rest gets the
   facts and the text. Qwen answers (12 tokens, greedy).

**`bank.add(text)`** your original: returns the closest slot (or -1) and stores the text.

**`bank.save()` / `bank.load()`**: `bank.load()` runs on import.

---

## Memory (v1.3)

v1.3 adds memory around the bank, like the brain: short-term memory (the last few messages), long-term memory
(the bank) and rules (standing instructions, a skill memory next to the fact memory).
**The key, gate, search and `answer()` are not changed: the benchmark results are the same as v1.2**
(dev seed 11 checked again: 100 / 100 / 81 / 4 / 90 / 80). The memory functions were tested by hand in the chatbot
(`..\Uno Chat\chat.py`), not on a benchmark.

**`uno.remember(text, question=None, teach=True, episode=False)`** stores one fact and resets the gate. Its start (no last word)
and `question` become gate examples; `teach=False` stores it without making it a gate example; `episode=True` stores
it as a chat memory instead of a fact (used by `consolidate()`).
The gate is only reset if `calibrate()` ran once before (it reuses its `real` examples).

**`uno.hear(said, replied, used)`** adds one exchange to short-term memory (`uno.recent`, the last `SHORT = 6` messages).
Every 6 messages, `consolidate()` moves them to the bank as **episodes**:
`The user said "..." and Uno answered "...".` Short small talk ("yes?", "ok thanks") is skipped, and so are exchanges
answered from memory (`used=True`): they add nothing new, and storing them copied wrong answers back.
Episodes are kept apart from stated facts (like the brain's episodic vs. fact memory): the prompt gets the 3 nearest
facts plus the 1 nearest episode, so chat lines cannot push the facts out. With no episodes (all the benchmarks)
Uno behaves exactly as v1.2. Episodes are not gate examples: using chat lines as examples let every question through.

**v1.3.2 (Nightingale) changes (Freeze 9):**
- Episodes keep only the user's words (`The user asked "..."` / `The user said "..."`), never Uno's answers: its
  made-up answers used to come back as memories. Anything already stored as a fact is not stored again.
- The gate looks at facts only; episodes are added to the prompt once a question passes. (Stored chat questions
  let general questions through the gate.)
- **Corrections replace the old fact:** a new fact with the same words but a new last word ("my dog is called Rex"
  after "my dog is called Torol", also "no, ...") removes the old one. `uno.replaced` lists what was replaced.
  The rule is narrow on purpose: "elsa is nice" vs "elsa is mean" is not caught yet.
- **`uno.forget(text)`** removes a stored fact or episode and rebuilds the bank (short-term memory and rules stay).
- **Speed fix (2026-12-11):** adding one fact to a memory of 1,000 took 3.7 s, now 0.06 s (teaching 1,000 at once
  6.7 s -> 4.1 s). Old keys are kept instead of built again (`keys_for`, a key only depends on its own text) and
  `bank.settle` / `bank.closest_slot` check all slots at once on the GPU. Same results: every text lands in the same
  slot at the same distance, dev seed 11 and the demo are unchanged.
- **One copy of Qwen:** `encoder.py` loads the model once and `uno.py` answers with it when the names match (about 1 GB less GPU memory).

On the frozen chat test (seeds 8110-8114, against v1.3 with the same chat front end): corrections 20% -> 80%,
facts after a restart 80.0% -> 86.7%, real questions 85.0% (plain model 87.5%). Benchmarks and dev seed 11 unchanged.

**`uno.add_rule(rule)` / `uno.stop_rules(text)`**: a rule ("reply in one word until i say enough") goes into every
prompt until its stop word is said. Rules are not searched by distance like facts.

**`uno.save()` / `uno.load()` / `uno.clear()`**: memory to and from `memory.json` (or a path you give).
The bank is rebuilt from the saved facts. `load()` does not run on import, so tests always start empty.

```python
import uno
uno.load()                       # memory from last time
uno.remember("My dog is called Rex.", question="What is my dog called?")
print(uno.answer("What is my dog called?"))
uno.hear("What is my dog called?", "Rex")
```

---

## The keys

- **Normal key** (`encoder.py`): all 25 hidden states averaged, mean over the tokens (first one skipped), minus
  `tmean.pt`, length 1.
  The bank's slots use this key.
- **Subject key** (`uno.py`): who the text is about. The capitalised words that are not small words (if none, the
  content words), their word embeddings (layer 0) averaged, minus their own AG News mean, length 1.
- **Joined key** (`uno.py`, v1.2): [normal key ; subject key] at equal weight, length 1. The gate and the fact search
  use it. The normal key alone followed the wording, so on CounterFact an unrelated sentence with the same wording sat
  closer than a reworded copy of the fact; the subject half fixes that. Frozen as freeze 6.
- v1.1 used a content key (small words left out) for the question gate. The joined key replaced it.

---

## The settings

```python
bank.cutoff = 1.29     # a text joins a slot under this distance
bank.pool_min = 5      # neighbours needed in the pool to start a slot
bank.pool_age = 500    # a pooled text is dropped after this many texts without a new neighbour
bank.pool_max = 200    # hard cap on the pool (oldest go first)
bank.split_max = 50    # a slot with more texts than this splits in two, down the mean
uno.K = 3              # stored facts per prompt
```

Chosen on dev data only (seed 11) and frozen in `frozen_settings.txt`. Change them only on purpose.

---

## Results (fresh seeds 8007-8009, odd-numbered facts, frozen settings)

| Input | Plain Qwen | With Uno (mean) |
|---|---|---|
| Taught fact, exact wording | about 2% | 96% |
| Taught fact, reworded | about 1% | 86% |
| Taught fact, natural question | - | 68% (47-82%) |
| Untaught fact (should fail) | 0% | 2% |
| Real knowledge, statement | 90% | 90% |
| Real knowledge, question | 80% | 80% |

These are the closest-slot numbers. With flat search (now in `uno.py`), seeds 8010-8015 gave exact 99%,
reworded 97%, question 72%, control 2%, real 90% / 80%.

v1.2 (joined key) on dev seed 11 tied v1.1: exact 100%, reworded 100%, question 81%, control 4%, real 90% / 80%.

## Official benchmarks (held-out, 4 batches of 500 edits, frozen, gate set on the even edits, odd ones scored)

| | Plain Qwen | v1.1 | v1.2 (bench gate) | v1.2 (handwritten gate) |
|---|---|---|---|---|
| CounterFact: new fact | 19.5% | 94.6% | 98.1% | 98.9% |
| CounterFact: reworded | 23.4% | 23.5% | 62.1% | 82.1% |
| CounterFact: unrelated left alone | 78.0% | 77.7% | 75.7% | 72.7% |
| **CounterFact score** | **28.1%** | **45.5%** | **75.9%** | **83.2%** |
| zsRE: new fact | 27.8% | 96.4% | 93.5% | 93.5% |
| zsRE: reworded | 27.0% | 77.1% | 77.9% | 77.9% |
| zsRE: unrelated (same as plain = untouched) | 30.6% | 30.6% | 30.6% | 30.6% |

Edits 12000-13999 (freeze 6). Weak spot: two different facts about the same subject are hard to tell apart
(the right one is nearest 53% of the time), though it is usually still among the 3 facts in the prompt.

The gate sent every real-knowledge input to plain Qwen on all three seeds. Weak spot: on seed 8009 the gate turned
away a third of the taught questions (47%).

Tried and dropped: one LoRA adapter per slot (66% exact, real knowledge fell to 55%), blending slots, answering from
the closest slot only (flat search won), a layer-difference key and a subject key from all 25 layers (the joined key won), the Qwen rephraser, typing text by key alone (the `?` rule works better for text; the type keys stay in `bank.py` for inputs
without punctuation).

---

## Things to know

- Needs a GPU. About 2 GB: 1 GB for the encoder copy, 1 GB for the answering copy.
- `tmean.pt` must never change.
- `uno.store()` does not save the bank; call `bank.save()` yourself.
- All results are on invented facts (so Qwen could not already know them). Real-knowledge checks are 30 inputs.
- How the final test worked: 144 invented facts (4 blocks) and their questions were stored, the gate was calibrated
  on the even-numbered facts plus 20 handwritten real inputs, and the odd-numbered facts, an untaught control and
  real knowledge were graded. The test scripts are no longer in this folder.
