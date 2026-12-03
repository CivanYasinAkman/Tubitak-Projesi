"""Tek degiskenli ln(SDD) modelleri, sdd_ratio_model_jul2025.py ile AYNI SYB seti ve AYNI LOO.

Kompozitte B05 YOK (bantlar: B02 B03 B04 B8A B11), bu yuzden ln(B05), B05/B04, B04+B05 hesaplanamaz.
Hesaplanan: ln(B04-B11), ln(B8A-B11) (onceki modelle tutarli B11 cikarilmis) ve duyarlilik icin ham
ln(B04), ln(B8A); karsilastirma icin onceki ln(B02/B03), ln(B03/B04) ve bos model.
Ciktilar: outputs/sdd_single_feature_jul2025.csv, outputs/sdd_single_feature_jul2025.png
"""
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
prev = pd.read_csv(OUT / "sdd_ratio_syb_jul2025.csv", encoding="utf-8-sig")
use = prev[prev.disarida_neden.isna()].reset_index(drop=True)   # ayni 14 SYB

with rasterio.open(OUT / "glint_composite_jul2025_100m.tif") as s:
    arr = s.read().astype("float64")
    desc, crs, aff, shape = s.descriptions, s.crs, s.transform, (s.height, s.width)
R = {d: arr[i] for i, d in enumerate(desc[:5])}
valid = np.all([np.isfinite(R[b]) for b in R], axis=0)
syb = gpd.read_file(ROOT / "data/syb_polygons/marmara_syb_4326.geojson").to_crs(crs).set_index("SYB")

feat = {k: [] for k in ["ln(B04-B11)", "ln(B8A-B11)", "ln(B04) ham", "ln(B8A) ham", "ln(B02/B03)", "ln(B03/B04)"]}
neg8 = []
for name in use.SYB:
    m = rasterize([(syb.geometry[name], 1)], out_shape=shape, transform=aff, fill=0, dtype="uint8").astype(bool) & valid
    mb = {b: R[b][m].mean() for b in R}
    c4, c8 = mb["B04"] - mb["B11"], mb["B8A"] - mb["B11"]
    neg8.append(100 * float(((R["B8A"] - R["B11"])[m] <= 0).mean()))
    feat["ln(B04-B11)"].append(np.log(c4) if c4 > 0 else np.nan)
    feat["ln(B8A-B11)"].append(np.log(c8) if c8 > 0 else np.nan)
    feat["ln(B04) ham"].append(np.log(mb["B04"]))
    feat["ln(B8A) ham"].append(np.log(mb["B8A"]))
r = use.set_index("SYB")
feat["ln(B02/B03)"] = list(np.log(r["B02/B03"].to_numpy(float)))
feat["ln(B03/B04)"] = list(np.log(r["B03/B04"].to_numpy(float)))

y = use["SDD_bulten_yaz2025"].to_numpy(float)
ly = np.log(y)
n = len(y)


def met(pred):
    e = pred - y
    return 1 - np.sum(e ** 2) / np.sum((y - y.mean()) ** 2), np.sqrt(np.mean(e ** 2)), np.mean(np.abs(e))


rows, preds = [], {}
p0 = np.array([np.exp(np.delete(ly, i).mean()) for i in range(n)])
R2, rmse, mae = met(p0)
rows.append({"ozellik": "bos model", "n": n, "r_ln": np.nan, "b": np.nan, "R2_LOO": R2, "RMSE_LOO_m": rmse, "MAE_LOO_m": mae})
for k, v in feat.items():
    x = np.array(v, float)
    ok = np.isfinite(x)
    if ok.sum() < n:
        rows.append({"ozellik": k, "n": int(ok.sum()), "not": f"{n - ok.sum()} SYB'de tanimsiz (ortalama <= 0)"})
        continue
    b, a = np.polyfit(x, ly, 1)
    pr = np.array([np.exp(np.polyval(np.polyfit(np.delete(x, i), np.delete(ly, i), 1), x[i])) for i in range(n)])
    R2, rmse, mae = met(pr)
    rows.append({"ozellik": k, "n": n, "r_ln": np.corrcoef(x, ly)[0, 1], "b": b, "R2_LOO": R2,
                 "RMSE_LOO_m": rmse, "MAE_LOO_m": mae})
    preds[k] = pr
for k in ["ln(B05)", "B05/B04", "B04+B05"]:
    rows.append({"ozellik": k, "n": 0, "not": "hesaplanamadi: kompozitte B05 yok (yeni indirme gerekir)"})
t = pd.DataFrame(rows)
t.to_csv(OUT / "sdd_single_feature_jul2025.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 200)
print(t.round(3).to_string(index=False))
print("\nB8A-B11 <= 0 piksel orani (%):", dict(zip(use.SYB, np.round(neg8, 1))))
print("Ortalama B8A-B11:", dict(zip(use.SYB, np.round(np.exp(feat['ln(B8A-B11)']), 4))))

# --- Grafik: hesaplanabilen her ozellik icin LOO tahmin vs bulten (kucuk coklu, ayni eksenler)
INK, INK2, GRID, SURF, MARK = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb", "#2a78d6"
ks = list(preds)
nc = 3
nr = int(np.ceil(len(ks) / nc))
fig, axs = plt.subplots(nr, nc, figsize=(4.6 * nc, 4.6 * nr), constrained_layout=True, facecolor=SURF, squeeze=False)
lim = (0, 16)
for ax, k in zip(axs.flat, ks):
    rr = t.set_index("ozellik").loc[k]
    ax.set_facecolor(SURF)
    ax.fill_between(lim, [-2, 14], [2, 18], color=GRID, alpha=0.6, lw=0)
    ax.plot(lim, lim, color=INK2, lw=1, ls="--")
    ax.scatter(y, preds[k], s=40, color=MARK, edgecolor=SURF, linewidth=1.5, zorder=3)
    for xo, yp, lab in zip(y, preds[k], use.SYB):
        ax.annotate(lab.replace("MRM", ""), (xo, yp), xytext=(3, 3), textcoords="offset points", fontsize=7, color=INK2)
    ax.set_title(f"{k}\nR² LOO {rr.R2_LOO:.2f} · RMSE {rr.RMSE_LOO_m:.2f} m · r {rr.r_ln:.2f}",
                 fontsize=9, color=INK, loc="left")
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal"); ax.grid(color=GRID, lw=0.6)
    ax.tick_params(colors=INK2, labelsize=8)
    for sp in ax.spines.values():
        sp.set_color(GRID)
for ax in axs.flat[len(ks):]:
    ax.axis("off")
for ax in axs[-1]:
    ax.set_xlabel("Bülten SDD, yaz 2025 (m)", color=INK2, fontsize=8)
for ax in axs[:, 0]:
    ax.set_ylabel("Tahmin, bir SYB dışarıda (m)", color=INK2, fontsize=8)
fig.suptitle(f"Tek değişkenli ln(SDD) modelleri, aynı {n} SYB. Kesikli: 1:1, gri bant: ±2 m. "
             f"Boş model RMSE {t.RMSE_LOO_m[0]:.2f} m. B05 kompozitte yok.", fontsize=10, color=INK)
fig.savefig(OUT / "sdd_single_feature_jul2025.png", dpi=105, facecolor=SURF)
print(f"\nPNG: {OUT / 'sdd_single_feature_jul2025.png'}")
