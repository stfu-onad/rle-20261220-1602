import os

# Translation tables (256 bytes each), built by multiplication only.
INV = b"\x01" + b"\0" * 255        # xor-diff byte: 0 -> 1, nonzero -> 0
MASK = b"\0" + b"\xff" * 255       # xor-diff byte: 0 -> 0, nonzero -> 0xff
# Digit planes indexed by (run length - 1); a zero byte is a sentinel
# for a leading digit that must be deleted after assembly.
HUND = b"\0" * 99 + b"1" * 100 + b"2" * 57
TENS = (
    b"\0" * 9
    + b"1" * 10 + b"2" * 10 + b"3" * 10 + b"4" * 10 + b"5" * 10
    + b"6" * 10 + b"7" * 10 + b"8" * 10 + b"9" * 10 + b"0" * 10
    + b"1" * 10 + b"2" * 10 + b"3" * 10 + b"4" * 10 + b"5" * 10
    + b"6" * 10 + b"7" * 10 + b"8" * 10 + b"9" * 10 + b"0" * 10
    + b"1" * 10 + b"2" * 10 + b"3" * 10 + b"4" * 10 + b"5" * 7
)
ONES = (b"1234567890" * 26)[:256]
DEL99 = bytes(range(99))           # count bytes for run lengths 1..99
# For runs of length <= 9: a run in the selector bytes m (0 at a run
# start, 1 for each extra letter) is b"\0" + b"\1" * (length - 1).
REP1 = [(b"\0" + b"\1" * k, bytes((49 + k,))) for k in range(9)]

_table = None


def plain(d):
    """Straightforward per-letter loop with prebuilt output pieces."""
    global _table
    if _table is None:
        t = [None] * 123
        for k in range(97, 123):
            c = bytes((k,))
            t[k] = [c + str(n).encode() for n in range(65)]
        _table = t
    t = _table
    out = []
    ap = out.append
    prev = d[0]
    cnt = 1
    for c in d[1:]:
        if c == prev:
            cnt += 1
        else:
            ap(t[prev][cnt] if cnt < 65 else bytes((prev,)) + str(cnt).encode())
            prev = c
            cnt = 1
    ap(t[prev][cnt] if cnt < 65 else bytes((prev,)) + str(cnt).encode())
    return b"".join(out)


def solve(d):
    n = len(d)
    if n < 5000:
        return plain(d) if n else b""
    # Selector bytes via one big-int XOR against the shifted input:
    # byte i of x is d[i] ^ d[i-1] (d[0] for i == 0), so x is zero
    # exactly where a letter repeats its predecessor.  m is then 0 at
    # every run start and 1 for every extra letter of a run.
    a = int.from_bytes(d, "big")
    x = (a ^ (a >> 8)).to_bytes(n, "big")
    m = x.translate(INV)
    if m.find(b"\0", 1) < 0:               # a single run
        return d[:1] + str(n).encode()
    if m.find(b"\1" * 9) < 0:
        # Every run has length <= 9: collapse each run in m to its
        # digit with C-level replaces, longest first.
        dig = m
        for k in range(8, -1, -1):
            p, r = REP1[k]
            dig = dig.replace(p, r)
        letters = (a & int.from_bytes(x.translate(MASK), "big")).to_bytes(
            n, "big"
        ).translate(None, b"\0")
        out = bytearray(2 * len(dig))
        out[0::2] = letters
        out[1::2] = dig
        return bytes(out)
    if m.find(b"\1" * 256) >= 0:
        # A run longer than 256 letters: the byte-count path below
        # cannot hold it.  With few runs, zip letters and counts;
        # with many, the plain loop wins.
        if m.count(b"\0") >= n // 50:
            return plain(d)
        counts = list(map(len, m.split(b"\0")))
        letters = (a & int.from_bytes(x.translate(MASK), "big")).to_bytes(
            n, "big"
        ).translate(None, b"\0")
        plain(d[:1])  # build the piece table
        t = _table
        return b"".join(
            t[l][c + 1] if c < 64 else bytes((l,)) + str(c + 1).encode()
            for l, c in zip(letters, counts[1:])
        )
    # General case: split m at run starts; each piece's length is
    # the run length minus one.  Assemble letter/digit planes with
    # strided slice assignment, then delete leading-digit sentinels.
    counts = bytes(map(len, m.split(b"\0")))
    runs = len(counts) - 1
    letters = (a & int.from_bytes(x.translate(MASK), "big")).to_bytes(
        n, "big"
    ).translate(None, b"\0")
    if counts.translate(None, DEL99):
        out = bytearray(4 * runs)
        out[0::4] = letters
        out[1::4] = memoryview(counts.translate(HUND))[1:]
        out[2::4] = memoryview(counts.translate(TENS))[1:]
        out[3::4] = memoryview(counts.translate(ONES))[1:]
    else:
        out = bytearray(3 * runs)
        out[0::3] = letters
        out[1::3] = memoryview(counts.translate(TENS))[1:]
        out[2::3] = memoryview(counts.translate(ONES))[1:]
    return bytes(out).translate(None, b"\0")


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outp = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(inp)[0]
    with open(inp + "/" + name, "rb") as f:
        d = f.read().rstrip(b"\r\n")
    with open(outp + "/" + name[:-3] + ".out", "wb") as f:
        f.write(solve(d))


main()
