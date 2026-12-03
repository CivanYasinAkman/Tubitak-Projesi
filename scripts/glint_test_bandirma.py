"""Parlama (sun glint) duzeltme testi, Bandirma kutusu, 20/22/25 Temmuz 2025 (SDD YOK).

Okuma: B02 B03 B04 B05 B8A B11 B12 + SCL, 20 m, UTM 35N, kutuyu tam kapsayan tek sahne.
Reflektans = (DN - offset)/10000, offset = 1000 (baseline >= 04.00).

Su maskesi:
  SCL == 6, kiyidan 3 piksel (60 m) asindirma, 5000 pikselden (2 km2) kucuk
  kopuk su parcalari atilir (kara ici gol/gölet). Ileride SYB poligonu bunu yapacak.

Parlama duzeltmesi (SWIR cikarma):
  Suyun SWIR'deki gercek yansimasi ~0 kabul edilir, B11'de kalan sinyal parlama (+ atmosfer artigi).
  B11 gurultulu oldugu icin 5x5 (100 m) su-pikseli ortalamasiyla yumusatilir:  G = smooth(B11)
  R_corr(b) = R(b) - G   (parlamanin spektral olarak ~duz oldugu varsayimi)
  Kontrol: B12 ile ayni sey yapilip B8A_corr karsilastirilir (iki SWIR bandi tutarli mi?).
  Asiri parlama bayragi: G > 0.02.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import planetary_computer
import pystac_client
from odc.stac import load
from scipy import ndimage
from shapely.geometry import box, shape

DATES = ["2025-07-20", "2025-07-22", "2025-07-25"]
BBOX = [27.85, 40.33, 28.21, 40.60]
TILE = "35TNE"
BANDS = ["B02", "B03", "B04", "B05", "B8A", "B11", "B12"]
VIS = ["B02", "B03", "B04", "B05", "B8A"]
ERODE_PX = 3
MIN_COMPONENT_PX = 5000
SMOOTH_PX = 5
GLINT_FLAG = 0.02
ROOT = Path(__file__).resolve().parents[1]
OUT_PNG = ROOT / "outputs" / "glint_test_bandirma_202507.png"
OUT_CSV = ROOT / "outputs" / "glint_test_bandirma_202507.csv"

catalog = pystac_client.Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1",
    modifier=planetary_computer.sign_inplace,
)
aoi = box(*BBOX)


def pick_item(date):
    items = catalog.search(collections=["sentinel-2-l2a"], bbox=BBOX, datetime=date).items()
    full = [it for it in items
            if it.properties["s2:mgrs_tile"] == TILE and shape(it.geometry).contains(aoi)]
    if not full:
        raise SystemExit(f"{date}: {TILE} kutuyu tam kapsamiyor")
    return min(full, key=lambda it: it.properties["eo:cloud_cover"])


def nan_smooth(a, mask, size):
    """Yalnizca maske icindeki piksellerle hareketli ortalama (kara/kiyi karismaz)."""
    v = np.where(mask & np.isfinite(a), a, 0.0)
    w = (mask & np.isfinite(a)).astype("float32")
    num = ndimage.uniform_filter(v, size)
    den = ndimage.uniform_filter(w, size)
    out = np.where(den > 0.2, num / np.maximum(den, 1e-6), np.nan)
    return np.where(mask, out, np.nan)


def water_mask(scl):
    w = scl == 6
    w = ndimage.binary_erosion(w, iterations=ERODE_PX)
    lab, n = ndimage.label(w)
    sizes = ndimage.sum(w, lab, range(1, n + 1))
    keep = np.isin(lab, 1 + np.flatnonzero(sizes >= MIN_COMPONENT_PX))
    return keep


rows, panels = [], []
for date in DATES:
    item = pick_item(date)
    p = item.properties
    offset = 1000 if float(p["s2:processing_baseline"]) >= 4.0 else 0
    ds = load([item], bands=BANDS + ["SCL"], bbox=BBOX, crs="EPSG:32635", resolution=20,
              resampling={"*": "average", "SCL": "nearest"},
              chunks={"x": 1024, "y": 1024}).isel(time=0).compute()
    R = {}
    for b in BANDS:
        dn = ds[b].values.astype("float32")
        R[b] = np.where(dn == 0, np.nan, (dn - offset) / 10000.0)
    scl = ds["SCL"].values
    w_raw = scl == 6
    w = water_mask(scl)

    G11 = nan_smooth(R["B11"], w, SMOOTH_PX)
    G12 = nan_smooth(R["B12"], w, SMOOTH_PX)
    C = {b: R[b] - G11 for b in BANDS}          # ana yontem: B11
    C12_b8a = R["B8A"] - G12                     # kontrol: B12
    ok = w & np.isfinite(G11)
    flag = ok & (G11 > GLINT_FLAG)
    med = lambda a, m=ok: float(np.nanmedian(a[m]))

    row = {
        "tarih": date, "sahne": item.id, "orbit": p["sat:relative_orbit"],
        "gunes_zenit": round(90 - p.get("view:sun_elevation", np.nan), 1)
        if p.get("view:sun_elevation") is not None else None,
        "bulut_%": round(p["eo:cloud_cover"], 2),
        "su_px_scl": int(w_raw.sum()), "su_px_temiz": int(ok.sum()),
        "parlama_G11_medyan": med(G11), "parlama_G11_p95": float(np.nanpercentile(G11[ok], 95)),
        "asiri_parlama_%": round(100 * flag.sum() / ok.sum(), 2),
    }
    for b in ["B02", "B03", "B04", "B05", "B8A", "B11", "B12"]:
        row[f"{b}_once"] = med(R[b])
        row[f"{b}_sonra"] = med(C[b])
    row["B8A_sonra_B12ile"] = med(C12_b8a)
    row["B8A_sonra_negatif_%"] = round(100 * float((C["B8A"][ok] < 0).mean()), 1)
    row["B04_sonra_negatif_%"] = round(100 * float((C["B04"][ok] < 0).mean()), 1)
    rows.append(row)
    panels.append((date, item.id, R, C, G11, ok))
    print(f"{date}: {item.id}  su(SCL)={w_raw.sum():,} temiz={ok.sum():,} "
          f"G11 medyan={row['parlama_G11_medyan']:.4f}")

df = pd.DataFrame(rows)
df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

pd.set_option("display.width", 250, "display.max_columns", 50)
print("\n=== Su medyanlari (reflektans) ===")
tbl = df[["tarih", "B04_once", "B04_sonra", "B8A_once", "B8A_sonra", "B11_once", "B11_sonra",
          "B8A_sonra_B12ile", "parlama_G11_medyan", "parlama_G11_p95", "asiri_parlama_%",
          "B04_sonra_negatif_%", "B8A_sonra_negatif_%"]]
print(tbl.round(4).to_string(index=False))
print("\n=== Tum bantlar ===")
print(df[["tarih"] + [c for c in df.columns if c.endswith(("_once", "_sonra"))]].round(4).to_string(index=False))
print("\n=== Meta ===")
print(df[["tarih", "sahne", "orbit", "gunes_zenit", "bulut_%", "su_px_scl", "su_px_temiz"]].to_string(index=False))

# --- PNG: her gun bir satir: RGB once | RGB sonra | parlama G (B11)
allw = np.concatenate([np.dstack([P[2][b] for b in ("B04", "B03", "B02")])[P[5]] for P in panels])
lo, hi = np.nanpercentile(allw, [2, 98])
fig, ax = plt.subplots(len(panels), 3, figsize=(15, 5 * len(panels)), constrained_layout=True)
for i, (date, iid, R, C, G, ok) in enumerate(panels):
    for j, src in enumerate((R, C)):
        rgb = np.dstack([src["B04"], src["B03"], src["B02"]])
        s = np.clip((rgb - lo) / (hi - lo), 0, 1)
        s[~ok] = 0.85  # su disi gri
        s[~np.isfinite(s)] = 0.85
        ax[i, j].imshow(s)
        ax[i, j].set_title(f"{date} RGB {'once' if j == 0 else 'sonra (R - B11)'}  [{lo:.3f}-{hi:.3f}]")
    im = ax[i, 2].imshow(np.where(ok, G, np.nan), cmap="magma", vmin=0, vmax=0.03)
    ax[i, 2].set_title(f"{date} parlama tahmini G = smooth(B11)")
    fig.colorbar(im, ax=ax[i, 2], shrink=0.8)
    for a in ax[i]:
        a.set_xticks([]); a.set_yticks([])
fig.suptitle("Bandirma kutusu, 35TNE, parlama duzeltme testi (ayni renk gerilmesi tum panellerde)")
fig.savefig(OUT_PNG, dpi=80)
print(f"\nPNG: {OUT_PNG}\nCSV: {OUT_CSV}")
