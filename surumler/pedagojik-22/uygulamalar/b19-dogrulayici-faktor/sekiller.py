"""Bölüm 19 grafiği: M1 standart yükleri ve yaklaşık %95 güven aralıkları.

analiz.py bu modülü sonuçları kaydettikten sonra çağırır. Tek başına
çalıştırıldığında sonuclar/correlated_yukler.csv ve ozet.json dosyalarından okur.
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

BORDO = "#781e2d"
MAVI = "#2571b5"
KOMUR = "#3c3c41"
GRI = "#6e6660"
KREM = "#f8f4ec"
META = {"CreationDate": None, "ModDate": None}


def _nokta(value):
    return f"{value:.2f}".replace("0.", ".", 1)


def yuk_araliklari(loadings, n, phi, hedef):
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": GRI, "axes.labelcolor": KOMUR,
        "xtick.color": KOMUR, "ytick.color": KOMUR, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.titleweight": "bold", "axes.titlesize": 10, "axes.titlecolor": KOMUR,
    })
    z = stats.norm.ppf(.975)
    figure, axis = plt.subplots(figsize=(6.6, 4.4), constrained_layout=True)
    rows = list(loadings.itertuples(index=False))
    gap = .8
    positions = {}
    y = 0.0
    for row in rows:
        if row.item == "C1":
            y += gap
        positions[row.item] = y
        y += 1
    for prefix, color, label in [("A", BORDO, "Uyumluluk (A)"), ("C", MAVI, "Sorumluluk (C)")]:
        items = [row for row in rows if row.item.startswith(prefix)]
        ys = [positions[row.item] for row in items]
        axis.axhspan(min(ys) - .5, max(ys) + .5, color=KREM if prefix == "A" else "#eef3f9", zorder=0)
        axis.text(.985, min(ys) - .42, label, transform=axis.get_yaxis_transform(), ha="right", va="top",
                  fontsize=9, fontweight="bold", color=color)
        for row in items:
            yy = positions[row.item]
            half = z * row.loading_std_se
            axis.plot([0, row.loading_std], [yy, yy], color=color, alpha=.25, linewidth=5, solid_capstyle="butt", zorder=1)
            axis.plot([row.loading_std - half, row.loading_std + half], [yy, yy], color=color, linewidth=1.6, zorder=2)
            for end in (row.loading_std - half, row.loading_std + half):
                axis.plot([end, end], [yy - .16, yy + .16], color=color, linewidth=1.6, zorder=2)
            axis.scatter(row.loading_std, yy, s=55, color=color, edgecolor="white", linewidth=1.1, zorder=3)
            axis.text(row.loading_std + half + .015, yy, _nokta(row.loading_std), va="center", fontsize=8.5, color=color)
            axis.text(1.07, yy, _nokta(row.R_squared), transform=axis.get_yaxis_transform(), va="center", ha="right",
                      fontsize=8.5, color=GRI, clip_on=False)
    axis.text(1.07, -.95, "R²", transform=axis.get_yaxis_transform(), ha="right", va="center", fontsize=8.5,
              color=GRI, fontweight="bold", clip_on=False)
    axis.set_yticks([positions[row.item] for row in rows], [row.item for row in rows])
    axis.tick_params(axis="y", length=0)
    axis.set_ylim(y - .4, -1.5)
    axis.set_xlim(0, 1.0)
    axis.set_xticks(np.arange(0, .91, .1), [_nokta(value) if value else "0" for value in np.arange(0, .91, .1)])
    axis.grid(axis="x", color="#e6e1d8", linewidth=.6, zorder=0)
    axis.set_xlabel("Standart yük (nokta) ve yaklaşık %95 güven aralığı (çizgi)")
    axis.set_title(f"M1, yarım B (n = {n}): A–C faktör korelasyonu φ = {_nokta(phi)}", loc="left")
    figure.savefig(hedef, metadata=META)
    plt.close(figure)


def ciz(output, figures):
    output, figures = Path(output), Path(figures)
    figures.mkdir(exist_ok=True)
    summary = json.loads((output / "ozet.json").read_text(encoding="utf-8"))
    loadings = pd.read_csv(output / "correlated_yukler.csv")
    yuk_araliklari(loadings, summary["n"], summary["models"]["correlated"]["phi"], figures / "b15-yuk-araliklari.pdf")


if __name__ == "__main__":
    directory = Path(__file__).parent
    ciz(directory / "sonuclar", directory.parent.parent / "assets_figures")
