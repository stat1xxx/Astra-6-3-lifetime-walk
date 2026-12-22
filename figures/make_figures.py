"""Draws the README figures from analysis/lifetime_walk.py and data/sensitivity.csv."""
import os, sys, csv
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'analysis'))
from lifetime_walk import walk, EARTH_KM, MOON_KM, STEPS_PER_DAY, STRIDE_M
INK, GRID, CY, GOLD, GRN = '#1b2430', '#d9dee5', '#0aa5c2', '#d99a00', '#1f9d55'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': INK, 'axes.grid': True, 'grid.color': GRID,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150})
# 1. distance over a lifetime
age = np.linspace(1, 73, 300); km = STEPS_PER_DAY * 365.25 * (age - 1) * STRIDE_M / 1000
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.plot(age, km / 1000, color=GOLD, lw=2.5)
for k in (1, 2):
    a = 1 + k * EARTH_KM / (STEPS_PER_DAY * 365.25 * STRIDE_M / 1000)
    ax.axhline(k * EARTH_KM / 1000, color=CY, lw=1, ls='--'); ax.text(2, k * EARTH_KM / 1000 + 2, f'{k}x around the Earth', color=CY)
    ax.plot([a], [k * EARTH_KM / 1000], 'o', color=CY); ax.text(a + 0.8, k * EARTH_KM / 1000 - 7, f'age {a:.0f}', color=CY)
ax.set_xlabel('age'); ax.set_ylabel('distance walked (thousand km)'); ax.set_xlim(0, 75)
fig.tight_layout(); fig.savefig(os.path.join(HERE, '01-lifetime.png')); plt.close(fig)
# 2. sensitivity
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'sensitivity.csv'))))
spd = sorted({int(r['steps_per_day']) for r in rows}); st = sorted({float(r['stride_m']) for r in rows})
M = np.array([[float(next(r for r in rows if int(r['steps_per_day']) == a and float(r['stride_m']) == b)['percent_to_moon']) for b in st] for a in spd])
fig, ax = plt.subplots(figsize=(6.5, 4)); ax.grid(False)
im = ax.imshow(M, cmap='YlGnBu', aspect='auto', vmin=0, vmax=100)
ax.set_xticks(range(len(st)), [f'{s:.2f} m' for s in st]); ax.set_yticks(range(len(spd)), [f'{s:,}' for s in spd])
for i in range(len(spd)):
    for j in range(len(st)):
        ax.text(j, i, f'{M[i, j]:.0f}%', ha='center', va='center', color='white' if M[i, j] > 50 else INK, fontweight='bold' if (spd[i] == 4961 and st[j] == 0.70) else None)
ax.set_xlabel('step length'); ax.set_ylabel('steps per day'); ax.set_title('Share of the way to the Moon in 72 years', fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(HERE, '02-sensitivity.png')); plt.close(fig)
# 3. scale: to the Moon
fig, ax = plt.subplots(figsize=(9, 1.8)); ax.grid(False); ax.set_yticks([])
ax.plot([0, MOON_KM / 1000], [0, 0], color=GRID, lw=6, solid_capstyle='round')
f = walk()[1] / 1000
ax.plot([0, f], [0, 0], color=GOLD, lw=6, solid_capstyle='round')
ax.plot([0], [0], 'o', ms=14, color=CY); ax.plot([MOON_KM / 1000], [0], 'o', ms=6, color='#8a96a3')
ax.text(0, 0.35, 'Earth', ha='center'); ax.text(MOON_KM / 1000, 0.35, 'Moon', ha='center'); ax.text(f, -0.55, f'one lifetime: {f:,.0f} thousand km', ha='center', color=GOLD)
ax.set_ylim(-1, 1); ax.set_xlabel('thousand km'); ax.spines['left'].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(HERE, '03-to-the-moon.png')); plt.close(fig)
print('figures written')
