"""SYB duzeyinde ilk SDD modeli: Temmuz 2025 parlama kompoziti (Sen2Cor L2A, 100 m) + bulten yaz 2025.

Girdi (yeni indirme YOK):
  outputs/glint_composite_jul2025_100m.tif   B02 B03 B04 B8A B11(=G) ... (ham BOA, G<=0.02 secilmis piksel)
  data/syb_polygons/marmara_syb_4326.geojson
  data/bulten_sdd/marmara_sdd_syb_sekil4_6.csv  (temmuz_agustos_2025_arti sutunu)
Reflektans: Bx' = Bx - B11 (ayni piksel, ayni gun; basit SWIR cikarma, glint_test_bandirma.py ile ayni fikir).
SYB orani: SYB icindeki gecerli su piksellerinin ortalama Bx' degerlerinin orani (orani-ortalama yerine
  ortalamanin orani: B04' sifira yakin oldugundan piksel oranlari kararsiz). Piksel oran medyani duyarlilik icin.
Model: ln(SDD) = a + b ln(oran), her oran icin ayri (2 parametre). Bir-SYB-disarida capraz dogrulama.
Ciktilar: outputs/sdd_ratio_syb_jul2025.csv, outputs/sdd_ratio_loo_jul2025.csv, outputs/sdd_ratio_loo_jul2025.png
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
COL = "temmuz_agustos_2025_arti"
MIN_PX = 50  # en az 0,5 km2 gecerli su

# Disarida birakilanlar (CLAUDE.md kararlari)
EXCL_POLY = {"MRM01", "MRM11", "MRM12", "MRM13", "MRM15"}   # guvenilmeyen poligonlar
EXCL_HIDDEN = {"MRM16"}                                        # yaz 2025 isareti gizli, tahmini (~3,7)
EXCL_OPEN = {"ACIK", "MRMDG", "MRMDK", "MRM22"}                # acik deniz / bultende karsiligi yok

with rasterio.open(OUT / "glint_composite_jul2025_100m.tif") as s:
    arr = s.read().astype("float64")
    desc, crs, aff, shape = s.descriptions, s.crs, s.transform, (s.height, s.width)
R = {d: arr[i] for i, d in enumerate(desc[:5])}
C = {b: R[b] - R["B11"] for b in ("B02", "B03", "B04")}
valid = np.isfinite(R["B02"]) & np.isfinite(R["B03"]) & np.isfinite(R["B04"]) & np.isfinite(R["B11"])

syb = gpd.read_file(ROOT / "data/syb_polygons/marmara_syb_4326.geojson").to_crs(crs)
bul = pd.read_csv(ROOT / "data/bulten_sdd/marmara_sdd_syb_sekil4_6.csv", encoding="utf-8-sig")
bul = bul.set_index("SYB")

rows = []
for _, r in syb.iterrows():
    m = rasterize([(r.geometry, 1)], out_shape=shape, transform=aff, fill=0, dtype="uint8").astype(bool)
    w = m & valid
    n = int(w.sum())
    row = {"SYB": r.SYB, "poligon_px": int(m.sum()), "gecerli_su_px": n,
           "SDD_bulten_yaz2025": bul[COL].get(r.SYB, np.nan) if r.SYB in bul.index else np.nan}
    if n:
        mb = {b: C[b][w].mean() for b in C}
        row.update({f"{b}_eksi_B11_ort": mb[b] for b in mb})
        row["B04_eksi_B11_negatif_%"] = 100 * float((C["B04"][w] <= 0).mean())
        row["B11_ort"] = R["B11"][w].mean()
        row["B03/B04"] = mb["B03"] / mb["B04"] if mb["B04"] > 0 else np.nan
        row["B02/B03"] = mb["B02"] / mb["B03"] if mb["B03"] > 0 else np.nan
        pos = w & (C["B03"] > 0) & (C["B04"] > 0) & (C["B02"] > 0)
        row["B03/B04_piksel_medyan"] = np.median(C["B03"][pos] / C["B04"][pos]) if pos.any() else np.nan
        row["B02/B03_piksel_medyan"] = np.median(C["B02"][pos] / C["B03"][pos]) if pos.any() else np.nan
    if r.SYB in EXCL_POLY:
        why = "guvenilmeyen poligon"
    elif r.SYB in EXCL_HIDDEN:
        why = "yaz 2025 isareti gizli/tahmini"
    elif r.SYB in EXCL_OPEN:
        why = "acik deniz / bultende yok"
    elif not np.isfinite(row["SDD_bulten_yaz2025"]):
        why = "bulten degeri yok"
    elif n < MIN_PX:
        why = f"gecerli su pikseli < {MIN_PX}"
    elif not (np.isfinite(row["B03/B04"]) and np.isfinite(row["B02/B03"])):
        why = "B11 cikarma fazla duzeltme (ortalama B04-B11 <= 0)"
    else:
        why = ""
    row["disarida_neden"] = why
    rows.append(row)
# Bultende olup poligonu olmayanlar
for s_ in bul.index:
    if s_ not in set(syb.SYB):
        rows.append({"SYB": s_, "SDD_bulten_yaz2025": bul.loc[s_, COL],
                     "disarida_neden": "poligon yok (acik deniz)" if s_ in EXCL_OPEN else "poligon yok"})
tab = pd.DataFrame(rows).sort_values("SYB").reset_index(drop=True)
tab.to_csv(OUT / "sdd_ratio_syb_jul2025.csv", index=False, encoding="utf-8-sig")

use = tab[tab.disarida_neden == ""].reset_index(drop=True)
print(f"Kullanilan SYB ({len(use)}): {', '.join(use.SYB)}")
print("Disarida birakilanlar:")
for _, r in tab[tab.disarida_neden != ""].iterrows():
    print(f"  {r.SYB:8s} {r.disarida_neden}")


def fit(x, y):
    b, a = np.polyfit(x, y, 1)
    return a, b


def metrics(obs, pred):
    e = pred - obs
    return {"R2": 1 - np.sum(e ** 2) / np.sum((obs - obs.mean()) ** 2),
            "RMSE_m": float(np.sqrt(np.mean(e ** 2))), "MAE_m": float(np.mean(np.abs(e))),
            "bias_m": float(np.mean(e))}


y_obs = use["SDD_bulten_yaz2025"].to_numpy(float)
ly = np.log(y_obs)
res, loo_rows = {}, {"SYB": use.SYB, "SDD_bulten": y_obs}
# Bos model: SDD = digerlerinin geometrik ortalamasi (1 parametre) -> oranin bir sey katip katmadigi
null = np.array([np.exp(np.delete(ly, i).mean()) for i in range(len(ly))])
res["bos_model"] = {"a": np.exp(ly.mean()), "b": np.nan, "R2_ic": 0.0, **{k + "_LOO": v for k, v in metrics(y_obs, null).items()}}
loo_rows["tahmin_bos_model"] = null
for ratio in ("B03/B04", "B02/B03"):
    lx = np.log(use[ratio].to_numpy(float))
    a, b = fit(lx, ly)
    ins = np.exp(a + b * lx)
    pred = np.empty_like(y_obs)
    for i in range(len(y_obs)):
        k = np.arange(len(y_obs)) != i
        ai, bi = fit(lx[k], ly[k])
        pred[i] = np.exp(ai + bi * lx[i])
    r_ln = np.corrcoef(lx, ly)[0, 1]
    res[ratio] = {"a": a, "b": b, "R2_ic": metrics(y_obs, ins)["R2"], "r_ln": r_ln,
                  **{k + "_LOO": v for k, v in metrics(y_obs, pred).items()}}
    loo_rows[f"tahmin_LOO_{ratio}"] = pred
    loo_rows[f"tahmin_ic_{ratio}"] = ins

rt = pd.DataFrame(res).T
print("\n=== Model sonuclari (SDD metre olcegi; LOO = bir SYB disarida) ===")
print(rt.round(3).to_string())
loo = pd.DataFrame(loo_rows)
loo.to_csv(OUT / "sdd_ratio_loo_jul2025.csv", index=False, encoding="utf-8-sig")
rt.to_csv(OUT / "sdd_ratio_model_metrics_jul2025.csv", encoding="utf-8-sig")
print("\nSYB tablosu:")
print(use[["SYB", "gecerli_su_px", "SDD_bulten_yaz2025", "B03/B04", "B02/B03",
           "B03/B04_piksel_medyan", "B02/B03_piksel_medyan", "B04_eksi_B11_negatif_%"]].round(3).to_string(index=False))

# --- Grafik: LOO tahmin vs bulten, iki oran yan yana (tek seri, tek eksen her panelde)
INK, INK2, GRID, SURF, MARK = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb", "#2a78d6"
fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), constrained_layout=True, facecolor=SURF)
lim = (0, max(16, np.nanmax(y_obs) + 1))
for ax, ratio in zip(axs, ("B03/B04", "B02/B03")):
    p = loo[f"tahmin_LOO_{ratio}"].to_numpy()
    ax.set_facecolor(SURF)
    ax.fill_between(lim, [lim[0] - 2, lim[1] - 2], [lim[0] + 2, lim[1] + 2], color=GRID, alpha=0.6, lw=0,
                    label="±2 m (bülten belirsizliği ~1-3 m)")
    ax.plot(lim, lim, color=INK2, lw=1, ls="--", label="1:1")
    ax.scatter(y_obs, p, s=46, color=MARK, edgecolor=SURF, linewidth=1.5, zorder=3)
    for xo, yp, lab in zip(y_obs, p, loo.SYB):
        ax.annotate(lab.replace("MRM", ""), (xo, yp), xytext=(4, 3), textcoords="offset points",
                    fontsize=8, color=INK2)
    m = res[ratio]
    ax.set_title(f"ln(SDD) = {m['a']:.2f} + {m['b']:.2f}·ln({ratio})\n"
                 f"LOO: R² {m['R2_LOO']:.2f}, RMSE {m['RMSE_m_LOO']:.2f} m, MAE {m['MAE_m_LOO']:.2f} m "
                 f"(boş model RMSE {res['bos_model']['RMSE_m_LOO']:.2f} m)", fontsize=10, color=INK, loc="left")
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
    ax.set_xlabel("Bülten SDD, yaz 2025 (m)", color=INK2); ax.set_ylabel("Tahmin, bir SYB dışarıda (m)", color=INK2)
    ax.grid(color=GRID, lw=0.6); ax.tick_params(colors=INK2)
    for sp in ax.spines.values():
        sp.set_color(GRID)
    ax.legend(loc="upper left", fontsize=8, frameon=False)
fig.suptitle(f"Marmara SYB, Temmuz 2025 Sen2Cor kompoziti (B11 çıkarılmış), n = {len(use)} SYB. "
             "Etiketler MRM numarası. Sığ su maskesi yok.", fontsize=10, color=INK)
fig.savefig(OUT / "sdd_ratio_loo_jul2025.png", dpi=110, facecolor=SURF)
print(f"\nPNG: {OUT / 'sdd_ratio_loo_jul2025.png'}")
