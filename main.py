"""64-Maze Blitz: fastest Python solver.

Bit-parallel BFS: each maze is one big integer whose bits are the open
cells (row-major, first cell = most significant bit).  One BFS layer is a
handful of shifts/ANDs on that integer, so a whole layer costs O(cells /
word size) instead of O(cells) Python steps.  Each row is padded with a
wall column on both sides, so a horizontal shift can never wrap onto the
next row and no edge masks are needed.  Pure Python 3.13 stdlib.

Reads the batch from /input/<id>.in and writes answers to
/output/<id>.out when /input holds exactly one *.in file; otherwise reads
stdin and prints the answers to stdout (local/sample use).
"""

import os
import sys

_TRANS = bytes.maketrans(b"#.SE", b"0111")


def solve(data):
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        # Pad each row with a wall column on both sides, so a horizontal
        # shift can never wrap onto the next row: wrapped bits land in a
        # wall column and are cleared by "& unvis".  Bit for padded cell
        # k sits at position n-1-k; row stride is c+2.
        blob = b"0" + b"00".join(toks[i:i + r]) + b"0"
        i += r
        n = r * (c + 2)
        free = int(blob.translate(_TRANS), 2)
        s = 1 << (n - 1 - blob.find(b"S"))
        e = 1 << (n - 1 - blob.find(b"E"))
        w = c + 2
        f = s
        unvis = free ^ s
        d = 0
        while True:
            nxt = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & unvis
            if not nxt:
                out.append("-1")
                break
            if nxt & e:
                out.append(str(d + 1))
                break
            unvis ^= nxt
            f = nxt
            d += 1
    return "\n".join(out) + "\n"


def main():
    inp = "/input"
    if os.path.isdir(inp):
        names = [nm for nm in os.listdir(inp) if nm.endswith(".in")]
        if len(names) == 1:
            name = names[0]
            with open(os.path.join(inp, name), "rb") as fh:
                data = fh.read()
            res = solve(data)
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", name[:-3] + ".out"),
                      "wb") as fh:
                fh.write(res.encode())
            return
    sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
