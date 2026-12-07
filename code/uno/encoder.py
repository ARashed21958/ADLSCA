import os
import torch 
from transformers import AutoTokenizer, AutoModel

here = os.path.dirname(os.path.abspath(__file__))
name = "Qwen/Qwen2.5-0.5B"
tokenizer = AutoTokenizer.from_pretrained(name);
model = AutoModel.from_pretrained(name).to("cuda").eval();
tmean = torch.load(os.path.join(here, "tmean.pt")).cuda();

@torch.no_grad()
def encode(text):
    if isinstance(text, str):
        text = [text];
    batch = tokenizer(text, return_tensors="pt", padding=True, truncation=True).to("cuda")
    tokenizer.pad_token = tokenizer.eos_token
    hs = model(**batch, output_hidden_states=True).hidden_states
    h = torch.stack(hs).mean(0).float()
    mask = batch["attention_mask"].clone()
    mask[:, 0] = 0
    mask = mask.unsqueeze(-1).float()
    key = (h * mask).sum(1) / mask.sum(1).clamp(min=1)
    key = key - tmean
    return key / key.norm(dim=1, keepdim=True)


