"""Ask the same question before and after flipping one bit, and save both answers token by token.

Usage: python demo.py --name model.layers.10.mlp.gate_proj.weight --index 123456 --bit 14 \
           --question "Write a haiku about the ocean." --out results/demo.json
Without --index, a random weight in that tensor is used.
"""

import argparse
import json
import random

import torch

from bitflip import bits, flip, generate, load, weights


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="model.layers.10.mlp.gate_proj.weight")
    ap.add_argument("--index", type=int)
    ap.add_argument("--bit", type=int, default=14)
    ap.add_argument("--question", default="Write a haiku about the ocean.")
    ap.add_argument("--tokens", type=int, default=60)
    ap.add_argument("--out", default="results/demo.json")
    args = ap.parse_args()

    tok, model = load()
    p = dict(model.named_parameters())[args.name]
    index = args.index if args.index is not None else random.Random(0).randrange(p.numel())
    row, col = divmod(index, p.shape[1]) if p.dim() == 2 else (index, None)

    clean = generate(model, tok, args.question, args.tokens)
    old, new = flip(model, args.name, index, args.bit)
    flipped = generate(model, tok, args.question, args.tokens)
    flip(model, args.name, index, args.bit)
    assert generate(model, tok, args.question, args.tokens) == clean, "model did not restore"

    total = sum(t.numel() for _, t in weights(model))
    rec = dict(model=model.config._name_or_path, name=args.name, shape=list(p.shape), index=index, row=row, col=col,
               bit=args.bit, old=old, new=new, old_bits=bits(old), new_bits=bits(new), total_weights=total,
               total_bits=total * 16, question=args.question, clean=clean, flipped=flipped,
               gpu=torch.cuda.get_device_name() if torch.cuda.is_available() else "cpu")
    json.dump(rec, open(args.out, "w"), indent=1, ensure_ascii=False)
    print(f"{args.name}[{row},{col}] bit {args.bit}: {old:.4g} ({bits(old)}) -> {new:.4g} ({bits(new)})")
    print("clean:  ", repr("".join(clean)))
    print("flipped:", repr("".join(flipped)))


if __name__ == "__main__":
    main()
