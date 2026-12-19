# DA_example

Minimal dynamic aperture (DA) simulation for the HL-LHC with [Xsuite](https://xsuite.readthedocs.io): load the line, create the particles, track, save.

- `hllhc_v19_7TeV_round15cm_xing250_FQ_arcs_beambeam.json`: the machine, ready to track
- `run_da.py`: the simulation
- `results/`: the result of `run_da.py`, a DA map over 10^6 turns

## Run

```bash
pip install xtrack==0.104.3 xfields==0.25.18 xobjects==0.6.3 xdeps==0.10.17 xpart==0.23.12 setuptools
pip install cupy-cuda12x        # GPU only, choose the package for your CUDA version
python run_da.py
```

The script tracks Beam 1 for 10^6 turns on one GPU, with 40544 particles: amplitudes from 3 to 10 sigma in steps of 0.03125, angles from 0 to 90 deg in steps of 0.5, delta = 2.28e-4.

On an NVIDIA TITAN V this takes about 100 h (extrapolated from a short run). The first GPU run also compiles the code, which takes about 15 min and 19 GB of RAM. `da.csv` is written only at the end.

For a quick test, reduce `n_turns` and the grid. To run on a CPU, change `context` as shown in the script.

The result is `da.csv`, one row per particle: `r` [sigma], `angle` [deg], `lost`, and `turn` (turn of loss, or the last turn if the particle survived). The DA at each angle is the smallest lost amplitude:

```python
import pandas as pd
df = pd.read_csv('da.csv')
da = df[df.lost].groupby('angle').r.min()
print(da.min(), da.mean())
```

## Results

`results/` holds the output of this simulation: the JSON of this repository, B1, the same grid, 10^6 turns.

- `da.csv`: one row per particle, same format as the output of `run_da.py`
- `da_per_angle.csv`: DA of each angle after 10^4, 10^5 and 10^6 turns (empty if no particle up to 10 sigma was lost)
- `da_vs_turns.csv`: minimum and mean DA over the angles, and minimum over the 5 angles, as a function of the number of turns
- `dense_da_map_1000000turns.png`: turn of loss of each initial condition, with the DA border and the 5 angles of the usual DA scans (15, 30, 45, 60, 75 deg); drawn by `python plot_map.py da.csv`

After 10^6 turns, 16590 of the 40544 particles are lost. The DA is 5.19 sigma at minimum (at 39.5 deg) and 6.35 sigma on average over the angles. Over the 5 angles alone the minimum is 5.72 sigma (at 45 deg).

![DA map](results/dense_da_map_1000000turns.png)

The grid was split in 4 parts (particle index modulo 4), each tracked on one GPU on the CERN HTCondor batch service (Xsuite versions above, CuPy 13.6.0):

| Part | GPU | Time per turn | Total time |
|---|---|---|---|
| 0 | NVIDIA Tesla V100S-PCIE-32GB | 0.085 s | 23.6 h |
| 1 | NVIDIA Tesla V100S-PCIE-32GB | 0.087 s | 24.2 h |
| 2 | NVIDIA Tesla V100-PCIE-32GB | 0.097 s | 26.9 h |
| 3 | NVIDIA Tesla V100-PCIE-32GB | 0.096 s | 26.7 h |

## What is in the JSON

An `xtrack` environment with both beams, `b1` and `b2`. Tune, chromaticity, crossing, corrections and beam-beam are already set.

**Machine:** HL-LHC v19 at the end of levelling

| | |
|---|---|
| Energy | 7 TeV |
| Optics | round, beta* = 15 cm in IP1 and IP5 |
| Half crossing angle | 250 urad in IP1 (horizontal) and IP5 (vertical), 200 urad in IP2, 170 urad in IP8 (both vertical) |
| Crab cavities | on, -190 urad in IP1 and IP5 |
| Landau octupoles | -60 A |
| Tune, chromaticity | 62.31 / 60.32, 15 / 15 (without beam-beam) |
| Linear coupling | \|C-\| = 0.001 |
| RF voltage | 16 MV |

**Field errors**
- Multipoles from b3/a3 to b15/a15. b1, a1, b2 and a2 are switched off everywhere.
- Triplet, D1 and D2 in IR1 and IR5: measured errors. The nonlinear correctors of IR1 and IR5 compensate the triplet and D1, not D2.
- Arcs: one seed (number 6) of the WISE tables, on the main dipoles and quadrupoles and on the other magnets in the tables.
- The spool pieces MCS and MCD correct the b3 and b5 of the main dipoles, arc by arc. In arc 78 they reach their maximum strength, so about 8% of the b3 and 25% of the b5 are left there. b4 is not corrected: the MCO are off.
- `env['on_error_arc_k2'] = 0` switches off the arc b3 (`k2s` for a3, `k3` for b4, and so on), where `env = xt.load(...)`. The correctors do not follow: they stay at the values matched with all errors on.

**Beam-beam** (weak-strong)
- 1.144e11 protons per bunch, normalised emittance 2.5 um, bunch length 7.61 cm.
- Head-on and long-range lenses in IP1, IP2, IP5 and IP8, for bunch 150 of a 25 ns filling scheme with 2760 bunches.
- With beam-beam the tune is 62.301 / 60.311. This shift is expected, so do not rematch the tune.
- The lenses are computed for this orbit and optics. If you change the crossing angle, the intensity or the optics, they must be configured again.
- `env['beambeam_scale'] = 0` switches beam-beam off, where `env = xt.load(...)`.
