# ADLSCA

An independent research project by Ahmed H. Rashed on memory for neural networks.

**Uno** is a self-organising memory bank on top of a language model (Qwen2.5-0.5B). However, I plan on changing it to a Gemma model.
- Website: https://arashed21958.github.io/ADLSCA/
- Uno code and usage: [code/uno](code/uno)
- Reports: [reports](reports)

## Scope of the results

Uno was tested on invented facts, in one language and one task (fact recall), over three held-out seeds. In a follow-up on six more seeds, flat search over all stored facts was as good as or better than searching the closest slot, so v1.1 uses that flat search and the slots are not claimed to improve answers. No fresh seeds remain for a separate v1.1 run. The earlier memory bank (v4.9.3) was tested on one MNIST test.

## How it was made

The idea and the design are mine, and I wrote the main encoder and the bank's routing. An AI assistant helped write other parts of the code, including the Qwen connection, the math that joins the two keys, and the save and load functions. It also wrote the test scripts and helped with testing, the documentation and the website. I decided which versions to keep.

As an architect, I enjoy the use of AI as a tool, but absolutely despise using it as more than that. It is my personal view that AI is a great tool to expedite innovation, not to replace it.
