"""Cok mevsimli en az parlamali gun kompoziti (Sen2Cor L2A, 100 m), 2025 kis / ilkbahar / yaz.

Kullanim:  python scripts/multiseason_composite.py kis ilkbahar yaz
Yontem glint_flag_composite_jul2025.py ile ayni, farklar:
  - bantlara B05 eklendi
  - kiyi tamponu 500 m (SCL==6 maskesi sahne basina 5 piksel asindirilir)
  - izgara mevcut yaz kompozitinden alinir (birebir hizali)
  - her 5 sahnede ara durum outputs/multiseason/_ara/<mevsim>_state.npz dosyasina yazilir (kaldigi yerden devam)
Cikti: outputs/multiseason/composite_<mevsim>_100m.tif
  B02 B03 B04 B05 B8A B11(=G) gun_indeksi gecerli_sahne_sayisi su_goruldu(0/1)
"""
import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import planetary_computer
import pystac_client
import rasterio
from odc.geo.geobox import GeoBox
from odc.stac import load
from rasterio.features import rasterize
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "multiseason"
ARA = OUT / "_ara"
ARA.mkdir(parents=True, exist_ok=True)
SEASONS = {
    "yaz": (date(2025, 7, 11), date(2025, 8, 1)),
    "ilkbahar": (date(2025, 5, 3), date(2025, 5, 14)),
    # kis: kullanici karari (26.11.2026) yalniz kullanilabilir 18-19 Ocak sahneleri (kampanya 07-23.01)
    "kis": (date(2025, 1, 18), date(2025, 1, 19)),
}
BBOX = [26.6, 40.2, 30.0, 41.3]
G_MAX = 0.02
ERODE = 5  # 5 x 100 m = 500 m
BANDS = ["B02", "B03", "B04", "B05", "B8A", "B11"]

with rasterio.open(ROOT / "outputs/glint_composite_jul2025_100m.tif") as s:
    CRS, AFF, SHAPE = s.crs.to_string(), s.transform, (s.height, s.width)
GBOX = GeoBox(SHAPE, AFF, CRS)
syb = gpd.read_file(ROOT / "data/syb_polygons/marmara_syb_4326.geojson").to_crs(CRS)
SEA = rasterize(((g, 1) for g in syb.geometry), out_shape=SHAPE, transform=AFF, fill=0, dtype="uint8") > 0


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(OUT / "composite_log.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_item(it, tries=2):
    for k in range(tries):
        try:
            return load([planetary_computer.sign(it)], bands=BANDS + ["SCL"], geobox=GBOX,
                        resampling={"*": "average", "SCL": "mode"},
                        chunks={"x": 1024, "y": 1024}).isel(time=0).compute()
        except Exception as ex:
            log(f"   deneme {k + 1} hata: {type(ex).__name__}: {str(ex)[:200]}")
            time.sleep(10)
    return None


def run(season):
    tif = OUT / f"composite_{season}_100m.tif"
    if tif.exists():
        log(f"[{season}] zaten var, atlandi: {tif.name}")
        return
    s, e = SEASONS[season]
    cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
    items = list(cat.search(collections=["sentinel-2-l2a"], bbox=BBOX,
                            datetime=f"{s}/{e}T23:59:59Z").items())
    items.sort(key=lambda it: (it.datetime, it.properties["s2:mgrs_tile"], it.id))
    log(f"[{season}] {len(items)} sahne, {s}..{e}")

    st_path = ARA / f"{season}_state.npz"
    rows_path = ARA / f"{season}_scenes.json"
    if st_path.exists():
        z = np.load(st_path)
        best_g, best_day, n_valid, ever = z["best_g"], z["best_day"], z["n_valid"], z["ever"]
        best_val = {b: z[b] for b in BANDS}
        done = int(z["done"])
        rows = json.loads(rows_path.read_text(encoding="utf-8")) if rows_path.exists() else []
        log(f"[{season}] ara durumdan devam: {done} sahne islenmis")
    else:
        best_g = np.full(SHAPE, np.inf, "float32")
        best_day = np.full(SHAPE, -1, "int16")
        n_valid = np.zeros(SHAPE, "int16")
        ever = np.zeros(SHAPE, bool)
        best_val = {b: np.full(SHAPE, np.nan, "float32") for b in BANDS}
        done, rows = 0, []

    def save_state(k):
        np.savez(st_path, best_g=best_g, best_day=best_day, n_valid=n_valid, ever=ever, done=k, **best_val)
        rows_path.write_text(json.dumps(rows), encoding="utf-8")

    fails = 0
    for i in range(done, len(items)):
        it = items[i]
        p = it.properties
        d = it.datetime.date()
        ds = load_item(it)
        if ds is None:
            fails += 1
            log(f"[{season}] [{i + 1}/{len(items)}] {it.id} OKUNAMADI (2 deneme)")
            rows.append({"id": it.id, "tarih": d.isoformat(), "okunamadi": True})
            continue
        off = 1000 if float(p["s2:processing_baseline"]) >= 4.0 else 0
        R = {}
        for b in BANDS:
            dn = ds[b].values.astype("float32")
            R[b] = np.where(dn == 0, np.nan, (dn - off) / 10000.0)
        scl = ds["SCL"].values
        w = ndimage.binary_erosion(scl == 6, iterations=ERODE) & SEA
        ever |= w
        G = R["B11"]
        ok = w & np.isfinite(G)
        for b in BANDS:
            ok &= np.isfinite(R[b])
        good = ok & (G <= G_MAX)
        n_valid += good
        upd = good & (G < best_g)
        best_g[upd] = G[upd]
        best_day[upd] = (d - s).days
        for b in BANDS:
            best_val[b][upd] = R[b][upd]
        gmed = float(np.median(G[ok])) if ok.any() else float("nan")
        rows.append({"id": it.id, "tarih": d.isoformat(), "tile": p["s2:mgrs_tile"],
                     "orbit": p["sat:relative_orbit"], "bulut_tile_%": p["eo:cloud_cover"],
                     "su_px": int(ok.sum()), "G_le_0.02_px": int(good.sum()), "G_medyan": gmed})
        log(f"[{season}] [{i + 1}/{len(items)}] {d} {p['s2:mgrs_tile']} o{p['sat:relative_orbit']} "
            f"su={int(ok.sum()):,} G<=0.02={int(good.sum()):,} G_med={gmed:.4f}")
        if (i + 1) % 5 == 0:
            save_state(i + 1)
    save_state(len(items))

    pd.DataFrame(rows).to_csv(OUT / f"scenes_{season}.csv", index=False, encoding="utf-8-sig")
    prof = dict(driver="GTiff", height=SHAPE[0], width=SHAPE[1], count=9, dtype="float32", crs=CRS,
                transform=AFF, nodata=np.nan, compress="deflate")
    tmp = tif.with_suffix(".tmp.tif")
    with rasterio.open(tmp, "w", **prof) as dst:
        for k, b in enumerate(BANDS, 1):
            dst.write(best_val[b], k); dst.set_band_description(k, b)
        dst.write(np.where(best_day >= 0, best_day, np.nan).astype("float32"), 7)
        dst.set_band_description(7, f"gun_indeksi (0={s})")
        dst.write(n_valid.astype("float32"), 8); dst.set_band_description(8, "gecerli_sahne_sayisi")
        dst.write(ever.astype("float32"), 9); dst.set_band_description(9, "su_goruldu")
    tmp.replace(tif)
    sel = np.isfinite(best_val["B02"])
    log(f"[{season}] BITTI: gecerli piksel {int(sel.sum()):,} / su goruldu {int(ever.sum()):,}; "
        f"okunamayan sahne {fails}")


if __name__ == "__main__":
    for sn in sys.argv[1:]:
        run(sn)
    log("HEPSI BITTI")
