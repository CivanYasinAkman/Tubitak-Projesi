"""Cok mevsimli SDD testi (on kayit: docs/durum_ozeti.md, 'Cok mevsimli test').

Kullanim:  python scripts/multiseason_sdd_model.py <iterasyon_no>
Girdi: outputs/multiseason/composite_{kis,ilkbahar,yaz}_100m.tif, SYB poligonlari, bulten CSV.
Cikti (outputs/multiseason/):
  iterasyon_N.csv                 ozellik x CV sonuclari + bos model + olcut
  syb_mevsim_gecerli_piksel.csv    SYB-mevsim cifti: piksel sayilari, oran, ortalamalar, dahil/haric nedeni
  oof_tahminler_iterasyon_N.csv    disarida tahminler
  sacilim_iterasyon_N.png          tahmin vs bulten, mevsime gore renkli, SYB etiketli
"""
import sys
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
OUT = ROOT / "outputs" / "multiseason"
IT = int(sys.argv[1]) if len(sys.argv) > 1 else 1
SEASONS = ["kis", "ilkbahar", "yaz"]
COL = {"kis": "ocak_2025_kare", "ilkbahar": "nisan_2025_baklava", "yaz": "temmuz_agustos_2025_arti"}
EXCL_POLY = {"MRM01", "MRM11", "MRM12", "MRM13", "MRM15"}
EXCL_OPEN = {"ACIK", "MRM22", "MRMDG", "MRMDK"}
EXCL_HIDDEN = {("kis", "MRM10"), ("kis", "MRM11"), ("kis", "MRM13"), ("kis", "MRM20"),
               ("ilkbahar", "MRM03"), ("ilkbahar", "MRM17"), ("yaz", "MRM16")}
MIN_FRAC = 0.30
FEATS = ["ln(B02/B03)", "ln(B04)", "ln(B05)", "ln(B05/B04)"]

# --- rasterlar
comp = {}
for sn in SEASONS:
    with rasterio.open(OUT / f"composite_{sn}_100m.tif") as s:
        a = s.read().astype("float64")
        desc, crs, aff, shape = s.descriptions, s.crs, s.transform, (s.height, s.width)
    comp[sn] = {d.split(" ")[0]: a[i] for i, d in enumerate(desc)}
ever_any = np.zeros(shape, bool)
for sn in SEASONS:
    ever_any |= comp[sn]["su_goruldu"] > 0

syb = gpd.read_file(ROOT / "data/syb_polygons/marmara_syb_4326.geojson").to_crs(crs)
bul = pd.read_csv(ROOT / "data/bulten_sdd/marmara_sdd_syb_sekil4_6.csv", encoding="utf-8-sig").set_index("SYB")

rows = []
for _, r in syb.iterrows():
    m = rasterize([(r.geometry, 1)], out_shape=shape, transform=aff, fill=0, dtype="uint8").astype(bool)
    ref = m & ever_any
    for sn in SEASONS:
        C = comp[sn]
        v = ref & np.isfinite(C["B02"]) & np.isfinite(C["B11"])
        v5 = v & np.isfinite(C["B05"])   # yazda B05 yalniz 20/22 Temmuz pikselleri; diger mevsimlerde v5 == v
        row = {"SYB": r.SYB, "mevsim": sn, "poligon_px": int(m.sum()), "referans_su_px": int(ref.sum()),
               "gecerli_px": int(v.sum()),
               "gecerli_oran": float(v.sum() / ref.sum()) if ref.sum() else np.nan,
               "gecerli_px_B05": int(v5.sum()),
               "gecerli_oran_B05": float(v5.sum() / ref.sum()) if ref.sum() else np.nan,
               "SDD_bulten": float(bul.loc[r.SYB, COL[sn]]) if r.SYB in bul.index else np.nan}
        if v.any():
            for b in ("B02", "B03", "B04", "B8A"):
                row[f"{b}'_ort"] = float((C[b][v] - C["B11"][v]).mean())
            row["B05'_ort"] = float((C["B05"][v5] - C["B11"][v5]).mean()) if v5.any() else np.nan
            row["B04'_ort_B05alt"] = float((C["B04"][v5] - C["B11"][v5]).mean()) if v5.any() else np.nan
            row["B11_ort"] = float(C["B11"][v].mean())
            row["B04'_negatif_px_%"] = 100 * float(((C["B04"][v] - C["B11"][v]) <= 0).mean())
            row["gun_medyan"] = float(np.median(C["gun_indeksi"][v]))
        if r.SYB in EXCL_POLY:
            why = "guvenilmeyen poligon"
        elif r.SYB in EXCL_OPEN:
            why = "acik deniz / bultende karsiligi yok"
        elif (sn, r.SYB) in EXCL_HIDDEN:
            why = "bulten degeri gizli/tahmini/eksik (not)"
        elif not np.isfinite(row["SDD_bulten"]):
            why = "bulten degeri yok"
        elif not (row["gecerli_oran"] >= MIN_FRAC):
            why = f"gecerli piksel orani < %{int(MIN_FRAC * 100)}"
        elif not (row["gecerli_oran_B05"] >= MIN_FRAC):
            why = f"B05'li gecerli piksel orani < %{int(MIN_FRAC * 100)} (yaz: 20/22 Temmuz disi gunler)"
        elif min(row[k] for k in ("B02'_ort", "B03'_ort", "B04'_ort", "B05'_ort", "B04'_ort_B05alt")) <= 0:
            why = "B11 cikarinca ortalama <= 0"
        else:
            why = ""
        row["haric_neden"] = why
        rows.append(row)
for s_ in bul.index:
    if s_ not in set(syb.SYB):
        for sn in SEASONS:
            rows.append({"SYB": s_, "mevsim": sn, "SDD_bulten": bul.loc[s_, COL[sn]],
                         "haric_neden": "poligon yok (acik deniz)"})
tab = pd.DataFrame(rows).sort_values(["SYB", "mevsim"]).reset_index(drop=True)
tab.to_csv(OUT / "syb_mevsim_gecerli_piksel.csv", index=False, encoding="utf-8-sig")

d = tab[tab.haric_neden == ""].reset_index(drop=True)
d["ln(B02/B03)"] = np.log(d["B02'_ort"] / d["B03'_ort"])
d["ln(B04)"] = np.log(d["B04'_ort"])
d["ln(B05)"] = np.log(d["B05'_ort"])
d["ln(B05/B04)"] = np.log(d["B05'_ort"] / d["B04'_ort_B05alt"])  # ayni piksel kumesi
y = d["SDD_bulten"].to_numpy(float)
ly = np.log(y)
print(f"Dahil cift: {len(d)}  SYB: {d.SYB.nunique()}  mevsime gore: {d.mevsim.value_counts().to_dict()}")
print(tab[tab.haric_neden != ""].groupby("haric_neden").size().to_string())


def metrics(obs, pred):
    e = pred - obs
    return {"R2": 1 - np.sum(e ** 2) / np.sum((obs - obs.mean()) ** 2),
            "RMSE_m": float(np.sqrt(np.mean(e ** 2))), "MAE_m": float(np.mean(np.abs(e))),
            "r": float(np.corrcoef(obs, pred)[0, 1]) if np.std(pred) > 0 else np.nan,
            "bias_m": float(np.mean(e))}


folds = {"CV1_SYB_disarida": d.SYB.to_numpy(), "CV2_mevsim_disarida": d.mevsim.to_numpy()}
res, oof = [], {"SYB": d.SYB, "mevsim": d.mevsim, "SDD_bulten": y}
for cv, g in folds.items():
    null = np.empty_like(y)
    preds = {f: np.empty_like(y) for f in FEATS}
    for k in np.unique(g):
        te, tr = g == k, g != k
        null[te] = y[tr].mean()
        for f in FEATS:
            x = d[f].to_numpy(float)
            b, a = np.polyfit(x[tr], ly[tr], 1)
            preds[f][te] = np.exp(a + b * x[te])
    mn = metrics(y, null)
    res.append({"cv": cv, "ozellik": "bos model (egitim ort.)", "n": len(y), "kat": len(np.unique(g)), **mn})
    oof[f"{cv}|bos"] = null
    for f in FEATS:
        mf = metrics(y, preds[f])
        res.append({"cv": cv, "ozellik": f, "n": len(y), "kat": len(np.unique(g)), **mf,
                    "RMSE_bos_orani": mf["RMSE_m"] / mn["RMSE_m"]})
        oof[f"{cv}|{f}"] = preds[f]
rt = pd.DataFrame(res)
# tum veriyle katsayilar ve r(ln)
for f in FEATS:
    x = d[f].to_numpy(float)
    b, a = np.polyfit(x, ly, 1)
    rt.loc[rt.ozellik == f, "a_tum"] = a
    rt.loc[rt.ozellik == f, "b_tum"] = b
    rt.loc[rt.ozellik == f, "r_ln_tum"] = np.corrcoef(x, ly)[0, 1]
# olcut
ok = {}
for f in FEATS:
    s_ = rt[rt.ozellik == f]
    basari = bool(((s_.R2 > 0) & (s_.RMSE_bos_orani <= 0.85)).all())
    guclu = basari and bool((s_.R2 >= 0.4).all())
    rt.loc[rt.ozellik == f, "olcut_saglandi"] = basari
    rt.loc[rt.ozellik == f, "guclu_basari"] = guclu
    ok[f] = (basari, guclu)
rt.insert(0, "iterasyon", IT)
rt.to_csv(OUT / f"iterasyon_{IT}.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(oof).to_csv(OUT / f"oof_tahminler_iterasyon_{IT}.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 200)
print(rt.round(3).to_string(index=False))
print("OLCUT:", {f: v for f, v in ok.items()}, "-> herhangi biri:", any(v[0] for v in ok.values()))

# --- grafik: her ozellik icin CV1 ve CV2 (2 satir x 4 sutun)
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SC = {"kis": "#2a78d6", "ilkbahar": "#1f9e6e", "yaz": "#d9622b"}
SN_TR = {"kis": "kış (Ocak)", "ilkbahar": "ilkbahar (Mayıs)", "yaz": "yaz (Temmuz)"}
lim = (0, max(16, np.nanmax(y) + 1))
fig, axs = plt.subplots(2, 4, figsize=(19, 10), constrained_layout=True, facecolor=SURF)
for i, cv in enumerate(folds):
    for j, f in enumerate(FEATS):
        ax = axs[i, j]; ax.set_facecolor(SURF)
        p = oof[f"{cv}|{f}"]
        ax.fill_between(lim, [lim[0] - 2, lim[1] - 2], [lim[0] + 2, lim[1] + 2], color=GRID, alpha=0.6, lw=0)
        ax.plot(lim, lim, color=INK2, lw=1, ls="--")
        for sn in SEASONS:
            k = (d.mevsim == sn).to_numpy()
            ax.scatter(y[k], p[k], s=40, color=SC[sn], edgecolor=SURF, linewidth=1.2, zorder=3,
                       label=f"{SN_TR[sn]} (n={k.sum()})")
        for xo, yp, lab in zip(y, p, d.SYB):
            ax.annotate(lab.replace("MRM", ""), (xo, yp), xytext=(3, 2), textcoords="offset points",
                        fontsize=7, color=INK2)
        s_ = rt[(rt.cv == cv) & (rt.ozellik == f)].iloc[0]
        nb = rt[(rt.cv == cv) & (rt.ozellik.str.startswith("bos"))].iloc[0]
        ax.set_title(f"{f} | {'SYB dışarıda' if i == 0 else 'mevsim dışarıda'}\n"
                     f"R² {s_.R2:.2f}, RMSE {s_.RMSE_m:.2f} m (boş {nb.RMSE_m:.2f}), r {s_.r:.2f}",
                     fontsize=9.5, color=INK, loc="left")
        ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
        ax.set_xlabel("Bülten SDD 2025 (m)", color=INK2, fontsize=9)
        ax.set_ylabel("Dışarıda tahmin (m)", color=INK2, fontsize=9)
        ax.grid(color=GRID, lw=0.6); ax.tick_params(colors=INK2, labelsize=8)
        for sp in ax.spines.values():
            sp.set_color(GRID)
        if i == 0 and j == 0:
            ax.legend(loc="upper left", fontsize=8, frameon=False)
fig.suptitle(f"Marmara SYB SDD, 2025 üç mevsim, Sen2Cor L2A 100 m (Bx−B11), kıyı tamponu 500 m, "
             f"n = {len(d)} SYB-mevsim çifti ({d.SYB.nunique()} SYB). Gri bant ±2 m. İterasyon {IT}.",
             fontsize=11, color=INK)
fig.savefig(OUT / f"sacilim_iterasyon_{IT}.png", dpi=100, facecolor=SURF)
print("PNG yazildi")
