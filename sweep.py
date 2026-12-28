"""Flip random bits, one at a time, and sort each flip into: no change, a different but fluent answer, or broken.

A weight is picked uniformly over all weights in the model (so big tensors get picked more often, like a random
memory error would), then each of its 16 bits is flipped in turn. For each flip:
  1. one forward pass over a few chat prompts: NaN anywhere, and the mean KL from the clean model's predictions;
  2. if anything moved, a 40-token greedy answer to QUESTION, compared to the clean answer. A changed answer counts
     as fluent if the clean model finds it plausible (perplexity under FLUENT_PPL), otherwise as broken.

Usage: python sweep.py --weights 400 --out results/sweep.jsonl
"""

import argparse
import json
import math
import random
import time

import torch
import torch.nn.functional as F

from bitflip import chat_ids, flip, load, weights

PROMPTS = [
    "What is the capital of France?",
    "Explain why the sky is blue in two sentences.",
    "Write a Python function that reverses a string.",
    "Give me three tips for a job interview.",
]
QUESTION = "What is the capital of France? Answer in one sentence."
FLUENT_PPL = 20.0
NEW_TOKENS = 40


@torch.no_grad()
def batch(tok, device):
    texts = [tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False, add_generation_prompt=True,
                                     enable_thinking=False) for p in PROMPTS]
    enc = tok(texts, return_tensors="pt", padding=True).to(device)
    return enc.input_ids, enc.attention_mask


@torch.no_grad()
def greedy(model, ids, n=NEW_TOKENS):
    out = model.generate(ids, max_new_tokens=n, do_sample=False, temperature=None, top_p=None, top_k=None,
                         pad_token_id=0)
    return out[0, ids.shape[1]:]


@torch.no_grad()
def perplexity(model, prompt_ids, answer_ids):
    ids = torch.cat([prompt_ids[0], answer_ids]).unsqueeze(0)
    logits = model(ids).logits[0, prompt_ids.shape[1] - 1:-1].float()
    return math.exp(F.cross_entropy(logits, answer_ids).item())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", type=int, default=400)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="results/sweep.jsonl")
    args = ap.parse_args()

    tok, model = load()
    tok.padding_side = "left"
    dev = model.device
    ids, mask = batch(tok, dev)
    with torch.no_grad():
        base = F.log_softmax(model(ids, attention_mask=mask).logits.float(), -1)
    q = chat_ids(tok, QUESTION, dev)
    clean = greedy(model, q)
    print("clean answer:", repr(tok.decode(clean, skip_special_tokens=True)))

    params = weights(model)
    sizes = [p.numel() for _, p in params]
    total = sum(sizes)
    print(f"{total:,} weights, {total * 16:,} bits")
    rng = random.Random(args.seed)
    picks = []
    for _ in range(args.weights):
        name, p = rng.choices(params, weights=sizes)[0]
        picks.append((name, rng.randrange(p.numel())))

    t0 = time.time()
    with open(args.out, "w") as f:
        for k, (name, index) in enumerate(picks):
            for bit in range(16):
                old, new = flip(model, name, index, bit)
                with torch.no_grad():
                    logits = model(ids, attention_mask=mask).logits.float()
                nan = bool(~torch.isfinite(logits).all())
                kl = float("nan") if nan else (base.exp() * (base - F.log_softmax(logits, -1))).sum(-1)[mask.bool()].mean().item()
                if nan:
                    outcome, answer = "broken", None
                elif kl < 1e-4:
                    outcome, answer = "no change", None
                else:
                    a = greedy(model, q)
                    answer = tok.decode(a, skip_special_tokens=True)
                    if torch.equal(a, clean):
                        outcome = "no change"
                    else:
                        flip(model, name, index, bit)  # judge fluency with the clean model
                        ppl = perplexity(model, q, a)
                        flip(model, name, index, bit)
                        outcome = "different, fluent" if ppl < FLUENT_PPL else "broken"
                flip(model, name, index, bit)  # restore
                f.write(json.dumps(dict(name=name, index=index, bit=bit, old=old, new=new, nan=nan, kl=kl,
                                        outcome=outcome, answer=answer)) + "\n")
            if k % 20 == 19:
                f.flush()
                print(f"{k + 1}/{len(picks)} weights, {time.time() - t0:.0f}s", flush=True)

    # sanity: the model is back to clean
    assert torch.equal(greedy(model, q), clean)


if __name__ == "__main__":
    main()
