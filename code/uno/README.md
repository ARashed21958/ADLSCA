# ADLSCA Uno - how to use it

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
| `uno.py` | The system: `store()`, `calibrate()`, `answer()`. |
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
2. The gate: the distance to the nearest stored fact (questions on the content key, the rest on the normal key).
   Not under the gate distance -> plain Qwen answers.
3. The 3 stored facts nearest to the input, searched over all stored facts (flat search). Stored questions are
   skipped. This used to search only inside the closest slot, but flat search was as good or better on all 6
   fresh seeds of freeze 4 (questions 72% vs 57%), so the slots now organise the bank but are not used to answer.
4. The prompt by type: a question gets "The answer, copied word for word from the facts above:", the rest gets the
   facts and the text. Qwen answers (12 tokens, greedy).

**`bank.add(text)`** your original: returns the closest slot (or -1) and stores the text.

**`bank.save()` / `bank.load()`**: `bank.load()` runs on import.

---

## The keys

- **Normal key** (`encoder.py`): all 25 hidden states averaged, mean over the tokens (first one skipped), minus
  `tmean.pt`, length 1.
- **Content key** (`uno.py`, only for the question gate): the same, but question words, small words and punctuation
  are left out of the mean, and it is centred on its own news mean. It makes a question land closer to its fact.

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

The gate sent every real-knowledge input to plain Qwen on all three seeds. Weak spot: on seed 8009 the gate turned
away a third of the taught questions (47%).

Tried and dropped: one LoRA adapter per slot (66% exact, real knowledge fell to 55%), blending slots, answering from
the closest slot only (flat search won), the Qwen rephraser, typing text by key alone (the `?` rule works better for text; the type keys stay in `bank.py` for inputs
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
