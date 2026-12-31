"""Bölüm 2: çarpıklık ve aşırı basıklık katsayıları (g1, g2, G1, G2, SH).

Paket kökünden:  python uygulamalar/b02-betimsel-istatistik/carpiklik-basiklik/analiz.py
Veri: ../notlar.csv (UCI Student Performance, Portekizce dersi, ilk 80 kayıt).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BURASI = Path(__file__).resolve().parent


def katsayilar(x):
    x = np.asarray(x, float)
    n = len(x)
    d = x - x.mean()
    m2, m3, m4 = (np.mean(d ** k) for k in (2, 3, 4))
    g1 = m3 / m2 ** 1.5
    g2 = m4 / m2 ** 2 - 3
    G1 = g1 * np.sqrt(n * (n - 1)) / (n - 2)
    G2 = (n - 1) * ((n + 1) * g2 + 6) / ((n - 2) * (n - 3))
    # SciPy'nin yanlılık düzeltmeli hesabıyla bağımsız denetim
    assert np.isclose(G1, stats.skew(x, bias=False)) and np.isclose(G2, stats.kurtosis(x, bias=False))
    return {"n": n, "g1": g1, "g2": g2, "G1": G1, "G2": G2}


def standart_hatalar(n):
    ses = np.sqrt(6 * n * (n - 1) / ((n - 2) * (n + 1) * (n + 3)))
    sek = 2 * ses * np.sqrt((n ** 2 - 1) / ((n - 3) * (n + 5)))
    return {"SH_carpiklik": ses, "SH_basiklik": sek}


def main():
    veri = pd.read_csv(BURASI.parent / "notlar.csv")
    sonuc = {
        "G3": katsayilar(veri.G3),
        "G1": katsayilar(veri.G1),
        "G1_kaynak_satir_1_haric": katsayilar(veri.loc[veri.kaynak_satir != 1, "G1"]),
        "standart_hatalar_n80": standart_hatalar(len(veri)),
    }
    kitap = {("G3", "G1"): .2116, ("G3", "G2"): -.0781, ("G1", "G1"): -1.3040, ("G1", "G2"): 6.9377,
             ("G1_kaynak_satir_1_haric", "G1"): .3586, ("G1_kaynak_satir_1_haric", "G2"): -.2286}
    for (anahtar, ad), deger in kitap.items():
        assert round(sonuc[anahtar][ad], 4) == deger, (anahtar, ad, sonuc[anahtar][ad])
    assert round(sonuc["standart_hatalar_n80"]["SH_carpiklik"], 4) == .2689
    assert round(sonuc["standart_hatalar_n80"]["SH_basiklik"], 4) == .5318
    (BURASI / "sonuclar").mkdir(exist_ok=True)
    (BURASI / "sonuclar/ozet.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1, default=float) + "\n")
    print(json.dumps(sonuc, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
