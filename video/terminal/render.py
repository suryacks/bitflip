"""Turn the recorded terminal session (rec/*.log + rec/*.tm from `script`) into a plain screen-recording video.

Output bytes are replayed with their real timing (long waits capped so model loading doesn't drag). Only the typing
of each command is synthesized, at human speed. No music, no effects.

Usage: .venv/bin/python render.py rec out.mp4
"""
import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pyte
from PIL import Image, ImageDraw, ImageFont

REC, OUT = Path(sys.argv[1]), sys.argv[2]
COLS, ROWS = int(os.environ.get("COLS", 76)), int(os.environ.get("ROWS", 21))
W, H, FPS = int(os.environ.get("W", 1920)), int(os.environ.get("H", 1080)), 30
SIZE = int(os.environ.get("SIZE", 40))
BG, FG = (12, 12, 12), (204, 204, 204)
COLORS = {"green": (22, 198, 12), "blue": (59, 120, 255), "red": (231, 72, 86), "yellow": (249, 241, 165),
          "cyan": (97, 214, 214), "magenta": (180, 0, 158), "white": (242, 242, 242), "default": FG}
PROMPT = "\x1b[1;32msurya@ChimmyChonga\x1b[0m:\x1b[1;34m~/work/bitflip\x1b[0m$ "
WAIT_CAP = 0.8  # seconds: longest pause replayed between two output chunks
HOLD_AFTER = [0.8, 1.8, 1.8, 2.4, 4.5]  # seconds to linger on each command's result

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", SIZE)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", SIZE)
CW = font.getlength("M")
LH = int(SIZE * 1.22)
X0 = (W - CW * COLS) / 2
Y0 = (H - LH * ROWS) / 2


def chunks(i):
    """(delay, bytes) pairs for one recorded command, header and footer lines removed."""
    raw = (REC / f"{i}.log").read_bytes()
    body = raw[raw.index(b"\n") + 1:]
    out, pos = [], 0
    for line in (REC / f"{i}.tm").read_text().split("\n"):
        if not line.strip():
            continue
        d, n = line.split()
        out.append((float(d), body[pos:pos + int(n)]))
        pos += int(n)
    return out


# ---- build the timeline: (time, bytes to feed the terminal)
rng = random.Random(4)
events, t = [], 0.8
events.append((0.0, PROMPT.encode()))
n_cmds = len(list(REC.glob("*.cmd")))
marks = []  # per command: when typing starts and when its result has been on screen long enough (for cutting)
for i in range(n_cmds):
    cmd = (REC / f"{i}.cmd").read_text().strip()
    marks.append({"cmd": cmd, "start": round(t - 0.4 if i else 0.0, 3)})
    for ch in cmd:  # fast typing: 22-55 ms per key, a little longer after some spaces
        t += rng.uniform(0.022, 0.055) + (0.06 if ch == " " and rng.random() < 0.2 else 0)
        events.append((t, ch.encode()))
    t += 0.3
    events.append((t, b"\r\n"))
    marks[-1]["enter"] = round(t, 3)
    marks[-1]["moments"] = []
    for d, data in chunks(i):
        t += min(d, WAIT_CAP)
        events.append((t, data))
        for key in (b">>> ", b"flipping bit", b"| bit |", b"NVIDIA GeForce"):
            if key in data:
                marks[-1]["moments"].append([round(t, 3), key.decode().strip()])
    t += HOLD_AFTER[i]
    marks[-1]["end"] = round(t, 3)
    if i < n_cmds - 1:
        events.append((t, PROMPT.encode()))
        t += 0.4
end = t + 0.3

# ---- render
screen = pyte.Screen(COLS, ROWS)
stream = pyte.ByteStream(screen)
ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
k, last_key, frame = 0, None, None
nframes = int(end * FPS)
typing_until = 0.0
for f in range(nframes):
    now = f / FPS
    while k < len(events) and events[k][0] <= now:
        if len(events[k][1]) == 1:
            typing_until = events[k][0] + 0.5
        stream.feed(events[k][1])
        k += 1
    blink_on = now < typing_until or int(now / 0.53) % 2 == 0
    key = (k, blink_on)
    if key != last_key:
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        for y in range(ROWS):
            row = screen.buffer[y]
            for x in range(COLS):
                c = row[x]
                if c.data == " ":
                    continue
                col = COLORS.get(c.fg, FG)
                d.text((X0 + x * CW, Y0 + y * LH), c.data, font=bold if c.bold else font, fill=col)
        if blink_on:
            cx, cy = X0 + screen.cursor.x * CW, Y0 + screen.cursor.y * LH
            d.rectangle([cx, cy + 4, cx + CW - 1, cy + LH - 4], fill=FG)
        frame = img.tobytes()
        last_key = key
    ff.stdin.write(frame)
ff.stdin.close()
ff.wait()
Path(OUT).with_suffix(".json").write_text(json.dumps(marks, indent=1))
print(f"{OUT}: {end:.1f} s, {nframes} frames")
