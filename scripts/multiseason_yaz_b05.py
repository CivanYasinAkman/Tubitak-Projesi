"""Yaz kompozitine B05 ekle (yalniz 20 ve 22 Temmuz 2025 sahneleri; kullanici karari 26.11.2026).

Mevcut kompozit (outputs/glint_composite_jul2025_100m.tif, 11.07-01.08, 100 m asindirma, B05 yok) YENIDEN
OKUNMAZ. 20/22 Temmuz'da secilmis pikseller icin o gunun kesisen sahnelerinden yalniz B05 ve B11 okunur;
B11 degeri kompozitteki G ile eslesen sahnenin B05'i alinir (ayni gun iki yorunge gorebildigi icin).
500 m kiyi tamponu: mevcut gecerli su alani (100 m asindirilmis) 4 piksel daha asindirilir (yaklasik).
Cikti: outputs/multiseason/composite_yaz_100m.tif (diger mevsimlerle ayni bant duzeni)
"""
import time
from datetime import date
from pathlib import Path

import numpy as np
import planetary_computer
import pystac_client
import rasterio
from odc.geo.geobox import GeoBox
from odc.stac import load
from rasterio.features import rasterize
from scipy import ndimage
import geopandas as gpd
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "multiseason"
SRC = ROOT / "outputs/glint_composite_jul2025_100m.tif"
D0 = date(2025, 7, 11)
DAYS = [date(2025, 7, 20), date(2025, 7, 22)]
TOL = 5e-5  # reflektans nicemi 1e-4


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / "composite_log.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")


with rasterio.open(SRC) as s:
    a = s.read().astype("float32")
    CRS, AFF, SHAPE = s.crs.to_string(), s.transform, (s.height, s.width)
B = dict(zip(["B02", "B03", "B04", "B8A", "B11", "gun", "nval"], a))
GBOX = GeoBox(SHAPE, AFF, CRS)
ref = np.isfinite(B["nval"])                       # SYB ∩ en az bir kez su (100 m asindirma)
ref500 = ndimage.binary_erosion(ref, iterations=4)  # ~500 m
log(f"[yaz] referans su {int(ref.sum()):,} -> 500 m ile {int(ref500.sum()):,}")

def fp_mask(it):
    g = gpd.GeoSeries([shape(it.geometry)], crs=4326).to_crs(CRS).iloc[0]
    return rasterize([(g, 1)], out_shape=SHAPE, transform=AFF, fill=0, dtype="uint8").astype(bool)


B05 = np.full(SHAPE, np.nan, "float32")
match_n = np.zeros(SHAPE, "int8")
cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
for d in DAYS:
    di = (d - D0).days
    sel = (B["gun"] == di) & np.isfinite(B["B11"])
    items = list(cat.search(collections=["sentinel-2-l2a"], bbox=[26.6, 40.2, 30.0, 41.3],
                            datetime=f"{d}/{d}T23:59:59Z").items())
    items.sort(key=lambda it: (it.properties["s2:mgrs_tile"], it.id))
    items = [it for it in items if (sel & fp_mask(it)).any()]
    log(f"[yaz] {d}: {len(items)} sahne, secili piksel {int(sel.sum()):,}")
    for k, it in enumerate(items, 1):
        ds = None
        for t in range(2):
            try:
                ds = load([planetary_computer.sign(it)], bands=["B05", "B11"], geobox=GBOX,
                          resampling="average", chunks={"x": 1024, "y": 1024}).isel(time=0).compute()
                break
            except Exception as ex:
                log(f"   deneme {t + 1} hata: {type(ex).__name__}: {str(ex)[:150]}")
                time.sleep(10)
        if ds is None:
            log(f"[yaz] {it.id} OKUNAMADI")
            continue
        off = 1000 if float(it.properties["s2:processing_baseline"]) >= 4.0 else 0
        r = {b: np.where(ds[b].values == 0, np.nan, (ds[b].values.astype("float32") - off) / 1e4) for b in ("B05", "B11")}
        m = sel & np.isfinite(r["B11"]) & (np.abs(r["B11"] - B["B11"]) < TOL) & np.isfinite(r["B05"])
        new = m & ~np.isfinite(B05)
        B05[new] = r["B05"][new]
        match_n += m
        log(f"[yaz] [{d} {k}/{len(items)}] {it.properties['s2:mgrs_tile']} o{it.properties['sat:relative_orbit']} "
            f"eslesen {int(m.sum()):,}")
    got = sel & np.isfinite(B05)
    log(f"[yaz] {d}: B05 bulunan {int(got.sum()):,} / {int(sel.sum()):,}")

# farkli degerli coklu eslesme kontrolu yok (ilk eslesen alinir); coklu eslesme sayisi kaydedilir
log(f"[yaz] birden fazla sahneyle eslesen piksel: {int((match_n > 1).sum()):,}")
bands = {"B02": B["B02"], "B03": B["B03"], "B04": B["B04"], "B05": B05, "B8A": B["B8A"], "B11": B["B11"]}
prof = dict(driver="GTiff", height=SHAPE[0], width=SHAPE[1], count=9, dtype="float32", crs=CRS,
            transform=AFF, nodata=np.nan, compress="deflate")
with rasterio.open(OUT / "composite_yaz_100m.tif", "w", **prof) as dst:
    for k, (b, v) in enumerate(bands.items(), 1):
        dst.write(np.where(ref500, v, np.nan), k); dst.set_band_description(k, b)
    dst.write(np.where(ref500, B["gun"], np.nan), 7); dst.set_band_description(7, f"gun_indeksi (0={D0})")
    dst.write(np.where(ref500, B["nval"], np.nan), 8); dst.set_band_description(8, "gecerli_sahne_sayisi")
    dst.write(ref500.astype("float32"), 9); dst.set_band_description(9, "su_goruldu")
log("[yaz] BITTI: composite_yaz_100m.tif")
