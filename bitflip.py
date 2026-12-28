"""Flip single bits in a model's weights and see what happens.

A bf16 weight is 16 bits: 1 sign bit (15), 8 exponent bits (14..7) and 7 mantissa bits (6..0).
`flip(model, name, index, bit)` XORs one bit in place; calling it again undoes it.
"""

import os
import struct

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = os.environ.get("BITFLIP_MODEL", "Qwen/Qwen3-1.7B")


def load(device=os.environ.get("BITFLIP_DEVICE", "cuda")):
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, use_kernels=False).to(device).eval()
    return tok, model


def weights(model):
    """Every distinct weight tensor (tied tensors counted once)."""
    seen, out = set(), []
    for name, p in model.named_parameters():
        if p.data_ptr() in seen:
            continue
        seen.add(p.data_ptr())
        out.append((name, p))
    return out


def flip(model, name, index, bit):
    """XOR one bit of one bf16 weight in place. Returns (old value, new value). Flipping twice restores it."""
    p = dict(model.named_parameters())[name]
    raw = p.data.view(torch.int16).view(-1)
    old = p.data.view(-1)[index].item()
    raw[index] ^= torch.tensor(1 << bit if bit < 15 else -(1 << 15), dtype=torch.int16, device=raw.device)
    return old, p.data.view(-1)[index].item()


def bits(value):
    """The 16 bits of a bf16 value as a string, sign first."""
    (u,) = struct.unpack(">I", struct.pack(">f", value))
    return format(u >> 16, "016b")


def chat_ids(tok, question, device):
    text = tok.apply_chat_template([{"role": "user", "content": question}], tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)
    return tok(text, return_tensors="pt").input_ids.to(device)


@torch.no_grad()
def generate(model, tok, question, max_new_tokens=60):
    """Greedy answer, token by token, as a list of strings (so the video can replay it)."""
    ids = chat_ids(tok, question, model.device)
    out = model.generate(ids, max_new_tokens=max_new_tokens, do_sample=False, temperature=None, top_p=None,
                         top_k=None, pad_token_id=tok.eos_token_id)
    new = out[0, ids.shape[1]:].tolist()
    pieces, prev = [], ""
    for i in range(1, len(new) + 1):  # decode prefixes so multi-token characters come out whole
        s = tok.decode(new[:i], skip_special_tokens=True)
        pieces.append(s[len(prev):])
        prev = s
    return pieces
