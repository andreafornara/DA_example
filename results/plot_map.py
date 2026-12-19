"""Dense DA map from da.csv (written by run_da.py): turn of loss of each initial condition and DA border.
usage: python plot_map.py [da.csv] [output.png]
DA of an angle = smallest initial amplitude lost within the tracked turns (10 sigma if none is lost).
The 5 angles (15, 30, 45, 60, 75 deg) are those of the usual DA scans.
"""
import shutil, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

src = sys.argv[1] if len(sys.argv) > 1 else 'da.csv'
dst = sys.argv[2] if len(sys.argv) > 2 else 'dense_da_map_1000000turns.png'
d = pd.read_csv(src)
n = int(d.turn.max()); TOP = 10.; S5 = [15., 30., 45., 60., 75.]
A = np.sort(d.angle.unique()); R = np.sort(d.r.unique())
b = d[d.lost].groupby('angle').r.min().reindex(A).fillna(TOP)
print(f'{n} turns: lost {d.lost.sum()}/{len(d)}; DA min {b.min():.2f} sigma at {b.idxmin()} deg, mean {b.mean():.2f} sigma; 5 angles minimum {b[S5].min():.2f} sigma')

plt.rcParams.update({'text.usetex': bool(shutil.which('latex')), 'font.family': 'serif', 'font.size': 12, 'savefig.dpi': 300})
fig, ax = plt.subplots(figsize=(7.6, 7.0)); fig.subplots_adjust(left=.09, right=.97, top=.87, bottom=.08)
g = np.maximum(d.pivot(index='r', columns='angle', values='turn').reindex(index=R, columns=A).values, 1).astype(float)
core = np.arange(0, R[0] - 1e-9, .25)  # below the first amplitude of the grid: stable
RR, AA = np.meshgrid(np.r_[core, R], np.deg2rad(A), indexing='ij')
im = ax.pcolormesh(RR * np.cos(AA), RR * np.sin(AA), np.vstack([np.full((len(core), len(A)), float(n)), g]),
                   cmap='viridis', norm=LogNorm(10 ** np.floor(np.log10(g.min())), n), shading='gouraud', rasterized=True)
th = np.deg2rad(b.index.values)
ax.plot(b * np.cos(th), b * np.sin(th), color='#d62728', lw=1.2, label=rf'DA border, minimum {b.min():.2f}$\sigma$')
for i, a in enumerate(S5):
    c, s = np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a))
    ax.plot([0, TOP * c], [0, TOP * s], ls='--', color='0.3', lw=.8)
    ax.plot(b[a] * c, b[a] * s, 'o', color='white', mec='black', ms=7, zorder=5,
            label=rf'5 angles of the scans, minimum {b[S5].min():.2f}$\sigma$' if i == 0 else None)
ax.set(xlim=(0, TOP), ylim=(0, TOP), aspect='equal', xlabel=r'$x_n$ ($\sigma$)', ylabel=r'$y_n$ ($\sigma$)')
ax.legend(loc='upper right', fontsize=10, framealpha=.95, edgecolor='none')
nt = f'{n:,}'.replace(',', r'\,')
fig.colorbar(im, ax=ax, pad=.02, fraction=.045).set_label(rf'turn of loss (stable: {nt})')
fig.suptitle(r'HL-LHC v1.9, end of levelling ($\beta^*$ = 15 cm, beam-beam, arc errors), $Q$ = 62.31/60.32, $Q^\prime$ = 15, $I_{MO}$ = $-$60 A'
             + '\n' + rf'$\delta_0$ = 2.28$\times$10$^{{-4}}$ ($\frac{{2}}{{3}}$ of the bucket), {nt} turns, {len(d)} initial conditions'
             rf' ($\Delta r$ = 0.03125$\sigma$, $\Delta\theta$ = 0.5$^\circ$)', fontsize=12, y=.975)
fig.savefig(dst, bbox_inches='tight', pad_inches=.08); print('plot:', dst)
