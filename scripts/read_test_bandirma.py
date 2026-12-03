"""Tek tarih / kucuk kutu okuma testi (SDD HESAPLAMA YOK).

22 Temmuz 2025, Bandirma Korfezi + acik Marmara (~30x30 km), 20 m.
Bantlar: B02 B03 B04 B05 B8A + SCL. Reflektans = (DN - offset) / 10000,
offset = 1000 eger processing baseline >= 04.00, aksi halde 0. DN=0 -> nodata.
Su maskesi: SCL == 6.
Ciktilar: outputs/test_bandirma_20250722.png, konsolda su pikseli istatistikleri.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np
import planetary_computer
import pystac_client
from odc.stac import load
from shapely.geometry import box, shape

DATE = "2025-07-22"
BBOX = [27.85, 40.33, 28.21, 40.60]  # lon_min, lat_min, lon_max, lat_max (~30 x 30 km)
BANDS = ["B02", "B03", "B04", "B05", "B8A"]
OUT = Path(__file__).resolve().parents[1] / "outputs" / "test_bandirma_20250722.png"

# --- 1. Sahne sec: kutuyu TAMAMEN kapsayan, en az bulutlu tek sahne (iki gecisi karistirma)
catalog = pystac_client.Client.open(
    "https://planetarycomputer.microsoft.com/api/stac/v1",
    modifier=planetary_computer.sign_inplace,
)
items = list(catalog.search(collections=["sentinel-2-l2a"], bbox=BBOX, datetime=DATE).items())
aoi = box(*BBOX)
full = [it for it in items if shape(it.geometry).contains(aoi)]
print(f"{DATE}: kutuyla kesisen {len(items)} sahne, kutuyu tam kapsayan {len(full)}")
for it in items:
    p = it.properties
    print(f"  {it.id}  tile={p['s2:mgrs_tile']} orbit={p['sat:relative_orbit']} "
          f"bulut={p['eo:cloud_cover']:.2f}% baseline={p['s2:processing_baseline']} "
          f"tam_kapsar={'evet' if it in full else 'hayir'}")
if not full:
    raise SystemExit("Kutuyu tek basina kapsayan sahne yok, kutuyu kaydir.")
item = min(full, key=lambda it: it.properties["eo:cloud_cover"])
baseline = item.properties["s2:processing_baseline"]
offset = 1000 if float(baseline) >= 4.0 else 0
print(f"\nSecilen: {item.id}  baseline={baseline} -> offset={offset}")

# --- 2. Oku: UTM 35N, 20 m. 10 m bantlar ortalama ile, SCL en yakin komsu ile
ds = load(
    [item],
    bands=BANDS + ["SCL"],
    bbox=BBOX,
    crs="EPSG:32635",
    resolution=20,
    resampling={"*": "average", "SCL": "nearest"},
    chunks={"x": 1024, "y": 1024},
).isel(time=0).compute()
print(f"Izgara: {ds.sizes['y']} x {ds.sizes['x']} piksel "
      f"({ds.sizes['x'] * 20 / 1000:.1f} x {ds.sizes['y'] * 20 / 1000:.1f} km)")

# --- 3. Reflektans donusumu
refl = {}
for b in BANDS:
    dn = ds[b].values.astype("float32")
    r = (dn - offset) / 10000.0
    r[dn == 0] = np.nan  # nodata
    refl[b] = r

# --- 4. Su maskesi (SCL 6 = water)
scl = ds["SCL"].values
water = scl == 6
valid = scl != 0
print(f"\nGecerli piksel: {valid.sum():,}  su (SCL=6): {water.sum():,} "
      f"(%{100 * water.sum() / max(valid.sum(), 1):.1f})")
classes, counts = np.unique(scl, return_counts=True)
scl_names = {0: "nodata", 1: "saturated", 2: "dark", 3: "cloud_shadow", 4: "vegetation",
             5: "not_veg", 6: "water", 7: "unclassified", 8: "cloud_med", 9: "cloud_high",
             10: "cirrus", 11: "snow"}
print("SCL sinif dagilimi: " + ", ".join(f"{scl_names.get(c, c)}={n:,}" for c, n in zip(classes, counts)))

# --- 5. Su pikseli istatistikleri
print("\nSu piksellerinde reflektans (birimsiz):")
print(f"{'bant':5} {'min':>9} {'medyan':>9} {'maks':>9} {'negatif_%':>10}")
for b in BANDS:
    v = refl[b][water]
    v = v[np.isfinite(v)]
    print(f"{b:5} {v.min():9.4f} {np.median(v):9.4f} {v.max():9.4f} {100 * (v < 0).mean():10.2f}")

# --- 6. Hizli bakis PNG: RGB ve su maskesi yan yana
rgb = np.dstack([refl["B04"], refl["B03"], refl["B02"]])
lo, hi = np.nanpercentile(rgb[water], [2, 98])  # suya gore gerilmis (kara doygun gorunur)
rgb_s = np.clip((rgb - lo) / (hi - lo), 0, 1)
rgb_s[~np.isfinite(rgb_s)] = 0

extent = [float(ds.x.min()), float(ds.x.max()), float(ds.y.min()), float(ds.y.max())]
fig, ax = plt.subplots(1, 2, figsize=(13, 6.5), constrained_layout=True)
ax[0].imshow(rgb_s, extent=extent)
ax[0].set_title(f"RGB (B04/B03/B02), su icin gerilmis {lo:.3f}-{hi:.3f}")
ax[1].imshow(water, cmap=ListedColormap(["#d9cbb0", "#1f5fa8"]), extent=extent, interpolation="nearest")
ax[1].set_title(f"Su maskesi (SCL=6): {water.sum():,} piksel")
for a in ax:
    a.set_xlabel("UTM 35N x (m)")
    a.set_ylabel("UTM 35N y (m)")
fig.suptitle(f"{item.id}  |  Bandirma Korfezi, {DATE}, 20 m")
OUT.parent.mkdir(exist_ok=True)
fig.savefig(OUT, dpi=110)
print(f"\nPNG: {OUT}")
