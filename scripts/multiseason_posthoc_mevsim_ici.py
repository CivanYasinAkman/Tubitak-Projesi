"""POST-HOC, KESIF AMACLI analiz (on kayitta yoktu; iterasyon 1 sonuclari goruldukten sonra kullanici istegiyle).

Yalniz ln(B02/B03). Her mevsim AYRI: ln(SDD) = a + b ln(B02'/B03'), bir-SYB-disarida dogrulama.
Bos model: ayni mevsimin egitim SYB'lerinin aritmetik ortalamasi. Ornek: iterasyon 1'in dahil ciftleri (ayni kurallar).
Yeni veri okuma yok. Girdi: outputs/multiseason/syb_mevsim_gecerli_piksel.csv
Cikti: outputs/multiseason/posthoc_mevsim_ici_B02B03.csv, posthoc_mevsim_ici_B02B03_tahmin.csv, .png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "multiseason"
t = pd.read_csv(OUT / "syb_mevsim_gecerli_piksel.csv", encoding="utf-8-sig")
d = t[t.haric_neden.isna()].copy()
d["x"] = np.log(d["B02'_ort"] / d["B03'_ort"])


def metrics(obs, pred):
    e = pred - obs
    return {"R2": 1 - np.sum(e ** 2) / np.sum((obs - obs.mean()) ** 2), "RMSE_m": float(np.sqrt(np.mean(e ** 2))),
            "MAE_m": float(np.mean(np.abs(e))), "r": float(np.corrcoef(obs, pred)[0, 1]), "bias_m": float(np.mean(e))}


rows, preds = [], []
for sn in ["kis", "ilkbahar", "yaz"]:
    g = d[d.mevsim == sn].reset_index(drop=True)
    y, x = g.SDD_bulten.to_numpy(float), g.x.to_numpy(float)
    ly, n = np.log(y), len(y)
    p, nul = np.empty(n), np.empty(n)
    for i in range(n):
        k = np.arange(n) != i
        b, a = np.polyfit(x[k], ly[k], 1)
        p[i] = np.exp(a + b * x[i]); nul[i] = y[k].mean()
    b, a = np.polyfit(x, ly, 1)
    mn, mf = metrics(y, nul), metrics(y, p)
    rows.append({"etiket": "POST-HOC, KESIF AMACLI", "mevsim": sn, "n_SYB": n,
                 "SDD_aralik_m": f"{y.min():.2f}-{y.max():.2f}", "SDD_ss_m": float(y.std(ddof=1)),
                 "a_tum": a, "b_tum": b, "r_ln_tum": float(np.corrcoef(x, ly)[0, 1]),
                 **{f"{k}_LOO": v for k, v in mf.items()},
                 **{f"bos_{k}_LOO": v for k, v in mn.items() if k in ("R2", "RMSE_m", "MAE_m")},
                 "RMSE_bos_orani": mf["RMSE_m"] / mn["RMSE_m"],
                 "onkayit_esigi_tutar_mi(R2>0 ve oran<=0.85)": bool(mf["R2"] > 0 and mf["RMSE_m"] / mn["RMSE_m"] <= 0.85)})
    preds.append(pd.DataFrame({"mevsim": sn, "SYB": g.SYB, "SDD_bulten": y, "ln_B02_B03": x,
                               "tahmin_LOO": p, "bos_LOO": nul}))
r = pd.DataFrame(rows)
r.to_csv(OUT / "posthoc_mevsim_ici_B02B03.csv", index=False, encoding="utf-8-sig")
pr = pd.concat(preds)
pr.to_csv(OUT / "posthoc_mevsim_ici_B02B03_tahmin.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
print(r.round(3).to_string(index=False))

INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SC = {"kis": "#2a78d6", "ilkbahar": "#1f9e6e", "yaz": "#d9622b"}
TR = {"kis": "Kış (18-19 Ocak)", "ilkbahar": "İlkbahar (3-14 Mayıs)", "yaz": "Yaz (11.07-01.08)"}
fig, axs = plt.subplots(1, 3, figsize=(16, 5.8), constrained_layout=True, facecolor=SURF)
lim = (0, 16)
for ax, row in zip(axs, rows):
    sn = row["mevsim"]; g = pr[pr.mevsim == sn]
    ax.set_facecolor(SURF)
    ax.fill_between(lim, [-2, 14], [2, 18], color=GRID, alpha=0.6, lw=0)
    ax.plot(lim, lim, color=INK2, lw=1, ls="--")
    ax.scatter(g.SDD_bulten, g.tahmin_LOO, s=46, color=SC[sn], edgecolor=SURF, linewidth=1.3, zorder=3)
    for _, q in g.iterrows():
        ax.annotate(q.SYB.replace("MRM", ""), (q.SDD_bulten, q.tahmin_LOO), xytext=(3, 2),
                    textcoords="offset points", fontsize=8, color=INK2)
    ax.set_title(f"{TR[sn]}, n = {row['n_SYB']} SYB\nR² {row['R2_LOO']:.2f}, RMSE {row['RMSE_m_LOO']:.2f} m "
                 f"(boş {row['bos_RMSE_m_LOO']:.2f}), r {row['r_LOO']:.2f}", fontsize=10, color=INK, loc="left")
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
    ax.set_xlabel("Bülten SDD 2025 (m)", color=INK2); ax.set_ylabel("Bir SYB dışarıda tahmin (m)", color=INK2)
    ax.grid(color=GRID, lw=0.6); ax.tick_params(colors=INK2)
    for sp in ax.spines.values():
        sp.set_color(GRID)
fig.suptitle("POST-HOC, KEŞİF AMAÇLI (ön kayıtta yok): ln(SDD) = a + b·ln(B02'/B03'), her mevsim ayrı, "
             "bir SYB dışarıda. Gri bant ±2 m.", fontsize=11, color=INK)
fig.savefig(OUT / "posthoc_mevsim_ici_B02B03.png", dpi=100, facecolor=SURF)
