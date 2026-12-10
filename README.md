# Magnetic Pendulum Fractal

A fractal visualiser that simulates a magnetic pendulum settling over one of three magnets — colours every starting position by which magnet wins.

![CI](https://github.com/GrahlmanMatthew/Magnetic-Pendulum-Fractal/actions/workflows/ci.yml/badge.svg)
![GitHub release](https://img.shields.io/github/v/release/GrahlmanMatthew/Magnetic-Pendulum-Fractal)

<!-- Replace with output/fractal.png once rendered -->
> **Demo** — render it with `uv run python -m magnetic_pendulum` then drop `output/fractal.png` here.

## How it works

A pendulum bob hangs above a flat plane with three equally-spaced magnets arranged in a triangle. Each pixel in the image represents a starting position. Release the bob from rest at that position and integrate its trajectory — it swings, loses energy to friction, and eventually settles over one magnet. Colour the pixel by which magnet won.

Near the boundaries between the three coloured regions, an arbitrarily small change in starting position can flip the outcome. This sensitivity is total: zoom into any boundary and you find the same three-way interleaving at every scale — a fractal that emerges from deterministic physics rather than from an iterated formula.

The physics:

```
ax = -k·x  - c·vx  + Σᵢ (xᵢ − x) / (dᵢ² + h²)^(3/2)
ay = -k·y  - c·vy  + Σᵢ (yᵢ − y) / (dᵢ² + h²)^(3/2)
```

- `k` — spring-like restoring force toward the origin
- `c` — friction; drains energy so the bob eventually settles
- `h` — height of the bob above the magnet plane; prevents the magnetic force diverging when the bob passes directly over a magnet
- Magnets sit on the unit circle at 0°, 120° and 240°

Each pixel is integrated with RK4 at a fixed time step. The pixel loop runs in parallel across CPU cores via Numba's `prange`.

## Prerequisites

- Python 3.12
- [uv](https://docs.astral.sh/uv/) — `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"` (Windows, run once in PowerShell)

## Installation

```bash
git clone https://github.com/GrahlmanMatthew/Magnetic-Pendulum-Fractal.git
cd Magnetic-Pendulum-Fractal
uv venv --python 3.12
uv pip install -e ".[dev]"
```

> **Windows / network drive:** if `uv venv` fails with an encryption error, point uv at your system Python:
> `uv venv --python "C:\Users\<you>\AppData\Local\Programs\Python\Python312\python.exe"`

## Usage

```bash
uv run python -m magnetic_pendulum
```

Saves `output/fractal.png`.

**Low-resolution test render** (seconds, not minutes):

```bash
uv run python -m magnetic_pendulum --width 200 --img-height 200
```

## Configuration

All parameters have CLI flags and environment-variable overrides:

| Flag | Env var | Default | Description |
|------|---------|---------|-------------|
| `-k` | `MPF_K` | `0.5` | Restoring force |
| `-c` | `MPF_C` | `0.1` | Friction damping |
| `--height` | `MPF_H` | `0.3` | Bob height above magnet plane |
| `--dt` | `MPF_DT` | `0.05` | Integration time step |
| `--max-steps` | `MPF_MAX_STEPS` | `20000` | Max steps per pixel |
| `--width` | `MPF_WIDTH` | `800` | Image width (px) |
| `--img-height` | `MPF_HEIGHT` | `800` | Image height (px) |
| `--extent` | `MPF_EXTENT` | `2.0` | World half-extent |
| `--output-dir` | — | `output/` | Output directory |

The fractal is very sensitive to `k`, `c` and `h` — small changes produce strikingly different patterns.

## Running the tests

```bash
uv run pytest
```

The first run triggers Numba JIT compilation — subsequent runs are faster.

---

© 2026 Matthew E. Grahlman. All rights reserved.
