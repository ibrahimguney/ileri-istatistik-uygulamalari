"""Bölüm 12: yarı kısmi (sr) ve kısmi (pr) korelasyonlar, özgün ve ortak açıklanan varyans.

Paket kökünden:  python uygulamalar/b13-coklu-lojistik/ozgun-katki/analiz.py
Veri: ../veri.csv, kaynak satırı 1-60 (bölümdeki çoklu regresyon modeli).
Model: G3 = b0 + b1*G1 + b2*(yaş - 16).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BURASI = Path(__file__).resolve().parent


def r_kare(y, *xs):
    X = np.column_stack([np.ones(len(y)), *xs])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    return 1 - e @ e / np.sum((y - y.mean()) ** 2), b


def main():
    veri = pd.read_csv(BURASI.parent / "veri.csv").iloc[:60]
    y, g1, yas = veri.G3.to_numpy(float), veri.G1.to_numpy(float), veri.age_c.to_numpy(float)
    n, k = len(y), 2
    r2, b = r_kare(y, g1, yas)
    r2_g1, _ = r_kare(y, g1)
    r2_yas, _ = r_kare(y, yas)
    sonuc = {"n": n, "katsayilar": {"sabit": b[0], "G1": b[1], "yas_16": b[2]},
             "R2": r2, "R2_yalniz_G1": r2_g1, "R2_yalniz_yas": r2_yas}
    for ad, r2_eksik, katsayi in [("G1", r2_yas, b[1]), ("yas", r2_g1, b[2])]:
        sr2 = r2 - r2_eksik
        t2 = sr2 * (n - k - 1) / (1 - r2)
        sonuc[ad] = {"sr2": sr2, "sr": np.sign(katsayi) * np.sqrt(sr2), "pr2": sr2 / (1 - r2_eksik),
                     "t2_esit_F_degisim": t2, "p": 2 * stats.t.sf(np.sqrt(t2), n - k - 1)}
    sonuc["ortak_aciklanan"] = r2 - sonuc["G1"]["sr2"] - sonuc["yas"]["sr2"]
    # Kitaptaki değerlerle denetim
    assert round(r2, 4) == .5814 and round(r2_g1, 4) == .5574 and round(r2_yas, 4) == .0333
    assert round(sonuc["yas"]["sr2"], 4) == .0240 and round(sonuc["G1"]["sr2"], 4) == .5482
    assert round(sonuc["ortak_aciklanan"], 4) == .0093 and round(sonuc["yas"]["t2_esit_F_degisim"], 3) == 3.264
    assert round(sonuc["yas"]["pr2"], 3) == .054
    (BURASI / "sonuclar").mkdir(exist_ok=True)
    (BURASI / "sonuclar/ozet.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1, default=float) + "\n")
    print(json.dumps(sonuc, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
