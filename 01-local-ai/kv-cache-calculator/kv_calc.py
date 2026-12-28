"""Estimate memory for a single full-attention sequence, in binary GiB."""

import argparse
import math


def cache_bytes(tokens, layers, kv_heads, head_dim):
    if min(tokens, layers, kv_heads, head_dim) <= 0 or head_dim % 32:
        raise ValueError("all dimensions must be positive and head_dim divisible by 32")
    values = 2 * tokens * layers * kv_heads * head_dim  # keys and values
    return values * 2, values // 32 * 34


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layers", type=int, default=32)
    parser.add_argument("--kv-heads", type=int, default=8)
    parser.add_argument("--head-dim", type=int, default=128)
    parser.add_argument("--weights-gib", type=float, default=4.5)
    args = parser.parse_args()
    if not math.isfinite(args.weights_gib) or args.weights_gib < 0:
        parser.error("weights must be finite and nonnegative")
    print(
        f"{args.layers} layers | {args.kv_heads} KV heads | {args.head_dim} dim"
        f" | weights {args.weights_gib:g} GiB"
    )
    print("tokens   format   KV GiB   weights + KV GiB")
    for tokens in (8192, 32768, 131072):
        try:
            sizes = cache_bytes(tokens, args.layers, args.kv_heads, args.head_dim)
        except ValueError as error:
            parser.error(str(error))
        for name, size in zip(("FP16", "Q8_0"), sizes):
            gib = size / 2**30
            print(f"{tokens:6}   {name:6}  {gib:7.4f}   {args.weights_gib + gib:16.4f}")


if __name__ == "__main__":
    main()
