# ADLSCA

An independent research project by Ahmed H. Rashed on memory for neural networks.

**Uno** is a self-organising memory bank on top of a language model (Qwen2.5-0.5B). However, I plan on changing it to a Gemma model.
- Website: https://arashed21958.github.io/ADLSCA/
- Uno code and usage: [code/uno](code/uno)
- Reports: [reports](reports)

## Scope of the results

Uno was tested on invented facts, in one language and one task (fact recall), over three held-out seeds. In a follow-up on six more seeds, flat search over all stored facts was as good as or better than searching the closest slot, so v1.1 uses that flat search and the slots are not claimed to improve answers. No fresh seeds remain for a separate v1.1 run. The earlier memory bank (v4.9.3) was tested on one MNIST test.

## How it was made

The idea, the bank design and the core code are mine. An AI assistant wrote the test scripts and helped format the documentation. I designed the experiments, chose what to test, ran every experiment myself, and decided which versions to keep and which to drop. An AI assistant also designed the current look of the website and edited some of its text.

As an architect, I enjoy the use of AI as a tool, but absolutely despise using it as more than that. It is my personal view that AI is a great tool to expedite innovation, not to replace it.
As such, although my project utilized such tools, the core ideas, code, design, function, and reason are human made.
