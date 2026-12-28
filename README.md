# bitflip

What happens to a language model when one bit of its weights flips?

Qwen3-1.7B stores 1,720,574,976 weights in bf16: 27,529,199,616 bits. I flipped them one at a time on an RTX 4070
SUPER and asked the model questions.

[Watch the demo (11 s)](media/clips_s/1_main.mp4): the real run, on this GPU, flipping one bit.

## Results

**One bit position does almost all of the damage.** I picked 300 weights at random (uniform over all weights, the way a
random memory error would land) and flipped each of their 16 bits in turn, 4,800 flips in all.

| bit | role | flips | no change | broken |
|---|---|---|---|---|
| 15 | sign | 300 | 300 | 0 |
| **14** | **exponent (top)** | **300** | **32** | **268** |
| 13 to 7 | exponent | 2,100 | 2,100 | 0 |
| 6 to 0 | mantissa | 2,100 | 2,100 | 0 |

- **Bit 14 broke the model in 268 of 300 weights (89%, ±3.5% at 95%).** Weights are small (|w| < 2), so their top
  exponent bit is 0. Flipping it multiplies the weight by 2^128: 0.0119 becomes 4.05 × 10^36. The next matmul overflows
  bf16, the logits become NaN, and greedy decoding prints token 0, which is `!`.
- **The other 15 bits did nothing visible**, not one in 4,500 flips: the greedy answer was unchanged. Even flipping the
  sign, or scaling a weight by 16, or zeroing it, didn't change the answer to the test question. (It does change the
  logits slightly; "no change" here means same greedy answer and a mean KL under 1e-4, or no difference in the answer.)
- So about **1.5 billion of the 27.5 billion bits can each break the model on their own** (1,720,574,976 × 268/300).

**What survives bit 14** (the 32 weights it didn't break):

| tensor | broken by bit 14 |
|---|---|
| mlp up / down / gate | 71/71, 55/55, 55/57 |
| attention v / o | 12/12, 23/23 |
| **attention q / k** | **1/15, 0/12** |
| embedding (tied with the output layer) | 51/55 |

Query and key weights almost always survive. Qwen3 applies RMSNorm to each query and key head right after the
projection (QK-norm), which divides the huge value back down, so the head's attention changes but nothing overflows.
Value weights, which have no norm after them, break 12 of 12 times. This is consistent with QK-norm being the reason;
I haven't tested a model without QK-norm.

**Flips in the embedding table are token-specific**, because Qwen3-1.7B uses the same table for input and output. One
bit in the row for " ocean" makes that token's output score huge, so the model can only say:

```
Q: Write a haiku about the ocean.
clean:   Tides rise and fall, / waves whisper secrets to the shore, / ocean's endless song.
flipped: ocean! ocean! ocean! ocean! ocean! ocean! ocean! ocean! ...
```

One bit in the row for " song" leaves the model perfect until it gets to that word:

```
flipped: Tides rise and fall, / waves whisper secrets to the shore, / o song! the deep. song! song! song!
```

## Why it matters

- Consumer GPUs don't protect against this: on this RTX 4070 SUPER, `nvidia-smi` reports ECC as N/A.
- Bit flips in GPU memory are real. [GPUHammer](https://arxiv.org/abs/2507.08166) (Lin, Qu and Saileshwar, USENIX
  Security 2025) used Rowhammer to flip bits in an NVIDIA RTX A6000's GDDR6 memory, with ECC off, and degraded image
  models with a single flip. In their tests an RTX 3080 and an A100 showed no flips, so this isn't every GPU.
- A broken model that prints `!!!!` is easy to notice. The " song" case is the worrying one: the output is fine until the
  corrupted token comes up.

## Run it

Needs PyTorch, `transformers` and the `Qwen/Qwen3-1.7B` weights (downloaded on first run, about 4 GB). About 4 GB of GPU
memory.

**See the flip in one command** (under 10 seconds once the model is downloaded):

```
pip install -r requirements.txt && python live.py
```

It loads the model, asks for a haiku, flips bit 14 of one weight in layer 3 (0.0119 becomes 4.05e+36), and asks again.
`python live.py --name model.embed_tokens.weight --index 36763752 --no-before` is the " ocean" flip.

**Rerun the whole sweep** (about 15 minutes): `bash reproduce.sh`. It writes `results/sweep_rerun.jsonl` and prints the
table above. The 300 weights are drawn with a fixed seed, so the counts should match.

The scripts behind it:

```
python demo.py --name model.layers.3.self_attn.o_proj.weight --index 3770604 --out results/demo.json
python demo.py --name model.embed_tokens.weight --index 36763752 --out results/demo_ocean.json   # " ocean"
python sweep.py --weights 300 --out results/sweep.jsonl
python analyze.py results/sweep.jsonl
```

`bitflip.py` has the flip itself: view the bf16 tensor as int16 and XOR one bit. Flipping again restores it, and both
scripts check the model's answer is back to the clean one at the end.

**How outcomes are decided** (`sweep.py`, `analyze.py`): for each flip, one forward pass over 4 chat prompts. NaN or inf
logits count as broken. If the mean KL from the clean model is under 1e-4, it's no change. Otherwise the model answers
"What is the capital of France? Answer in one sentence." greedily for 40 tokens; the same answer is no change. A different
answer counts as fluent if the clean model finds it plausible (perplexity under 20) and it isn't a loop (it doesn't
compress to under half its size); otherwise broken. Across all 4,800 flips no answer was different but fluent.

**Limits.** One model, bf16 only, 300 weights (so rare outcomes can be missed), one test question for the answer check.
Quantized models (fp8, int4) store weights differently and would need their own sweep.

## Video

`media/clips_v/` are the short vertical clips for posting. Their terminal parts are a real recording of `live.py` and
`analyze.py` running on the RTX 4070 SUPER (`video/terminal/record.sh` records with `script`, `render.py` replays it).
Only the typing of each command is simulated, and pauses over 0.8 s are shortened. The animated parts come from
`video/`, a [Remotion](https://www.remotion.dev) project that plays back the recorded tokens from `results/` and the
sweep numbers. `npm install && npm run render` writes `out/bitflip.mp4`.

## License

MIT for the code. Qwen3-1.7B is Apache 2.0.
