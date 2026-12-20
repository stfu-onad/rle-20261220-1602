# Fastest Run-Length Encoder

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/stfu-onad/rle-20261220-1602/rank.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/stfu-onad/rle-20261220-1602/reward.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Entry for the [make.fun bounty](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58): `main.py` reads one line of lowercase letters from `/input/<id>.in` and writes its run-length encoding (each run as letter + decimal length, e.g. `aaabbc` -> `a3b2c1`) to `/output/<id>.out`.

Approach: run starts are found with one big-int XOR of the input against itself shifted by one byte, giving selector bytes (0 at a run start, 1 for each extra letter). Short runs collapse to digit bytes with C-level `bytes.replace`; the general case splits the selector at run starts for the counts and assembles letter/digit planes with strided bytearray slice assignment. A plain per-letter loop with prebuilt output pieces handles small inputs and many-run inputs with very long runs.
