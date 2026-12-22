#!/usr/bin/env python
"""Render the verified demo.py output as a terminal-styled PNG
(assets/terminal_demo.png) for embedding in the report."""
import os
import re
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
WINDIR = os.environ.get("WINDIR", r"C:\Windows")
FDIR = os.path.join(WINDIR, "Fonts")

# Verified literal output of `python demo.py` (run-confirmed, exit 0).
DEMO_OUTPUT = """Alice wallet 1: b4d926b37fdbface634d85f9e238caa03c06bf4bf3fcf4ee56d06a09fc44b5b1
Note: each address derives from a Lamport one-time key pair
      (hash-based -> post-quantum secure; usable once)

Funded b4d926b37fdb... with 100

Alice -> Bob 30 : OK

=== Balances after Alice->Bob ===
  b4d926b37fdbfa... balance = 100.0
  Difficulty = 4 leading zeros | Blocks = 1

Alice -> Bob 30 AGAIN (same one-time key): BLOCKED (nullifier/double-spend)

Mined block 1 by Alice

=== Balances after mining ===
  1a96fc162b2f3e... balance = 30.0
  b4d926b37fdbfa... balance = 120.0
  Difficulty = 4 leading zeros | Blocks = 2

Bob -> Carol 10 : OK

Mined block 2 by Bob

=== Balances after Bob->Carol + mining ===
  1a96fc162b2f3e... balance = 70.0
  ad91a9bd3cf41a... balance = 10.0
  b4d926b37fdbfa... balance = 120.0
  Difficulty = 4 leading zeros | Blocks = 3

=== Shared chain ===
  Block 0 | prev=0... | merkle=e3b0c44298fc... | nonce=0 | hash=ec53155278187f12... | txs=0
  Block 1 | prev=ec5315527818... | merkle=90f9b8e3c63d... | nonce=135518 | hash=000039091f340212... | txs=2
  Block 2 | prev=000039091f34... | merkle=75c5ea789ff7... | nonce=19465 | hash=00005f28eb9b2ee5... | txs=2

=== Tamper test ===
Tampered block 1 transaction amount to 999999
Chain valid after tamper? False (expect False)
Re-mined block 1 (PoW redone) -> chain valid: True (expect True)

=== Consensus (longest chain) ===
Carol chain length before sync: 3
Carol chain length after sync : 3
Carol chain valid: True

Demo complete."""

# Palette (dark navy terminal, matches the report)
BG        = (13, 27, 42)      # #0D1B2A
TITLEBAR  = (8, 18, 29)       # #08121D
TEXT      = (230, 237, 243)   # #E6EDF3
MUTED     = (143, 163, 181)   # #8FA3B5
HEADING   = (111, 180, 255)   # #6FB4FF
GREEN     = (78, 192, 106)   # #4EC06A
RED       = (240, 101, 78)   # #F0654E
PROMPT    = (144, 202, 249)   # #90CAF9

FONT_SZ = 19
LINE_H = 27
PAD_X, PAD_T, PAD_B = 22, 14, 18
TITLE_H = 36


def font(size, bold=False, mono=False):
    name = ("consolab" if mono and bold else "consolas") if mono else \
           ("segoeuib" if bold else "segoeui")
    return ImageFont.truetype(os.path.join(FDIR, name + ".ttf"), size)


def token_color(tok, line):
    """Color for a token in the given output line."""
    if line.startswith("==="):
        return HEADING
    if tok == "OK":
        return GREEN
    if tok == "BLOCKED":
        return RED
    if tok in ("True", "True)", "True,"):
        return GREEN
    if tok in ("False", "False)", "False,"):
        return RED
    return TEXT


def main():
    lines = DEMO_OUTPUT.split("\n")
    # Prompt + command line
    lines = ["C:\\pq-blockchain-project> python demo.py"] + lines

    f_mono = font(FONT_SZ)
    f_bold = font(FONT_SZ, bold=True, mono=True)
    f_title = font(14)
    f_ctrl = font(15)

    max_chars = max(len(l) for l in lines)
    width = PAD_X * 2 + int(f_mono.getlength("x" * max_chars)) + 8
    height = TITLE_H + PAD_T + PAD_B + LINE_H * len(lines)

    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)

    # Title bar
    d.rectangle([0, 0, width, TITLE_H], fill=TITLEBAR)
    d.text((PAD_X, 9), "Python 3.15 — post-quantum blockchain demo",
           font=f_title, fill=MUTED)
    for i, ch in enumerate(["\u2014", "\u25A1", "\u00D7"]):  # minimize/max/close
        d.text((width - 88 + i * 26, 7), ch, font=f_ctrl, fill=MUTED)

    y = TITLE_H + PAD_T
    for line in lines:
        is_prompt = line.startswith("C:\\")
        if is_prompt:
            m = re.match(r"^(.*> )(.+)$", line)
            d.text((PAD_X, y), m.group(1), font=f_mono, fill=PROMPT)
            x = PAD_X + f_mono.getlength(m.group(1) + " ")
            d.text((x, y), m.group(2), font=f_mono, fill=TEXT)
            y += LINE_H
            continue
        # Per-token coloring (regex keeps whitespace tokens for indentation)
        x = PAD_X
        heading = line.startswith("===")
        bold_line = heading or line == "Demo complete."
        for tok in re.findall(r"\S+|\s+", line):
            if tok.isspace():
                x += f_mono.getlength(tok)
                continue
            f = f_bold if bold_line else f_mono
            if line == "Demo complete.":
                color = GREEN
            else:
                color = token_color(tok, line)
            d.text((x, y), tok, font=f, fill=color)
            x += f.getlength(tok)
        y += LINE_H

    out = os.path.join(BASE, "assets", "terminal_demo.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    print(f"Saved {out}  ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
