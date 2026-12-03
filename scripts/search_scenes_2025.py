"""Planetary Computer'da Marmara icin Sentinel-2 L2A sahne arama (indirme YOK).

Uc kampanya donemi, her biri 5 gun iki yana genisletilmis.
Cikti: outputs/scene_search_2025.csv (sahne basina bir satir)
"""
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import pystac_client

BBOX = [26.6, 40.2, 30.0, 41.3]  # lon_min, lat_min, lon_max, lat_max
PAD = timedelta(days=5)
PERIODS = {
    "ocak": (date(2025, 1, 7), date(2025, 1, 23)),
    "mayis": (date(2025, 5, 3), date(2025, 5, 14)),
    "temmuz": (date(2025, 7, 16), date(2025, 7, 27)),
}
OUT = Path(__file__).resolve().parents[1] / "outputs" / "scene_search_2025.csv"

catalog = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")

rows = []
for name, (start, end) in PERIODS.items():
    s, e = start - PAD, end + PAD
    search = catalog.search(
        collections=["sentinel-2-l2a"],
        bbox=BBOX,
        datetime=f"{s.isoformat()}/{e.isoformat()}T23:59:59Z",
    )
    items = list(search.items())
    print(f"{name}: {s} .. {e} -> {len(items)} sahne")
    for it in items:
        p = it.properties
        rows.append({
            "donem": name,
            "pencere": f"{s}..{e}",
            "tarih": it.datetime.date().isoformat(),
            "saat_utc": it.datetime.strftime("%H:%M"),
            "tile": p.get("s2:mgrs_tile"),
            "platform": p.get("platform"),
            "orbit": p.get("sat:relative_orbit"),
            "bulut_%": p.get("eo:cloud_cover"),
            "su_%": p.get("s2:water_percentage"),
            "nodata_%": p.get("s2:nodata_pixel_percentage"),
            "baseline": p.get("s2:processing_baseline"),
            "id": it.id,
        })

df = pd.DataFrame(rows).sort_values(["donem", "tarih", "tile"])
OUT.parent.mkdir(exist_ok=True)
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"\nYazildi: {OUT}  ({len(df)} satir)")
pd.set_option("display.width", 250, "display.max_rows", 500)
print(df.drop(columns=["id", "pencere"]).to_string(index=False))
