"""SON TEST: kalibrasyonsuz fiziksel Secchi derinligi (QAA v6 + Lee ve ark. 2015), Sentinel-2 Sen2Cor kompozitleri.
On kayit: docs/durum_ozeti.md, 'SON TEST'. HICBIR PARAMETRE BULTENE GORE AYARLANMADI.

Uyarlamalar (on kayitla ayni):
  1) Kompozitte 443 nm (B01) yok: QAA v6'da rrs(443) gecen her yerde rrs(490) (B02) kullanilir:
     chi: (rrs443+rrs490) -> 2*rrs490 ; a(670) dalinda (Rrs443+Rrs490) -> 2*Rrs490 ; eta: rrs443/rrs555 -> rrs490/rrs560.
  2) Bant eslestirme: 555 -> B03 (560 nm), 670 -> B04 (665 nm). Referans bant QAA v6 kurali: Rrs(665) < 0.0015 ise 560, degilse 665.
  3) Gunes zenit acisi kompozitte yok: pikselin kompozit gunu + enlem/boylamindan 09:00 UTC icin hesaplanir.
  4) Lee 2015 'en seffaf pencere' 443-665 yerine B02-B05 (490-705); yazda B05'siz piksellerde B02-B04.
Yansima: rho = Bx - B11 (Sen2Cor BOA, basit SWIR parlama cikarma); Rrs = rho/pi.
Girdi: outputs/multiseason/composite_*_100m.tif, outputs/multiseason/syb_mevsim_gecerli_piksel.csv (dahil ciftler)
Cikti: outputs/multiseason/fiziksel/
"""
from datetime import date, timedelta
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from rasterio.features import rasterize
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
MS = ROOT / "outputs" / "multiseason"
OUT = MS / "fiziksel"
OUT.mkdir(parents=True, exist_ok=True)
SEASONS = ["kis", "ilkbahar", "yaz"]
DAY0 = {"kis": date(2025, 1, 18), "ilkbahar": date(2025, 5, 3), "yaz": date(2025, 7, 11)}
UTC_HOUR = 9.0

BANDS = ["B02", "B03", "B04", "B05"]
WL = {"B02": 490.0, "B03": 560.0, "B04": 665.0, "B05": 705.0}
AW = {"B02": 0.0150, "B03": 0.0619, "B04": 0.4290, "B05": 0.70}       # Pope & Fry 1997 (705 yaklasik)
BBW = {b: 0.0038 * (400.0 / WL[b]) ** 4.32 for b in BANDS}             # Morel 1974 (QAA bicimi)
G0, G1 = 0.089, 0.1245
M0, M1, M2, M3, GAM = 0.005, 4.259, 0.52, 10.8, 0.265                  # Lee ve ark. 2013 Kd


def solar_zenith_deg(doy, lat, lon, hour_utc):
    g = 2 * np.pi / 365.0 * (doy - 1 + (hour_utc - 12) / 24.0)
    decl = (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g)
            + 0.000907 * np.sin(2 * g) - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))
    eqt = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g)
                    - 0.040849 * np.sin(2 * g))
    tst = hour_utc * 60 + eqt + 4 * lon
    ha = np.radians(tst / 4 - 180)
    la = np.radians(lat)
    cz = np.sin(la) * np.sin(decl) + np.cos(la) * np.cos(decl) * np.cos(ha)
    return np.degrees(np.arccos(np.clip(cz, -1, 1)))


def qaa_secchi(rho, theta_s):
    """rho: dict bant -> 1B dizi (B11 cikarilmis BOA). Donus: Zsd, Kd_min, tr bant indeksi, ref bant (560/665)."""
    Rrs = {b: rho[b] / np.pi for b in BANDS}
    rrs = {b: Rrs[b] / (0.52 + 1.7 * Rrs[b]) for b in BANDS}
    u = {b: (-G0 + np.sqrt(G0 ** 2 + 4 * G1 * rrs[b])) / (2 * G1) for b in BANDS}
    r490, r560, r665 = rrs["B02"], rrs["B03"], rrs["B04"]
    # referans bant
    use560 = Rrs["B04"] < 0.0015
    with np.errstate(all="ignore"):
        chi = np.log10((2 * r490) / (r560 + 5 * r665 / r490 * r665))
        a560 = AW["B03"] + 10 ** (-1.146 - 1.366 * chi - 0.469 * chi ** 2)
        a665 = AW["B04"] + 0.39 * (Rrs["B04"] / (2 * Rrs["B02"])) ** 1.14
        a0 = np.where(use560, a560, a665)
        u0 = np.where(use560, u["B03"], u["B04"])
        bbw0 = np.where(use560, BBW["B03"], BBW["B04"])
        wl0 = np.where(use560, WL["B03"], WL["B04"])
        bbp0 = u0 * a0 / (1 - u0) - bbw0
        eta = 2.0 * (1 - 1.2 * np.exp(-0.9 * r490 / r560))
        Kd = {}
        for b in BANDS:
            bbp = bbp0 * (wl0 / WL[b]) ** eta
            bb = BBW[b] + bbp
            a = (1 - u[b]) * bb / u[b]
            k = (1 + M0 * theta_s) * a + (1 - GAM * BBW[b] / bb) * M1 * (1 - M2 * np.exp(-M3 * a)) * bb
            ok = np.isfinite(k) & (a > 0) & (bb > 0) & (u[b] > 0) & (k > 0)
            Kd[b] = np.where(ok, k, np.nan)
    K = np.vstack([Kd[b] for b in BANDS])
    # B02-B04 zorunlu; B05 varsa aday
    core_ok = np.isfinite(K[:3]).all(0)
    Kc = np.where(np.isfinite(K), K, np.inf)
    itr = np.argmin(Kc, axis=0)
    kmin = Kc[itr, np.arange(K.shape[1])]
    R = np.vstack([Rrs[b] for b in BANDS])
    rtr = R[itr, np.arange(K.shape[1])]
    with np.errstate(all="ignore"):
        zsd = 1.0 / (2.5 * kmin) * np.log(np.abs(0.14 - rtr) / 0.013)
    good = core_ok & np.isfinite(zsd) & (zsd > 0)
    return np.where(good, zsd, np.nan), np.where(good, kmin, np.nan), np.where(good, itr, -1), np.where(use560, 560, 665)


# --- rasterlar ve piksel kumeleri (iterasyon 1 ile ayni)
comp = {}
for sn in SEASONS:
    with rasterio.open(MS / f"composite_{sn}_100m.tif") as s:
        a = s.read().astype("float64")
        desc, crs, aff, shape = s.descriptions, s.crs, s.transform, (s.height, s.width)
    comp[sn] = {d.split(" ")[0]: a[i] for i, d in enumerate(desc)}
ever_any = np.zeros(shape, bool)
for sn in SEASONS:
    ever_any |= comp[sn]["su_goruldu"] > 0
rr, cc = np.indices(shape)
xs, ys = rasterio.transform.xy(aff, rr.ravel(), cc.ravel(), offset="center")
lon, lat = Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform(np.asarray(xs), np.asarray(ys))
lon, lat = lon.reshape(shape), lat.reshape(shape)

syb = gpd.read_file(ROOT / "data/syb_polygons/marmara_syb_4326.geojson").to_crs(crs)
pairs = pd.read_csv(MS / "syb_mevsim_gecerli_piksel.csv", encoding="utf-8-sig")
pairs = pairs[pairs.haric_neden.isna()][["SYB", "mevsim", "SDD_bulten"]].reset_index(drop=True)
assert len(pairs) == 35, len(pairs)

# --- piksel Zsd haritalari
zmap = {}
for sn in SEASONS:
    C = comp[sn]
    v = ever_any & np.isfinite(C["B02"]) & np.isfinite(C["B11"])
    rho = {b: (C[b] - C["B11"])[v] for b in BANDS}
    pos = (rho["B02"] > 0) & (rho["B03"] > 0) & (rho["B04"] > 0)
    rho5 = rho["B05"].copy(); rho5[~(rho5 > 0)] = np.nan   # B05 yoksa/<=0 ise aday degil
    rho["B05"] = rho5
    doy = np.array([(DAY0[sn] + timedelta(days=int(dd))).timetuple().tm_yday if np.isfinite(dd) else np.nan
                    for dd in C["gun_indeksi"][v]])
    th = solar_zenith_deg(doy, lat[v], lon[v], UTC_HOUR)
    z, k, itr, ref = qaa_secchi({b: np.where(pos, rho[b], np.nan) for b in BANDS}, th)
    full = {n: np.full(shape, np.nan) for n in ("zsd", "kd", "itr", "ref", "th")}
    full["zsd"][v], full["kd"][v], full["itr"][v], full["ref"][v], full["th"][v] = z, k, itr, ref, th
    zmap[sn] = full
    prof = dict(driver="GTiff", height=shape[0], width=shape[1], count=2, dtype="float32", crs=crs,
                transform=aff, nodata=np.nan, compress="deflate")
    with rasterio.open(OUT / f"zsd_{sn}_100m.tif", "w", **prof) as dst:
        dst.write(full["zsd"].astype("float32"), 1); dst.set_band_description(1, "Zsd_m")
        dst.write(full["kd"].astype("float32"), 2); dst.set_band_description(2, "Kd_min_m-1")
    print(f"{sn}: gecerli Zsd piksel {int(np.isfinite(z).sum()):,}/{int(v.sum()):,}, "
          f"Zsd medyan {np.nanmedian(z):.2f} m, theta_s medyan {np.nanmedian(th):.1f}, "
          f"ref 560 payi %{100 * np.mean(ref[np.isfinite(z)] == 560):.0f}, "
          f"tr bant payi {dict(zip(BANDS, [round(100 * np.mean(itr[np.isfinite(z)] == i)) for i in range(4)]))}")

# --- SYB medyanlari
rows = []
for _, p in pairs.iterrows():
    m = rasterize([(syb.loc[syb.SYB == p.SYB].geometry.iloc[0], 1)], out_shape=shape, transform=aff,
                  fill=0, dtype="uint8").astype(bool)
    F = zmap[p.mevsim]
    zz = F["zsd"][m & np.isfinite(F["zsd"])]
    allv = m & ever_any & np.isfinite(comp[p.mevsim]["B02"]) & np.isfinite(comp[p.mevsim]["B11"])
    it = F["itr"][m & np.isfinite(F["zsd"])]
    rows.append({"SYB": p.SYB, "mevsim": p.mevsim, "SDD_bulten": p.SDD_bulten,
                 "Zsd_medyan": float(np.median(zz)) if zz.size else np.nan,
                 "Zsd_p25": float(np.percentile(zz, 25)) if zz.size else np.nan,
                 "Zsd_p75": float(np.percentile(zz, 75)) if zz.size else np.nan,
                 "Zsd_px": int(zz.size), "kompozit_gecerli_px": int(allv.sum()),
                 "Zsd_gecerli_%": 100 * zz.size / max(allv.sum(), 1),
                 "Kd_min_medyan": float(np.median(F["kd"][m & np.isfinite(F["zsd"])])) if zz.size else np.nan,
                 "tr_bant_B02_%": 100 * float(np.mean(it == 0)) if zz.size else np.nan,
                 "tr_bant_B03_%": 100 * float(np.mean(it == 1)) if zz.size else np.nan,
                 "ref560_%": 100 * float(np.mean(F["ref"][m & np.isfinite(F["zsd"])] == 560)) if zz.size else np.nan,
                 "theta_s_medyan": float(np.median(F["th"][m & np.isfinite(F["zsd"])])) if zz.size else np.nan})
tab = pd.DataFrame(rows)
tab.to_csv(OUT / "fiziksel_syb_zsd.csv", index=False, encoding="utf-8-sig")


def summary(g, label):
    o, p = g.SDD_bulten.to_numpy(float), g.Zsd_medyan.to_numpy(float)
    k = np.isfinite(p)
    o, p = o[k], p[k]
    rho_, pr = stats.spearmanr(o, p)
    r_, prp = stats.pearsonr(o, p)
    e = p - o
    null = np.sqrt(np.mean((o - o.mean()) ** 2))
    return {"kume": label, "n": int(k.sum()), "spearman_rho": rho_, "spearman_p": pr, "pearson_r": r_,
            "pearson_p": prp, "bias_m": e.mean(), "RMSE_m": np.sqrt(np.mean(e ** 2)), "MAE_m": np.abs(e).mean(),
            "bos_model_RMSE_m (bulten ort.)": null, "RMSE/bos": np.sqrt(np.mean(e ** 2)) / null,
            "Zsd_ort_m": p.mean(), "bulten_ort_m": o.mean()}


res = [summary(tab, "tum veri")] + [summary(tab[tab.mevsim == s], s) for s in SEASONS]
rt = pd.DataFrame(res)
crit = bool(rt.loc[0, "spearman_rho"] > 0 and rt.loc[0, "spearman_p"] < 0.05)
rt["olcut (tum veri rho>0 ve p<0.05)"] = [crit, "", "", ""]
rt.to_csv(OUT / "fiziksel_sonuc.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
print(rt.round(4).to_string(index=False))
print("OLCUT SAGLANDI:", crit)
print(tab.round(2).to_string(index=False))

# --- grafik
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SC = {"kis": "#2a78d6", "ilkbahar": "#1f9e6e", "yaz": "#d9622b"}
TR = {"kis": "kış (18-19 Ocak)", "ilkbahar": "ilkbahar (3-14 Mayıs)", "yaz": "yaz (11.07-01.08)"}
hi = max(16, np.nanmax(tab[["SDD_bulten", "Zsd_medyan"]].to_numpy()) * 1.08)
fig, ax = plt.subplots(figsize=(8.2, 8), constrained_layout=True, facecolor=SURF)
ax.set_facecolor(SURF)
ax.plot([0, hi], [0, hi], color=INK2, lw=1, ls="--", label="1:1")
for s in SEASONS:
    g = tab[tab.mevsim == s]
    rr_ = rt[rt.kume == s].iloc[0]
    ax.errorbar(g.SDD_bulten, g.Zsd_medyan, yerr=[g.Zsd_medyan - g.Zsd_p25, g.Zsd_p75 - g.Zsd_medyan],
                fmt="o", ms=6.5, color=SC[s], mec=SURF, mew=1.2, ecolor=SC[s], elinewidth=0.8, alpha=0.95,
                label=f"{TR[s]}: n={int(rr_.n)}, ρ={rr_.spearman_rho:.2f}", zorder=3)
    for _, q in g.iterrows():
        ax.annotate(q.SYB.replace("MRM", ""), (q.SDD_bulten, q.Zsd_medyan), xytext=(4, 3),
                    textcoords="offset points", fontsize=8, color=INK2)
a0 = rt.iloc[0]
ax.set_title(f"Kalibrasyonsuz QAA v6 + Lee 2015 Secchi, SYB medyanı (çubuk: çeyrekler arası)\n"
             f"Tüm veri n={int(a0.n)}: Spearman ρ={a0.spearman_rho:.2f} (p={a0.spearman_p:.3g}), "
             f"r={a0.pearson_r:.2f}, bias {a0.bias_m:+.2f} m, RMSE {a0['RMSE_m']:.2f} m "
             f"(boş {a0['bos_model_RMSE_m (bulten ort.)']:.2f})", fontsize=9.5, color=INK, loc="left")
ax.set_xlim(0, hi); ax.set_ylim(0, hi); ax.set_aspect("equal")
ax.set_xlabel("Bülten SDD 2025 (m)", color=INK2); ax.set_ylabel("Sentinel-2 fiziksel Zsd, SYB medyanı (m)", color=INK2)
ax.grid(color=GRID, lw=0.6); ax.tick_params(colors=INK2)
for sp in ax.spines.values():
    sp.set_color(GRID)
ax.legend(loc="upper left", fontsize=8.5, frameon=False)
fig.savefig(OUT / "fiziksel_sacilim.png", dpi=110, facecolor=SURF)
print("PNG yazildi")
