# Kavram grafikleri (Bölüm 2, 4, 10, 12, 16, 17)

Paket kökünden:

    python uygulamalar/kavram-sekilleri/sekiller.py

Betik sekiz kavram şeklini `assets_figures/` altına PDF olarak, şekillerde ve
metinde geçen ara sayıları `sonuclar/sayilar.json` dosyasına yazar.

| Şekil | Dosya | Veri |
|---|---|---|
| 2.2 Çarpıklık ve aşırı basıklık | `b02-carpiklik-basiklik.pdf` | Kuramsal dağılımlar (çarpık normal, t(5), Beta(2,2)) |
| 4.1 Merkezi limit teoremi | `b04-merkezi-limit.pdf` | Simülasyon: üstel anakütle, 20000 tekrar, tohum 20261231 |
| 4.3 Tip I/II hata ve güç | `b04-hata-guc.pdf` | Kuramsal t ve merkezi olmayan t dağılımı (n = 25, μ = .5) |
| 10.3 Anscombe dörtlüsü | `b11-anscombe.pdf` | Anscombe (1973); R `datasets::anscombe` |
| 10.4 Alt grup etkisi | `b11-simpson.pdf` | Kurgusal: 3 grup × 30 gözlem, tohum 20261232 |
| 12.4 ROC eğrisi | `b13-roc.pdf` | `b13-coklu-lojistik/sonuclar/tani.csv` (AUC 0.9371) |
| 16.1 Okul ortalamaları | `b16-okul-ortalamalari.pdf` | `b16-cok-duzeyli-modeller/sonuclar/analiz_verisi.csv` |
| 17.1 Spearman–Brown | `b17-spearman-brown.pdf` | Bölüm 17'deki ham alfa .6296 (5 madde) |

Gerçek veri kullanan iki şekil, ilgili bölümün `analiz.py` betiğinin ürettiği
`sonuclar/` dosyalarını okur; önce o betikler çalıştırılmış olmalıdır (dosyalar
depoda hazır gelir). Gereken paketler: numpy, scipy, pandas, matplotlib.
