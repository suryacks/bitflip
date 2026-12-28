"""Summarise results/sweep.jsonl into results/summary.json and a table for the README."""

import collections
import math
import json
import sys
import zlib

path = sys.argv[1] if len(sys.argv) > 1 else "results/sweep.jsonl"
rows = [json.loads(l) for l in open(path)]


def repetitive(text):
    """True for loops like 'areas! areas! areas!' or '.Class!.Class!': the clean model finds those likely, so
    perplexity alone passes them. A loop compresses far better than prose."""
    b = text.encode()
    return len(b) >= 40 and len(zlib.compress(b, 9)) / len(b) < 0.5


for r in rows:  # the sweep's fluency check, plus the repetition check
    if r["outcome"] == "different, fluent" and repetitive(r["answer"]):
        r["outcome"] = "broken"
    if r["kl"] is not None and not math.isfinite(r["kl"]):
        r["kl"] = None


def kind(name):
    if "embed" in name:
        return "embedding (tied with output)"
    if "norm" in name:
        return "norm"
    return name.split(".")[-2]


OUT = ["no change", "different, fluent", "broken"]
ROLE = {15: "sign"} | {b: "exponent" for b in range(7, 15)} | {b: "mantissa" for b in range(7)}

by_bit = collections.defaultdict(collections.Counter)
for r in rows:
    by_bit[r["bit"]][r["outcome"]] += 1

bits = []
print("| bit | role | flips | no change | different, fluent | broken |")
print("|---|---|---|---|---|---|")
for b in range(15, -1, -1):
    c = by_bit[b]
    n = sum(c.values())
    bits.append(dict(bit=b, role=ROLE[b], n=n, **{k: c[k] for k in OUT}))
    print(f"| {b} | {ROLE[b]} | {n} | {c['no change']} | {c['different, fluent']} | {c['broken']} |")

n_weights = len(rows) // 16
total = collections.Counter(r["outcome"] for r in rows)
b14 = by_bit[14]
small = [r for r in rows if r["bit"] == 14 and abs(r["old"]) < 2]
print(f"\n{n_weights} weights, {len(rows)} flips:", dict(total))
print(f"bit 14 broke the model in {b14['broken']}/{sum(b14.values())} weights;"
      f" {sum(r['outcome'] == 'broken' for r in small)}/{len(small)} of those with |w| < 2")
print("\nbit 14 by tensor type (broken / flips):")
kinds = collections.defaultdict(collections.Counter)
for r in rows:
    if r["bit"] == 14:
        kinds[kind(r["name"])][r["outcome"]] += 1
by_kind = {}
for k, c in sorted(kinds.items(), key=lambda kv: -sum(kv[1].values())):
    by_kind[k] = dict(c)
    print(f"  {k}: {c['broken']}/{sum(c.values())} broken, {c['different, fluent']} fluent, {c['no change']} no change")
fluent = [r for r in rows if r["outcome"] == "different, fluent"]
for r in fluent[:15]:
    print(f"  fluent: {r['name']} bit {r['bit']} {r['old']:.4g}->{r['new']:.4g}: {r['answer']!r}")

json.dump(dict(weights=n_weights, flips=len(rows), outcomes=dict(total), bits=bits, bit14_by_kind=by_kind,
               fluent_examples=fluent[:30]), open("results/summary.json", "w"), indent=1, ensure_ascii=False)
