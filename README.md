# DA_example

Minimal dynamic aperture (DA) simulation for the HL-LHC with [Xsuite](https://xsuite.readthedocs.io): load the line, create the particles, track, save.

- `hllhc_v19_7TeV_round15cm_xing250_FQ_beambeam.json`: the machine, ready to track
- `run_da.py`: the simulation

## Run

```bash
pip install xtrack==0.104.3 xfields==0.25.18 xobjects==0.6.3 xdeps==0.10.17 xpart==0.23.12 setuptools
pip install cupy-cuda12x        # GPU only, choose the package for your CUDA version
python run_da.py
```

The script tracks Beam 1 for 10^6 turns on one GPU, with 40544 particles: amplitudes from 3 to 10 sigma in steps of 0.03125, angles from 0 to 90 deg in steps of 0.5, delta = 2.28e-4.

On an NVIDIA TITAN V this takes about 40 h. The first GPU run also compiles the code, which takes about 15 min and 19 GB of RAM. `da.csv` is written only at the end.

For a quick test, reduce `n_turns` and the grid. To run on a CPU, change `context` as shown in the script.

The result is `da.csv`, one row per particle: `r` [sigma], `angle` [deg], `lost`, and `turn` (turn of loss, or the last turn if the particle survived). The DA at each angle is the smallest lost amplitude:

```python
import pandas as pd
df = pd.read_csv('da.csv')
da = df[df.lost].groupby('angle').r.min()
print(da.min(), da.mean())
```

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
- Measured multipoles of the triplet, D1 and D2 in IR1 and IR5, from b3/a3 to b15/a15. b1, a1, b2 and a2 are not included.
- No field errors in the arcs or in the other magnets.
- The nonlinear correctors of IR1 and IR5 compensate the errors of the triplet and D1, not those of D2.

**Beam-beam** (weak-strong)
- 1.144e11 protons per bunch, normalised emittance 2.5 um, bunch length 7.61 cm.
- Head-on and long-range lenses in IP1, IP2, IP5 and IP8, for bunch 150 of a 25 ns filling scheme with 2760 bunches.
- With beam-beam the tune is 62.301 / 60.311. This shift is expected, so do not rematch the tune.
- The lenses are computed for this orbit and optics. If you change the crossing angle, the intensity or the optics, they must be configured again.
- `env['beambeam_scale'] = 0` switches beam-beam off, where `env = xt.load(...)`.
