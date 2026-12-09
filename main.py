"""64-Maze Blitz: fastest Python solver.

Bit-parallel BFS: each maze is one big integer whose bits are the open
cells (row-major, first cell = most significant bit).  One BFS layer is a
handful of shifts/ANDs on that integer, so a whole layer costs O(cells /
word size) instead of O(cells) Python steps.  Pure Python 3.13 stdlib.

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
    masks = {}
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        blob = b"".join(toks[i:i + r])
        i += r
        n = r * c
        free = int(blob.translate(_TRANS), 2)
        s = 1 << (n - 1 - blob.find(b"S"))
        e = 1 << (n - 1 - blob.find(b"E"))
        m = masks.get((r, c))
        if m is None:
            # Bit for cell (row, col) sits at position n-1-(row*c+col), so
            # f << 1 moves every bit to the previous cell in row-major
            # order (the left neighbour); a bit leaving column 0 wraps
            # onto the previous row's last column, so mask column C-1 out.
            # f >> 1 moves to the next cell (right neighbour); a bit
            # leaving column C-1 wraps onto the next row's first column,
            # so mask column 0 out.  Up/down shifts by C need no mask:
            # bits shifted past the grid are cleared by "& free".
            lmask = int(("1" * (c - 1) + "0") * r, 2)
            rmask = int(("0" + "1" * (c - 1)) * r, 2)
            m = (lmask, rmask)
            masks[(r, c)] = m
        lmask, rmask = m
        f = s
        vis = s
        d = 0
        while f:
            if f & e:
                out.append(str(d))
                break
            nxt = (((f << 1) & lmask) | ((f >> 1) & rmask)
                   | (f << c) | (f >> c)) & free & ~vis
            vis |= nxt
            f = nxt
            d += 1
        else:
            out.append("-1")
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
