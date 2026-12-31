"""Bölüm 17: Spearman-Brown öngörüsü ve Cohen kappa.

Paket kökünden:  python uygulamalar/b17-guvenirlik/uzunluk-uyum/analiz.py
Spearman-Brown: ../puanlanmis_A.csv (A1 çevrilmiş beş A maddesi, tam kayıtlar).
Kappa: bölümdeki KURGUSAL iki puanlayıcı tablosu (50 kompozisyon); gerçek veri değildir.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

BURASI = Path(__file__).resolve().parent


def cronbach_alfa(maddeler):
    k = maddeler.shape[1]
    return k / (k - 1) * (1 - maddeler.var(ddof=1).sum() / maddeler.sum(axis=1).var(ddof=1))


def spearman_brown(rho, kat):
    return kat * rho / (1 + (kat - 1) * rho)


def gereken_kat(rho, hedef):
    return hedef * (1 - rho) / (rho * (1 - hedef))


def cohen_kappa(tablo):
    tablo = np.asarray(tablo, float)
    n = tablo.sum()
    po = np.trace(tablo) / n
    pe = float(tablo.sum(axis=1) @ tablo.sum(axis=0)) / n ** 2
    return {"n": n, "p_o": po, "p_e": pe, "kappa": (po - pe) / (1 - pe), "p_e_bolu_p_o": pe / po}


def main():
    a = pd.read_csv(BURASI.parent / "puanlanmis_A.csv")[["A1", "A2", "A3", "A4", "A5"]].dropna()
    alfa = cronbach_alfa(a)
    kat_80 = gereken_kat(alfa, .80)
    sb = {"n": len(a), "ham_alfa_5_madde": alfa, "on_madde": spearman_brown(alfa, 2),
          "hedef_80_kat": kat_80, "hedef_80_madde": 5 * kat_80,
          "madde_sayisina_gore": {m: spearman_brown(alfa, m / 5) for m in range(1, 31)}}
    # Satırlar 1. puanlayıcı, sütunlar 2. puanlayıcı: zayıf, orta, iyi
    tablo = [[14, 3, 1], [2, 16, 2], [0, 2, 10]]
    kappa = cohen_kappa(tablo)
    kappa["tablo"] = tablo
    assert round(alfa, 4) == .6296 and round(sb["on_madde"], 4) == .7727 and round(kat_80, 2) == 2.35
    assert round(kappa["p_e"], 4) == .3456 and round(kappa["kappa"], 3) == .694 and round(kappa["p_e_bolu_p_o"], 3) == .432
    sonuc = {"spearman_brown": sb, "cohen_kappa_kurgusal": kappa}
    (BURASI / "sonuclar").mkdir(exist_ok=True)
    (BURASI / "sonuclar/ozet.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1, default=float) + "\n")
    print(json.dumps({k: v for k, v in sb.items() if k != "madde_sayisina_gore"} | {"kappa": kappa}, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
