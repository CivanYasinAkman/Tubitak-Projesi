"""ACOLITE (DSF, fixed / tiled) ile Sen2Cor L2A karsilastirmasi, Bandirma kutusu, 22.07.2025, 35TNE.

Nicelikler:
  ACOLITE  rhow_<dalga> = pi * Rrs  (su cikisli yansima, yuzey/parlama cikarilmis)
  Sen2Cor  BOA yansimasi (yuzey yansimasi + parlama dahil) ve
           BOA - smooth(B11) (glint_test_bandirma.py ile ayni SWIR cikarma) -> rhow'a en yakin karsilik
Ayni 20 m UTM 35N izgarasinda, ayni su maskesiyle (Sen2Cor SCL==6, 3 px asindirma, kucuk parcalar atilir,
ACOLITE iki ciktida da sonlu) piksel piksel karsilastirilir.
Sen2Cor verisi Planetary Computer'dan (hesapsiz) kucuk kutu olarak okunur, glint_test_bandirma.py ile ayni.

Kullanim: python scripts/compare_acolite_sen2cor_bandirma.py
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import planetary_computer
import pystac_client
import rioxarray  # noqa: F401
import xarray as xr
from odc.stac import load
from rasterio.enums import Resampling
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
ACO = ROOT / "outputs" / "acolite"
RUNS = ["fixed", "tiled"]
BBOX = [27.85, 40.33, 28.21, 40.60]
SCENE = "S2A_MSIL2A_20250722T090411_R007_T35TNE_20250722T112614"
# S2A MSI merkez dalga boylari (ACOLITE dosya adlarindaki sayilar)
S2C_BANDS = {"B02": 492, "B03": 560, "B04": 665, "B05": 704, "B8A": 865}
OUT_CSV = ROOT / "outputs" / "acolite_vs_sen2cor_bandirma_20250722.csv"
OUT_PNG = ROOT / "outputs" / "acolite_vs_sen2cor_bandirma_20250722.png"


def find_l2w(run):
    d = ACO / f"20250722_T35TNE_{run}"
    tifs = sorted(d.glob("*L2W*rhow_*.tif"))
    if not tifs:
        return None
    out = {}
    for t in tifs:
        m = re.search(r"rhow_(\d+)\.tif$", t.name)
        if m:
            out[int(m.group(1))] = t
    return out


def nearest(wls, target):
    w = min(wls, key=lambda x: abs(x - target))
    return w if abs(w - target) <= 15 else None


# --- Sen2Cor
cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1",
                                modifier=planetary_computer.sign_inplace)
item = next(cat.search(collections=["sentinel-2-l2a"], ids=[SCENE]).items(), None)
if item is None:
    sys.exit(f"Sahne bulunamadi: {SCENE}")
offset = 1000 if float(item.properties["s2:processing_baseline"]) >= 4.0 else 0
ds = load([item], bands=list(S2C_BANDS) + ["B11", "SCL"], bbox=BBOX, crs="EPSG:32635", resolution=20,
          resampling={"*": "average", "SCL": "nearest"}).isel(time=0).compute()
R = {}
for b in list(S2C_BANDS) + ["B11"]:
    dn = ds[b].astype("float32")
    R[b] = xr.where(dn == 0, np.nan, (dn - offset) / 10000.0).rio.write_crs("EPSG:32635")
scl = ds["SCL"].values


def water_mask(scl):
    w = ndimage.binary_erosion(scl == 6, iterations=3)
    lab, n = ndimage.label(w)
    sizes = ndimage.sum(w, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.flatnonzero(sizes >= 5000))


def nan_smooth(a, mask, size=5):
    v = np.where(mask & np.isfinite(a), a, 0.0)
    wt = (mask & np.isfinite(a)).astype("float32")
    num, den = ndimage.uniform_filter(v, size), ndimage.uniform_filter(wt, size)
    return np.where(mask & (den > 0.2), num / np.maximum(den, 1e-6), np.nan)


wmask = water_mask(scl)
G11 = nan_smooth(R["B11"].values, wmask)

# --- ACOLITE, Sen2Cor izgarasina eslenir
aco = {}
for run in RUNS:
    files = find_l2w(run)
    if not files:
        print(f"UYARI: {run} icin L2W rhow GeoTIFF yok, atlaniyor")
        continue
    aco[run] = {}
    for b, wl0 in S2C_BANDS.items():
        wl = nearest(list(files), wl0)
        if wl is None:
            continue
        da = rioxarray.open_rasterio(files[wl], masked=True).squeeze(drop=True)
        # ACOLITE maskelenen pikselleri nodata=nan yerine 9.96921e36 (netCDF fill) ile yaziyor
        da = da.where(np.abs(da) < 1e30)
        da = da.rio.reproject_match(R[b], resampling=Resampling.nearest)
        aco[run][b] = (wl, da.values.astype("float32"))
if not aco:
    sys.exit("Hic ACOLITE ciktisi yok")

common = wmask & np.isfinite(G11)
for run in aco:
    for b in aco[run]:
        common &= np.isfinite(aco[run][b][1])
n = int(common.sum())
print(f"Ortak su pikseli: {n:,} (Sen2Cor su maskesi: {int(wmask.sum()):,})")

rows = []
for b in S2C_BANDS:
    boa = R[b].values
    corr = boa - G11
    row = {"bant": b, "n_px": n,
           "S2C_BOA_medyan": np.nanmedian(boa[common]),
           "S2C_BOA-B11_medyan": np.nanmedian(corr[common]),
           "S2C_BOA-B11_negatif_%": 100 * float((corr[common] < 0).mean())}
    for run in aco:
        if b not in aco[run]:
            continue
        wl, a = aco[run][b]
        d = a[common] - corr[common]
        row[f"{run}_dalga_nm"] = wl
        row[f"{run}_rhow_medyan"] = np.nanmedian(a[common])
        row[f"{run}_rhow_p05"] = np.nanpercentile(a[common], 5)
        row[f"{run}_rhow_p95"] = np.nanpercentile(a[common], 95)
        row[f"{run}_negatif_%"] = 100 * float((a[common] < 0).mean())
        row[f"{run}-S2Cduz_fark_medyan"] = np.nanmedian(d)
        row[f"{run}-S2Cduz_r"] = float(np.corrcoef(a[common], corr[common])[0, 1])
    if "fixed" in aco and "tiled" in aco and b in aco["fixed"] and b in aco["tiled"]:
        row["tiled-fixed_fark_medyan"] = np.nanmedian(aco["tiled"][b][1][common] - aco["fixed"][b][1][common])
    rows.append(row)

df = pd.DataFrame(rows)
df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250, "display.max_columns", 50)
print(df.round(4).T.to_string())

# Bant orani (ln(SDD) modelinde kullanilacak tur): B02/B03 ve B03/B04
print("\n=== Bant orani medyanlari (ortak su pikseli) ===")
corr = {b: R[b].values - G11 for b in S2C_BANDS}
srcs = {"S2C BOA": {b: R[b].values for b in S2C_BANDS}, "S2C BOA-B11": corr}
for run in aco:
    srcs[f"ACOLITE {run}"] = {b: aco[run][b][1] for b in aco[run]}
for name, s in srcs.items():
    with np.errstate(divide="ignore", invalid="ignore"):
        r23 = np.nanmedian((s["B02"] / s["B03"])[common])
        r34 = np.nanmedian((s["B03"] / s["B04"])[common])
    print(f"{name:16s} B02/B03={r23:.3f}  B03/B04={r34:.3f}")

# --- PNG: her calistirma icin B03 ve B04 haritasi + Sen2Cor duzeltilmis, ayni renk araligi
cols = ["S2C BOA-B11"] + [f"ACOLITE {r}" for r in aco]
fig, ax = plt.subplots(2, len(cols), figsize=(5 * len(cols), 9), constrained_layout=True)
ax = np.atleast_2d(ax)
for i, b in enumerate(["B03", "B04"]):
    vmax = np.nanpercentile(corr[b][common], 98)
    vmin = min(0, np.nanpercentile(corr[b][common], 2))
    for j, name in enumerate(cols):
        arr = srcs[name][b]
        im = ax[i, j].imshow(np.where(common, arr, np.nan), cmap="viridis", vmin=vmin, vmax=vmax)
        ax[i, j].set_title(f"{name} {b}")
        ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
    fig.colorbar(im, ax=ax[i, :], shrink=0.8)
fig.suptitle("Bandirma 22.07.2025: Sen2Cor (B11 cikarilmis) ve ACOLITE rhow, ayni renk araligi")
fig.savefig(OUT_PNG, dpi=80)
print(f"\nCSV: {OUT_CSV}\nPNG: {OUT_PNG}")
