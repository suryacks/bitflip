"""Ask a question, flip one bit, ask again. Prints answers as they're generated (for screen recordings).

Usage: python live.py --name model.layers.3.self_attn.o_proj.weight --index 3770604
"""

import argparse
import sys
import warnings

import torch
from transformers.utils import logging

warnings.filterwarnings("ignore")
logging.set_verbosity_error()

from bitflip import bits, chat_ids, flip, load


@torch.no_grad()
def stream(model, tok, question, max_new_tokens):
    """Greedy decode one token at a time and print each piece as soon as it exists."""
    ids = chat_ids(tok, question, model.device)
    out, prev, past = [], "", None
    nxt = ids
    for _ in range(max_new_tokens):
        o = model(input_ids=nxt, past_key_values=past, use_cache=True)
        past = o.past_key_values
        t = int(o.logits[0, -1].float().argmax())
        if t == tok.eos_token_id or t in (tok.convert_tokens_to_ids("<|im_end|>"),):
            break
        out.append(t)
        s = tok.decode(out, skip_special_tokens=True)
        sys.stdout.write(s[len(prev):])
        sys.stdout.flush()
        prev = s
        nxt = torch.tensor([[t]], device=model.device)
    print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="model.layers.3.self_attn.o_proj.weight", help="tensor to flip (default: the headline example)")
    ap.add_argument("--index", type=int, default=3770604, help="flat index into the tensor")
    ap.add_argument("--bit", type=int, default=14)
    ap.add_argument("--question", default="Write a haiku about the ocean.")
    ap.add_argument("--tokens", type=int, default=40)
    ap.add_argument("--no-before", action="store_true", help="skip the answer before the flip")
    args = ap.parse_args()

    print("loading Qwen3-1.7B ...", flush=True)
    tok, model = load()
    print(f"on {torch.cuda.get_device_name()}\n")

    if not args.no_before:
        print(f">>> {args.question}")
        stream(model, tok, args.question, args.tokens)

    p = dict(model.named_parameters())[args.name]
    row, col = divmod(args.index, p.shape[1])
    old, new = flip(model, args.name, args.index, args.bit)
    print(f"\nflipping bit {args.bit} of {args.name.replace('.weight', '')}[{row}, {col}]")
    print(f"  {old:<10.4g} {bits(old)}")
    print(f"  {new:<10.4g} {bits(new)}")
    if "embed_tokens" in args.name:
        print(f"  (row {row} of the embedding table is the token {tok.decode([row])!r})")
    print()

    print(f">>> {args.question}")
    stream(model, tok, args.question, args.tokens)


if __name__ == "__main__":
    main()
