"""Parlama kalite bayragi + en az parlamali gun kompoziti (TEST, 100 m, SDD YOK).

Pencere: 16-27 Temmuz 2025, +-5 gun  ->  11 Temmuz - 1 Agustos 2025.
Alan: Marmara kutusu, deniz referansi = SYB poligonlarinin birlesimi (data/syb_polygons).
Izgara: EPSG:32635, 100 m (hizli test; 100 m ortalama B11, 20 m'deki 5x5 yumusatmaya denk).

Her sahne (tarih x kare x yorunge) icin:
  su = SCL==6 (mod ile 100 m'ye), 1 piksel (100 m) kiyidan asindirilir, SYB alaniyla kesisir
  G  = B11 reflektansi (parlama + atmosfer artigi tahmini, DUZELTME DEGIL, bayrak)
Kompozit: her pikselde G <= 0.02 olan sahneler arasindan G'si en kucuk olan secilir.
Ciktilar (outputs/):
  glint_scene_table_jul2025.csv   sahne basina G medyani vb.
  glint_syb_coverage_jul2025.csv  SYB basina kapsama
  glint_composite_jul2025_100m.tif  B02 B03 B04 B8A B11(=G) gun_indeksi gecerli_sahne_sayisi
  glint_composite_jul2025.png
"""
from datetime import date, timedelta
from pathlib import Path
import time

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import planetary_computer
import pystac_client
import rasterio
from odc.stac import load
from rasterio.features import rasterize
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
BBOX = [26.6, 40.2, 30.0, 41.3]
CORE = (date(2025, 7, 16), date(2025, 7, 27))
PAD = timedelta(days=5)
RES = 100
CRS = "EPSG:32635"
G_MAX = 0.02
BANDS = ["B02", "B03", "B04", "B8A", "B11"]
OUT = ROOT / "outputs"

catalog = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
s, e = CORE[0] - PAD, CORE[1] + PAD
items = list(catalog.search(collections=["sentinel-2-l2a"], bbox=BBOX,
                            datetime=f"{s}/{e}T23:59:59Z").items())
items.sort(key=lambda it: (it.datetime, it.properties["s2:mgrs_tile"]))
print(f"{len(items)} sahne, {s}..{e}")


def load_item(it, tries=3):
    for k in range(tries):
        try:
            return load([planetary_computer.sign(it)], bands=BANDS + ["SCL"], bbox=BBOX, crs=CRS,
                        resolution=RES, resampling={"*": "average", "SCL": "mode"},
                        chunks={"x": 2048, "y": 2048}).isel(time=0).compute()
        except Exception as ex:  # ag hatasi vb.
            print(f"   tekrar {k + 1}: {ex}")
            time.sleep(5)
    return None


# --- Referans izgara ve SYB rasterlari (ilk sahneden izgarayi al)
first = load_item(items[0])
gbox = first.odc.geobox
shape_, aff = (gbox.shape.y, gbox.shape.x), gbox.affine
syb = gpd.read_file(ROOT / "data/syb_polygons/marmara_syb_4326.geojson").to_crs(CRS)
syb["rid"] = np.arange(1, len(syb) + 1)
syb_id = rasterize(zip(syb.geometry, syb.rid), out_shape=shape_, transform=aff, fill=0, dtype="int16")
sea = syb_id > 0
print(f"Izgara {shape_[1]} x {shape_[0]} @ {RES} m, SYB alani {sea.sum():,} piksel")

ny, nx = shape_
best_g = np.full(shape_, np.inf, "float32")         # G<=G_MAX kosuluyla secilen
best_g_all = np.full(shape_, np.inf, "float32")     # esiksiz en dusuk G (+-5 gun)
best_g_core = np.full(shape_, np.inf, "float32")    # esiksiz en dusuk G (yalniz 16-27)
best_val = {b: np.full(shape_, np.nan, "float32") for b in BANDS}
best_day = np.full(shape_, -1, "int16")
n_valid = np.zeros(shape_, "int16")
ever_water = np.zeros(shape_, bool)
days = [s + timedelta(days=i) for i in range((e - s).days + 1)]

rows = []
for i, it in enumerate(items):
    p = it.properties
    ds = first if i == 0 else load_item(it)
    if ds is None:
        print(f"[{i + 1}/{len(items)}] {it.id} OKUNAMADI")
        continue
    off = 1000 if float(p["s2:processing_baseline"]) >= 4.0 else 0
    R = {}
    for b in BANDS:
        dn = ds[b].values.astype("float32")
        R[b] = np.where(dn == 0, np.nan, (dn - off) / 10000.0)
    scl = ds["SCL"].values
    w = ndimage.binary_erosion(scl == 6, iterations=1) & sea
    ever_water |= w
    G = R["B11"]
    ok = w & np.isfinite(G)
    seen = sea & (scl != 0)                         # sahnenin gordugu deniz alani
    cloud = sea & np.isin(scl, [3, 8, 9, 10])
    d = it.datetime.date()
    di = (d - s).days

    if ok.any():
        gv = G[ok]
        rows.append({
            "tarih": d.isoformat(), "cekirdek_pencere": CORE[0] <= d <= CORE[1],
            "tile": p["s2:mgrs_tile"], "orbit": p["sat:relative_orbit"], "uydu": p["platform"],
            "bulut_tile_%": round(p["eo:cloud_cover"], 1),
            "deniz_gorulen_px": int(seen.sum()), "su_px": int(ok.sum()),
            "bulut_golge_deniz_%": round(100 * cloud.sum() / max(seen.sum(), 1), 1),
            "G_medyan": float(np.median(gv)), "G_p10": float(np.percentile(gv, 10)),
            "G_p90": float(np.percentile(gv, 90)),
            "G_gt_0.02_%": round(100 * float((gv > G_MAX).mean()), 1),
            "id": it.id,
        })
    else:
        rows.append({"tarih": d.isoformat(), "cekirdek_pencere": CORE[0] <= d <= CORE[1],
                     "tile": p["s2:mgrs_tile"], "orbit": p["sat:relative_orbit"],
                     "uydu": p["platform"], "bulut_tile_%": round(p["eo:cloud_cover"], 1),
                     "deniz_gorulen_px": int(seen.sum()), "su_px": 0, "id": it.id})

    Gm = np.where(ok, G, np.inf)
    best_g_all = np.minimum(best_g_all, Gm)
    if CORE[0] <= d <= CORE[1]:
        best_g_core = np.minimum(best_g_core, Gm)
    good = ok & (G <= G_MAX)
    n_valid += good
    upd = good & (G < best_g)
    best_g[upd] = G[upd]
    best_day[upd] = di
    for b in BANDS:
        best_val[b][upd] = R[b][upd]
    print(f"[{i + 1}/{len(items)}] {d} {p['s2:mgrs_tile']} o{p['sat:relative_orbit']} "
          f"su={ok.sum():,} G_med={np.median(G[ok]) if ok.any() else float('nan'):.4f}")

# --- Sahne tablosu
st = pd.DataFrame(rows)
st.to_csv(OUT / "glint_scene_table_jul2025.csv", index=False, encoding="utf-8-sig")

# --- Kapsama. Payda: SYB alani icinde en az bir sahnede su gorulen pikseller (kara tasmasi duser)
ref = sea & ever_water
cov = lambda m: 100 * (m & ref).sum() / ref.sum()
print(f"\nReferans deniz pikseli (SYB ∩ en az bir kez su): {ref.sum():,}  (~{ref.sum() * RES**2 / 1e6:,.0f} km2)")
print("Kapsama (en az bir gecerli sahne olan deniz %):")
for t in (0.01, 0.015, 0.02, 0.03):
    print(f"  G <= {t:<5}: +-5 gun %{cov(best_g_all <= t):5.1f}   yalniz 16-27 Tem %{cov(best_g_core <= t):5.1f}")
print(f"  esiksiz (herhangi bir su pikseli): %{cov(np.isfinite(best_g_all)):.1f}")

sy = []
for _, r in syb.iterrows():
    m = ref & (syb_id == r.rid)
    if m.sum() == 0:
        continue
    sy.append({"SYB": r.SYB, "deniz_px": int(m.sum()),
               "kapsama_G<=0.02_%": round(100 * (m & (best_g <= G_MAX)).sum() / m.sum(), 1),
               "kapsama_cekirdek_G<=0.02_%": round(100 * (m & (best_g_core <= G_MAX)).sum() / m.sum(), 1),
               "secilen_G_medyan": float(np.nanmedian(np.where(m & np.isfinite(best_g), best_g, np.nan)))
               if (m & np.isfinite(best_g)).any() else np.nan,
               "gecerli_sahne_medyan": float(np.median(n_valid[m]))})
sy = pd.DataFrame(sy).sort_values("SYB")
sy.to_csv(OUT / "glint_syb_coverage_jul2025.csv", index=False, encoding="utf-8-sig")
print("\nSYB kapsamasi:\n" + sy.round(4).to_string(index=False))

# --- Secilen gunlerin dagilimi
sel = best_day[ref & (best_day >= 0)]
vc = pd.Series(sel).value_counts().sort_index()
print("\nKompozitte secilen gun payi (deniz %):")
for k, v in vc.items():
    print(f"  {days[k]}  %{100 * v / ref.sum():.1f}")

# --- GeoTIFF
prof = dict(driver="GTiff", height=ny, width=nx, count=7, dtype="float32", crs=CRS,
            transform=aff, nodata=np.nan, compress="deflate")
with rasterio.open(OUT / "glint_composite_jul2025_100m.tif", "w", **prof) as dst:
    for k, b in enumerate(BANDS, 1):
        dst.write(np.where(ref, best_val[b], np.nan), k); dst.set_band_description(k, b)
    dst.write(np.where(ref & (best_day >= 0), best_day, np.nan).astype("float32"), 6)
    dst.set_band_description(6, f"gun_indeksi (0={s})")
    dst.write(np.where(ref, n_valid, np.nan).astype("float32"), 7)
    dst.set_band_description(7, "gecerli_sahne_sayisi")

# --- PNG
rgb = np.dstack([best_val["B04"], best_val["B03"], best_val["B02"]])
lo, hi = np.nanpercentile(rgb[ref], [2, 98])
img = np.clip((rgb - lo) / (hi - lo), 0, 1)
img[~np.isfinite(img).all(-1)] = 0.85
img[~ref] = 0.85
ext = [aff.c, aff.c + aff.a * nx, aff.f + aff.e * ny, aff.f]
fig, ax = plt.subplots(3, 1, figsize=(14, 15), constrained_layout=True)
ax[0].imshow(img, extent=ext)
ax[0].set_title(f"En az parlamali gun kompoziti (G <= {G_MAX}), RGB [{lo:.3f}-{hi:.3f}], gri = veri yok/kara")
dd = np.where(ref & (best_day >= 0), best_day, np.nan)
im1 = ax[1].imshow(dd, extent=ext, cmap="turbo", vmin=0, vmax=len(days) - 1, interpolation="nearest")
cb = fig.colorbar(im1, ax=ax[1], shrink=0.8)
tk = list(range(0, len(days), 3)); cb.set_ticks(tk); cb.set_ticklabels([days[k].strftime("%d.%m") for k in tk])
ax[1].set_title("Secilen gun")
im2 = ax[2].imshow(np.where(ref, np.where(np.isfinite(best_g_all), best_g_all, np.nan), np.nan),
                   extent=ext, cmap="magma", vmin=0, vmax=0.04)
fig.colorbar(im2, ax=ax[2], shrink=0.8)
ax[2].set_title("Esiksiz en dusuk G (+-5 gun); 0.02 ustu = hicbir gunde temiz degil")
syb.boundary.plot(ax=ax[1], color="k", lw=0.4); syb.boundary.plot(ax=ax[2], color="w", lw=0.4)
for a in ax:
    a.set_xlim(ext[0], ext[1]); a.set_ylim(ext[2], ext[3]); a.set_xticks([]); a.set_yticks([])
fig.savefig(OUT / "glint_composite_jul2025.png", dpi=75)
print("\nBitti. Ciktilar outputs/ altinda.")
