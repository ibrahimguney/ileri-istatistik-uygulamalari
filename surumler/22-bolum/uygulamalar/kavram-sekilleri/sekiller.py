"""Kavram grafikleri: Bölüm 2, 4, 10, 12, 16 ve 17'ye eklenen sekiz şekil.

Paket kökünden çalıştırın:  python uygulamalar/kavram-sekilleri/sekiller.py
Simülasyon ve kurgusal veriler tohumla sabitlenmiştir; gerçek veriler kitabın
uygulama klasörlerinden okunur. Şekiller assets_figures/ altına, ara sayılar
sonuclar/sayilar.json dosyasına yazılır.
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

KOK = Path(__file__).resolve().parents[2]
CIKTI = KOK / "assets_figures"
BORDO = "#781e2d"
ALTIN = "#c49b5c"
KOMUR = "#3c3c41"
MAVI = "#2571b5"
KREM = "#f8f4ec"
GRI = "#6e6660"
IZGARA = "#e6e1d8"
META = {"CreationDate": None, "ModDate": None}
SAYILAR = {}


def stil():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": GRI,
        "axes.labelcolor": KOMUR, "xtick.color": KOMUR, "ytick.color": KOMUR,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
        "axes.titlesize": 10, "axes.titlecolor": KOMUR, "legend.frameon": False,
    })


def kaydet(figure, ad):
    figure.savefig(CIKTI / ad, metadata=META)
    plt.close(figure)


def carpiklik_basiklik():
    x = np.linspace(-4, 4, 801)
    figure, axes = plt.subplots(1, 2, figsize=(6.6, 3.0), constrained_layout=True)
    # Sol: aynı ortalama ve varyansa standartlaştırılmış çarpık dağılımlar
    sag = stats.skewnorm(6)
    m, s = sag.mean(), sag.std()
    g1 = float(sag.stats(moments="s"))
    axes[0].plot(x, stats.norm.pdf(x), color=GRI, lw=1.6, ls="--", label="Normal (0)")
    axes[0].plot(x, s * sag.pdf(m + s * x), color=BORDO, lw=2.2, label=f"Sağa çarpık (+{g1:.2f})")
    axes[0].plot(x, s * sag.pdf(m - s * x), color=MAVI, lw=2.2, label=f"Sola çarpık (−{g1:.2f})")
    axes[0].set(title="Çarpıklık", xlabel="Standart puan", ylabel="Yoğunluk", xlim=(-4, 4))
    # Sağ: aynı varyansa ölçeklenmiş ağır ve hafif kuyruklu dağılımlar
    t5 = stats.t(5)
    st = t5.std()
    b = stats.beta(2, 2)
    mb, sb = b.mean(), b.std()
    k_t = float(t5.stats(moments="k"))
    k_b = float(b.stats(moments="k"))
    axes[1].plot(x, stats.norm.pdf(x), color=GRI, lw=1.6, ls="--", label="Normal (0)")
    axes[1].plot(x, st * t5.pdf(st * x), color=BORDO, lw=2.2, label=f"Ağır kuyruklu, t(5) (+{k_t:.1f})")
    axes[1].plot(x, sb * b.pdf(mb + sb * x), color=MAVI, lw=2.2, label=f"Hafif kuyruklu (−{abs(k_b):.2f})")
    axes[1].set(title="Aşırı basıklık", xlabel="Standart puan", xlim=(-4, 4))
    for ax in axes:
        ax.set_ylim(0, .66)
        ax.grid(axis="y", color=IZGARA, lw=.6)
        ax.legend(fontsize=7.6, loc="upper left", ncol=1, handlelength=1.6)
    SAYILAR["carpiklik"] = {"skewnorm6_g1": g1, "t5_kurt": k_t, "beta22_kurt": k_b}
    kaydet(figure, "b02-carpiklik-basiklik.pdf")


def merkezi_limit():
    rng = np.random.default_rng(20261231)
    tekrar = 20000
    figure, axes = plt.subplots(2, 2, figsize=(6.6, 4.6), constrained_layout=True)
    paneller = [(1, "Anakütle: üstel dağılım (n = 1)"), (2, "n = 2"), (10, "n = 10"), (30, "n = 30")]
    for ax, (n, baslik) in zip(axes.ravel(), paneller):
        ort = rng.exponential(1.0, size=(tekrar, n)).mean(axis=1)
        ust = 5 if n == 1 else 3
        ax.hist(ort, bins=np.linspace(0, ust, 61), density=True, color=BORDO, alpha=.30, edgecolor="white", lw=.3)
        x = np.linspace(0, ust, 400)
        if n == 1:
            ax.plot(x, stats.expon.pdf(x), color=BORDO, lw=2, label="Anakütle yoğunluğu (μ = σ = 1)")
            ax.legend(fontsize=7.8, loc="upper right")
        else:
            ax.plot(x, stats.norm.pdf(x, 1, 1 / np.sqrt(n)), color=MAVI, lw=1.8)
            ax.text(.97, .62, "mavi: N(1, 1/n)", transform=ax.transAxes, ha="right", fontsize=7.6, color=MAVI)
        g1 = float(stats.skew(ort))
        ax.text(.97, .55 if n == 1 else .92, f"çarpıklık = {g1:.2f}\nSH = {ort.std(ddof=1):.3f}",
                transform=ax.transAxes, ha="right", va="top", fontsize=8, color=KOMUR)
        ax.axvline(1, color=ALTIN, lw=1.2, ls="--")
        ax.set(title=baslik, xlim=(0, ust))
        ax.grid(axis="y", color=IZGARA, lw=.6)
        SAYILAR.setdefault("mlt", {})[n] = {"skew": g1, "sd": float(ort.std(ddof=1))}
    for ax in axes[1]:
        ax.set_xlabel("Örneklem ortalaması")
    for ax in axes[:, 0]:
        ax.set_ylabel("Yoğunluk")
    kaydet(figure, "b04-merkezi-limit.pdf")


def hata_guc():
    df, ncp, alfa = 24, .5 * np.sqrt(25), .05
    kritik = stats.t.ppf(1 - alfa / 2, df)
    alt = stats.nct(df, ncp)
    beta = alt.cdf(kritik) - alt.cdf(-kritik)
    guc = 1 - beta
    x = np.linspace(-4, 7, 1101)
    h0 = stats.t.pdf(x, df)
    h1 = alt.pdf(x)
    figure, ax = plt.subplots(figsize=(6.6, 3.1), constrained_layout=True)
    ax.fill_between(x, 0, h1, where=np.abs(x) < kritik, color=ALTIN, alpha=.45, lw=0, label=f"Tip II hata β = {beta:.3f}")
    ax.fill_between(x, 0, h1, where=x >= kritik, color=MAVI, alpha=.22, lw=0, label=f"Güç 1 − β = {guc:.3f}")
    ax.fill_between(x, 0, h0, where=np.abs(x) >= kritik, color=BORDO, alpha=.85, lw=0, label=f"Tip I hata α = {alfa:.2f}")
    ax.plot(x, h0, color=BORDO, lw=2)
    ax.plot(x, h1, color=MAVI, lw=2)
    for k in (-kritik, kritik):
        ax.axvline(k, color=KOMUR, lw=1, ls="--")
    ax.text(-.1, stats.t.pdf(0, df) + .012, "$H_0$: μ = 0", color=BORDO, ha="center", fontweight="bold")
    ax.text(kritik + .25, h1.max() + .012, "$H_1$: μ = 0.5", color=MAVI, ha="left", fontweight="bold")
    ax.text(-kritik - .1, .30, f"kritik t = ±{kritik:.3f}", fontsize=8, color=KOMUR, ha="right")
    ax.set(xlabel="t istatistiği (n = 25, sd = 24)", ylabel="Yoğunluk", xlim=(-4, 7), ylim=(0, .46))
    ax.legend(fontsize=8, loc="upper right", bbox_to_anchor=(1.0, 1.0))
    ax.grid(axis="y", color=IZGARA, lw=.6)
    SAYILAR["guc"] = {"kritik": kritik, "beta": beta, "guc": guc}
    kaydet(figure, "b04-hata-guc.pdf")


# Anscombe (1973) dörtlüsü; R datasets::anscombe ile aynı değerler
ANSCOMBE_X = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]
ANSCOMBE_X4 = [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8]
ANSCOMBE_Y = [
    [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68],
    [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74],
    [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73],
    [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89],
]


def anscombe():
    figure, axes = plt.subplots(2, 2, figsize=(6.6, 4.6), sharex=True, sharey=True, constrained_layout=True)
    basliklar = ["I. Doğrusal ilişki", "II. Eğrisel ilişki", "III. Tek uç değer", "IV. Tek kaldıraç noktası"]
    hat_x = np.array([3, 20])
    for i, (ax, baslik) in enumerate(zip(axes.ravel(), basliklar)):
        x = np.array(ANSCOMBE_X4 if i == 3 else ANSCOMBE_X, float)
        y = np.array(ANSCOMBE_Y[i])
        r = np.corrcoef(x, y)[0, 1]
        b1, b0 = np.polyfit(x, y, 1)
        ax.plot(hat_x, b0 + b1 * hat_x, color=ALTIN, lw=1.8)
        ax.scatter(x, y, s=34, color=BORDO, edgecolor="white", lw=.8, zorder=3)
        ax.set_title(baslik)
        ax.text(.04, .95, f"r = {r:.3f}".replace("0.", ".") + f"\nŷ = {b0:.2f} + {b1:.3f}x", transform=ax.transAxes, va="top", fontsize=8)
        ax.grid(color=IZGARA, lw=.6)
        SAYILAR.setdefault("anscombe", []).append({"r": r, "b0": b0, "b1": b1, "ort_y": y.mean(), "sd_y": y.std(ddof=1)})
    for ax in axes[1]:
        ax.set_xlabel("x")
    for ax in axes[:, 0]:
        ax.set_ylabel("y")
    ax.set_xlim(3, 20)
    ax.set_ylim(2.5, 13.5)
    kaydet(figure, "b11-anscombe.pdf")


def simpson():
    rng = np.random.default_rng(20261232)
    renkler = [BORDO, MAVI, ALTIN]
    satirlar = []
    for g, (mx, my) in enumerate([(3, 4), (6, 7), (9, 10)]):
        x = rng.normal(mx, 1.0, 30)
        y = my - .6 * (x - mx) + rng.normal(0, .6, 30)
        satirlar.append(pd.DataFrame({"grup": g + 1, "x": x, "y": y}))
    d = pd.concat(satirlar, ignore_index=True)
    r_tum = np.corrcoef(d.x, d.y)[0, 1]
    figure, axes = plt.subplots(1, 2, figsize=(6.6, 3.1), sharex=True, sharey=True, constrained_layout=True)
    hat = np.array([d.x.min(), d.x.max()])
    b1, b0 = np.polyfit(d.x, d.y, 1)
    axes[0].scatter(d.x, d.y, s=20, color=GRI, alpha=.75, edgecolor="white", lw=.5)
    axes[0].plot(hat, b0 + b1 * hat, color=KOMUR, lw=2)
    axes[0].set_title(f"Tüm örneklem: r = {r_tum:.2f}".replace("0.", "."))
    r_grup = []
    for g, renk in zip([1, 2, 3], renkler):
        a = d[d.grup == g]
        r = np.corrcoef(a.x, a.y)[0, 1]
        r_grup.append(r)
        c1, c0 = np.polyfit(a.x, a.y, 1)
        h = np.array([a.x.min(), a.x.max()])
        axes[1].scatter(a.x, a.y, s=20, color=renk, alpha=.85, edgecolor="white", lw=.5, label=f"Grup {g}: r = {r:.2f}".replace("-0.", "−."))
        axes[1].plot(h, c0 + c1 * h, color=renk, lw=2)
    axes[1].plot(hat, b0 + b1 * hat, color=KOMUR, lw=1.2, ls="--")
    axes[1].set_title("Gruplar ayrı incelendiğinde")
    axes[1].legend(fontsize=7.8, loc="upper left")
    for ax in axes:
        ax.set_xlabel("X")
        ax.grid(color=IZGARA, lw=.6)
    axes[0].set_ylabel("Y")
    SAYILAR["simpson"] = {"r_tum": r_tum, "r_grup": r_grup}
    kaydet(figure, "b11-simpson.pdf")


def roc():
    d = pd.read_csv(KOK / "uygulamalar/b13-coklu-lojistik/sonuclar/tani.csv")
    y = d.hedef14.to_numpy()
    p = d.hedef14_olasilik.to_numpy()
    esikler = np.r_[np.inf, np.sort(np.unique(p))[::-1]]
    tpr = np.array([(p[y == 1] >= c).mean() for c in esikler])
    fpr = np.array([(p[y == 0] >= c).mean() for c in esikler])
    pos, neg = p[y == 1], p[y == 0]
    auc = float(np.mean((pos[:, None] > neg) + .5 * (pos[:, None] == neg)))
    figure, ax = plt.subplots(figsize=(4.4, 4.0), constrained_layout=True)
    # Eşit olasılıklı gruplar doğrusal birleştirilir; böylece alan, bağlara yarım
    # puan veren AUC ile aynı olur (yamuk kuralı).
    assert abs(np.trapezoid(tpr, fpr) - auc) < 1e-12
    ax.fill_between(fpr, 0, tpr, color=BORDO, alpha=.10, lw=0)
    ax.plot(fpr, tpr, color=BORDO, lw=2.2, label=f"Lojistik model, AUC = {auc:.4f}")
    ax.plot([0, 1], [0, 1], color=GRI, ls="--", lw=1, label="Şans düzeyi (AUC = .5)")
    for c, isaret in [(.30, "o"), (.50, "s")]:
        duy, ozg = (pos >= c).mean(), 1 - (neg >= c).mean()
        ax.scatter(1 - ozg, duy, s=60, marker=isaret, color=ALTIN, edgecolor=KOMUR, zorder=4,
                   label=f"c = {c:.2f}: duyarlılık {duy:.3f}, özgüllük {ozg:.3f}")
    ax.set(xlabel="1 − özgüllük (yanlış pozitif oranı)", ylabel="Duyarlılık (doğru pozitif oranı)",
           xlim=(-.02, 1.02), ylim=(-.02, 1.02), aspect="equal")
    ax.legend(fontsize=7.4, loc="lower right")
    ax.grid(color=IZGARA, lw=.6)
    SAYILAR["roc"] = {"auc": auc, "n": int(len(y)), "olay": int(y.sum())}
    kaydet(figure, "b13-roc.pdf")


def okul_ortalamalari():
    d = pd.read_csv(KOK / "uygulamalar/b16-cok-duzeyli-modeller/sonuclar/analiz_verisi.csv")

    g = d.groupby("School").MathAch.agg(["mean", "std", "count"]).sort_values("mean").reset_index()
    gamma, tau, sigma2 = 12.64, 8.61, 39.15  # Bölüm 16 boş model REML kestirimleri
    sh = g["std"] / np.sqrt(g["count"])
    tkrit = stats.t.ppf(.975, g["count"] - 1)
    lam = tau / (tau + sigma2 / g["count"])
    eb = gamma + lam * (g["mean"] - gamma)
    sira = np.arange(1, len(g) + 1)
    figure, ax = plt.subplots(figsize=(6.6, 3.3), constrained_layout=True)
    ax.vlines(sira, g["mean"] - tkrit * sh, g["mean"] + tkrit * sh, color=BORDO, alpha=.35, lw=1.1)
    ax.scatter(sira, g["mean"], s=9, color=BORDO, zorder=3, label="Okul ortalaması ve %95 güven aralığı")
    ax.scatter(sira, eb, s=9, color=ALTIN, marker="D", zorder=4, label="Boş modelden büzülmüş (EB) kestirim")
    ax.axhline(gamma, color=KOMUR, lw=1.1, ls="--")
    ax.text(3, gamma + .5, f"genel ortalama γ̂₀₀ = {gamma:.2f}", fontsize=8, color=KOMUR)
    ax.set(xlabel="Okullar (ortalamaya göre sıralı)", ylabel="Matematik başarısı (MathAch)", xlim=(0, len(g) + 1))
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(axis="y", color=IZGARA, lw=.6)
    ortusmeyen = int(((g["mean"] - tkrit * sh) > gamma).sum() + ((g["mean"] + tkrit * sh) < gamma).sum())
    SAYILAR["okul"] = {"okul": len(g), "min": float(g["mean"].min()), "max": float(g["mean"].max()),
                       "eb_min": float(eb.min()), "eb_max": float(eb.max()), "ga_disarida": ortusmeyen}
    kaydet(figure, "b16-okul-ortalamalari.pdf")


def spearman_brown():
    rho, k0 = .6296, 5
    m = np.arange(1, 31)
    tahmin = (m / k0) * rho / (1 + (m / k0 - 1) * rho)
    figure, ax = plt.subplots(figsize=(6.0, 3.1), constrained_layout=True)
    ax.plot(m, tahmin, color=BORDO, lw=2.2, marker="o", ms=3.5)
    ax.axhline(.80, color=ALTIN, lw=1.4, ls="--")
    ax.text(29.5, .807, "hedef .80", ha="right", fontsize=8, color=KOMUR)
    gerek = .80 * (1 - rho) / (rho * .20) * k0
    for madde, etiket, kayma, hiza in [(5, "5 madde: .630 (gözlenen)", (8, -14), "left"),
                                       (10, "10 madde: .773", (8, -16), "left"),
                                       (12, "12 madde: .803", (-6, 10), "right")]:
        deger = (madde / k0) * rho / (1 + (madde / k0 - 1) * rho)
        ax.scatter(madde, deger, s=60, color=ALTIN if madde != 5 else BORDO, edgecolor=KOMUR, zorder=4)
        ax.annotate(etiket, (madde, deger), xytext=kayma, textcoords="offset points", fontsize=8, color=KOMUR, ha=hiza)
    ax.set(xlabel="Paralel madde sayısı", ylabel="Öngörülen güvenirlik", xlim=(0, 31), ylim=(.2, 1))
    ax.grid(color=IZGARA, lw=.6)
    SAYILAR["sb"] = {"gerekli_madde": gerek, "k10": float(tahmin[9]), "k12": float(tahmin[11])}
    kaydet(figure, "b17-spearman-brown.pdf")


def main():
    stil()
    CIKTI.mkdir(exist_ok=True)
    for f in (carpiklik_basiklik, merkezi_limit, hata_guc, anscombe, simpson, roc, okul_ortalamalari, spearman_brown):
        f()
    yol = Path(__file__).with_name("sonuclar") / "sayilar.json"
    yol.parent.mkdir(exist_ok=True)
    yol.write_text(json.dumps(SAYILAR, ensure_ascii=False, indent=1, default=float))
    print(json.dumps(SAYILAR, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
