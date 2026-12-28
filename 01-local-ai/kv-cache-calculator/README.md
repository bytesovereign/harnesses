# KV cache calculator

Run with Python 3.10+ and substitute your model's dimensions and resident weight size.

```sh
python3 kv_calc.py --layers 32 --kv-heads 8 --head-dim 128 --weights-gib 4.5
```

These inputs are illustrative. Both rows use the same weights and change only the cache format. For a single sequence with full attention, keys and values together contain
`2 × tokens × layers × KV heads × head dimension` scalars. FP16 uses two bytes each.
[GGML Q8_0](https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/ggml-common.h)
uses 32 signed bytes and a two-byte scale per block. Use a head dimension divisible by 32.

This is an estimate. Actual VRAM may include scratch space, runtime overhead, padding and concurrent sequences. Sliding windows and offloading can change residency.
