# Fastest run-length decoder: reads /input/<id>.in, writes the
# decoded line to /output/<id>.out. The counts are split out in C
# (letters turned into spaces) and the letters are taken out in C
# (digits deleted); sampling the digits-per-pair ratio in the
# first 8 KiB then picks one of three exact paths (sampling only
# picks the path; every path is exact for any valid input):
#   mostly two-digit counts -> counts converted with map(int, ...)
#     in C, runs joined from a small precomputed table;
#   a fair share of two-digit counts -> one loop over the count
#     tokens, one- and two-digit counts served from the table;
#   mostly one-digit counts -> one list comprehension over the
#     tokens, one-digit counts served from the table and longer
#     counts converted with int() only where they occur.
import os
import sys

# RUN[letter][count] for count < 17, indexed by the letter's byte.
RUN = [None] * 97 + [[bytes([97 + i]) * c for c in range(17)]
                     for i in range(26)]
SINGLE = [bytes([i]) for i in range(123)]
# Letters and line ends become spaces, so split() yields the counts.
TO_SPACE = bytes(32 if 97 <= i <= 122 or i in (10, 13) else i
                 for i in range(256))
DIGITS = b'0123456789\r\n'


def decode(d):
    if len(d) > 8192:
        sample = d[:8192]
        pairs = len(sample.translate(None, DIGITS))
        ratio = (len(sample) - pairs) / pairs if pairs else 0
    else:
        ratio = 0
    tokens = d.translate(TO_SPACE).split()
    letters = d.translate(None, DIGITS)
    if ratio > 1.5:
        counts = list(map(int, tokens))
        return b''.join([RUN[l][c] if c < 17 else SINGLE[l] * c
                         for l, c in zip(letters, counts)])
    if ratio > 1.18:
        out = []
        append = out.append
        for l, t in zip(letters, tokens):
            if len(t) == 1:
                append(RUN[l][t[0] - 48])
            elif len(t) == 2:
                c = (t[0] - 48) * 10 + t[1] - 48
                append(RUN[l][c] if c < 17 else SINGLE[l] * c)
            else:
                append(SINGLE[l] * int(t))
        return b''.join(out)
    return b''.join([RUN[l][t[0] - 48] if len(t) == 1
                     else SINGLE[l] * int(t)
                     for l, t in zip(letters, tokens)])


def main():
    in_dir = sys.argv[1] if len(sys.argv) > 1 else '/input'
    out_dir = sys.argv[2] if len(sys.argv) > 2 else '/output'
    name = next(f for f in os.listdir(in_dir) if f.endswith('.in'))
    with open(os.path.join(in_dir, name), 'rb') as f:
        d = f.read()
    with open(os.path.join(out_dir, name[:-3] + '.out'), 'wb') as f:
        f.write(decode(d))
        f.write(b'\n')


if __name__ == '__main__':
    main()
