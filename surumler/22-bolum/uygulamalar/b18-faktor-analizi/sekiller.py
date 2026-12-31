"""Bölüm 18 grafikleri: paralel analiz ile örüntü ve yapı matrisleri.

analiz.py bu modülü sonuçları hesapladıktan sonra çağırır. Tek başına
çalıştırıldığında sonuclar/ozet.json dosyasından okur; hesap yinelenmez.
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

BORDO = "#781e2d"
ALTIN = "#c49b5c"
KOMUR = "#3c3c41"
MAVI = "#2571b5"
KREM = "#f8f4ec"
GRI = "#6e6660"
META = {"CreationDate": None, "ModDate": None}


def _stil():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": GRI,
        "axes.labelcolor": KOMUR, "xtick.color": KOMUR, "ytick.color": KOMUR,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
        "axes.titlesize": 10, "axes.titlecolor": KOMUR, "legend.frameon": False,
    })


def paralel_analiz(parallel, hedef):
    _stil()
    figure, axes = plt.subplots(1, 2, figsize=(6.6, 3.7), constrained_layout=True)
    positions = np.arange(1, 11)
    basliklar = {"PCA": "PCA sürümü (köşegen 1)", "SMC": "SMC sürümü (köşegen SMC)"}
    for axis, label in zip(axes, ["PCA", "SMC"]):
        observed = np.asarray(parallel[label]["observed"])
        reference = np.asarray(parallel[label]["reference95"])
        kept = int(parallel[label]["consecutive_retained"])
        axis.axvspan(.5, kept + .5, color=KREM, zorder=0)
        axis.fill_between(positions, observed, reference, where=observed >= reference,
                          interpolate=True, color=BORDO, alpha=.14, linewidth=0, zorder=1)
        axis.plot(positions, reference, "--", color=ALTIN, linewidth=2, zorder=2, label="Permütasyon %95 referansı")
        axis.plot(positions, observed, "-", color=BORDO, linewidth=2, zorder=3)
        axis.scatter(positions[:kept], observed[:kept], s=46, color=BORDO, edgecolor="white", linewidth=1, zorder=4,
                     label="Gözlenen, referansı aşıyor")
        axis.scatter(positions[kept:], observed[kept:], s=40, facecolor="white", edgecolor=BORDO, linewidth=1.4, zorder=4,
                     label="Gözlenen, referansın altında")
        axis.axhline(0, color=GRI, linewidth=.6, zorder=1)
        for position in range(min(kept, 2)):
            axis.annotate(f"{observed[position]:.2f}", (positions[position], observed[position]),
                          xytext=(7, 2), textcoords="offset points", fontsize=8, color=BORDO)
        top = axis.get_ylim()[1]
        axis.text(kept + .55, top * .97, f"Öneri: {kept} boyut", ha="left", va="top", fontsize=9,
                  fontweight="bold", color=BORDO,
                  bbox={"boxstyle": "round,pad=.3", "facecolor": "white", "edgecolor": BORDO, "linewidth": .8})
        axis.set(xlabel="Sıralı özdeğer", ylabel="Özdeğer", title=basliklar[label], xticks=positions, xlim=(.5, 10.5))
        axis.grid(axis="y", color="#e6e1d8", linewidth=.6)
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=8)
    figure.savefig(hedef, metadata=META)
    plt.close(figure)


def _parlaklik(rgb):
    kanal = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb[:3]]
    return .2126 * kanal[0] + .7152 * kanal[1] + .0722 * kanal[2]


def _yazi_bicimi(zemin, koyu):
    """Zemine göre yazı rengi. WCAG 4.5:1 kontrastı beyaz veya koyu yazıyla sağlanamıyorsa
    (orta tonlar) koyu yazı beyaz bir zemin kutusu içinde verilir."""
    from matplotlib.colors import to_rgb
    lz, lk = _parlaklik(zemin), _parlaklik(to_rgb(koyu))
    beyaz = 1.05 / (lz + .05)
    koyu_oran = (max(lz, lk) + .05) / (min(lz, lk) + .05)
    if max(beyaz, koyu_oran) >= 4.5:
        return {"color": "white" if beyaz > koyu_oran else koyu}
    return {"color": koyu, "bbox": {"boxstyle": "round,pad=.15", "facecolor": "white", "edgecolor": "none"}}


def oruntu_yapi(pattern, structure, phi, names, hedef):
    _stil()
    pattern, structure = np.asarray(pattern), np.asarray(structure)
    cmap = LinearSegmentedColormap.from_list("kitap", [MAVI, "#dbe8f4", "#ffffff", "#f1dcdc", BORDO])
    figure, axes = plt.subplots(1, 2, figsize=(6.6, 4.4), constrained_layout=True)
    for axis, matrix, title in zip(axes, [pattern, structure], ["Örüntü matrisi", "Yapı matrisi"]):
        image = axis.imshow(matrix, cmap=cmap, vmin=-.8, vmax=.8, aspect="auto")
        for row in range(len(names)):
            primary = 0 if row < 5 else 1
            for column in range(2):
                value = matrix[row, column]
                strong = column == primary
                axis.text(column, row, f"{value:.2f}".replace("0.", ".", 1).replace("-.", "−."), ha="center", va="center",
                          fontsize=9.5 if strong else 8.5, fontweight="bold" if strong else "normal",
                          **_yazi_bicimi(image.cmap(image.norm(value)), KOMUR if strong else GRI))
            axis.add_patch(Rectangle((primary - .5, row - .5), 1, 1, fill=False, edgecolor=KOMUR, linewidth=1.1))
        axis.axhline(4.5, color=KOMUR, linewidth=1.6)
        axis.set_xticks([0, 1], ["Faktör A", "Faktör C"])
        axis.xaxis.tick_top()
        axis.set_yticks(np.arange(len(names)), names)
        axis.tick_params(length=0)
        for spine in axis.spines.values():
            spine.set_visible(False)
        axis.set_title(title, pad=22)
    for start, text, color in [(0, "Uyumluluk\nmaddeleri", BORDO), (5, "Sorumluluk\nmaddeleri", MAVI)]:
        axes[0].annotate("", xy=(-1.05, start - .4), xytext=(-1.05, start + 4.4), xycoords="data",
                         arrowprops={"arrowstyle": "-", "color": color, "linewidth": 2.2}, annotation_clip=False)
        axes[0].text(-1.2, start + 2, text, rotation=90, ha="right", va="center", color=color, fontsize=8.5,
                     fontweight="bold", clip_on=False)
    bar = figure.colorbar(image, ax=axes, shrink=.7, pad=.02)
    bar.set_label("Yük / korelasyon", color=KOMUR, labelpad=6)
    bar.outline.set_visible(False)
    figure.supxlabel(f"Çerçeveli hücreler beklenen birincil yüklerdir.  Faktör korelasyonu φ = {phi:.2f}".replace("0.", ".", 1)
                     + "  (yapı = örüntü × Φ)", fontsize=8.5, color=KOMUR)
    figure.savefig(hedef, metadata=META)
    plt.close(figure)


def ciz(results, figures):
    figures = Path(figures)
    figures.mkdir(exist_ok=True)
    paralel_analiz(results["parallel"], figures / "b14-paralel-analiz.pdf")
    rotation = results["rotation"]
    oruntu_yapi(rotation["pattern"], rotation["structure"], rotation["phi"][0][1], results["items"],
                figures / "b14-oruntu-yapi.pdf")


if __name__ == "__main__":
    directory = Path(__file__).parent
    ciz(json.loads((directory / "sonuclar/ozet.json").read_text(encoding="utf-8")),
        directory.parent.parent / "assets_figures")
