# Exploratory single-image baseline

This is a real preliminary observation supplied from the Colab validation run. It is **not** part of the 500-image final benchmark and must not be used as an aggregate conclusion.

- Image: `1009434119_febe49276a.jpg`
- Scene in the references: a black-and-white Boston terrier running on grass near a fence.
- Hardware: Tesla T4, 14.56 GB physical VRAM.

| Model | Mode | Generated caption | Latency | Peak VRAM | Process memory |
|---|---|---|---:|---:|---:|
| BLIP Base | FP16 | `a white picket fence` | 13,345.65 ms | 522.46 MB | 2,857.75 MB |
| GIT Base | FP16 | `dog running in the grass` | 246.15 ms | 394.48 MB | 2,934.46 MB |

Interpretation: GIT captured the main action and object; BLIP missed the dog. BLIP’s latency includes a first-generation cold effect and is therefore not directly comparable to the warmed final benchmark.

