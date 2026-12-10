import json, sys, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
d = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); out.parent.mkdir(parents=True, exist_ok=True)
c = d['charts'][0]; x = np.arange(len(c['x'])); yrs = [int(v[:4]) for v in c['x']]
plt.rcParams.update({'font.size': 22, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False, 'xtick.color': '#4a5864', 'ytick.color': '#4a5864', 'axes.edgecolor': '#c8ced3'})
f, ax = plt.subplots(figsize=(16, 9), dpi=100); f.subplots_adjust(left=.06, right=.97, top=.94, bottom=.1)
ax.grid(axis='y', color='#e6e9ec', lw=1.2); ax.tick_params(length=0, pad=10); ax.axhline(0, color='#9aa6b0', lw=1.2)
g = np.array(c['series'][0]['data'], float); s = np.array(c['series'][1]['data'], float)
ax.fill_between(x, s, g, where=g > s, color='#c2410c', alpha=.12, lw=0)
ax.plot(x, g, color='#c2410c', lw=4); ax.plot(x, s, color='#0b4f6c', lw=3)
k = [i for i, y in enumerate(yrs) if y % 20 == 0]; ax.set_xticks(k); ax.set_xticklabels([yrs[i] for i in k])
f.savefig(out, format='jpg', pil_kwargs={'quality': 85, 'optimize': True, 'progressive': True}); print(out.stat().st_size)
