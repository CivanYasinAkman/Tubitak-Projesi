#!/usr/bin/env bash
# ACOLITE'in calisirken istedigi tek bir LUT'u indirir.
# Kullanim: download_acolite_one_lut.sh <depo_ici_yol>   ornek: WV/WV_201710C.nc
# Kural (kullanici, 12.11.2026): yalnizca raw.githubusercontent.com/acolite/acolite_luts ve < 50 MB.
# Boyut, daha once kaydedilen GitHub agacindan (luts_tree.json) okunur; kaldigi yerden devam; boyut kontrolu.
set -u
P="${1:?depo ici yol gerekli}"
LUTDIR="/c/tools/acolite/acolite_py_win/data/LUT"
RAW="https://raw.githubusercontent.com/acolite/acolite_luts/main"
TREE="/c/tools/acolite/luts_tree.json"
LOG="/c/tools/acolite/download_luts_log.txt"
MAXB=50000000
log(){ echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
fsize(){ [ -f "$1" ] && stat -c %s "$1" || echo 0; }

WANT=$(grep -A4 -F "\"path\": \"$P\"" "$TREE" | grep -o '"size": [0-9]*' | head -1 | grep -o '[0-9]*')
[ -n "$WANT" ] || { log "RED $P agacta yok"; exit 2; }
[ "$WANT" -lt "$MAXB" ] || { log "RED $P $WANT B >= 50 MB, kullaniciya sor"; exit 3; }

OUT="$LUTDIR/$P"; mkdir -p "$(dirname "$OUT")"
have=$(fsize "$OUT")
[ "$have" -eq "$WANT" ] && { log "ATLA (tamam) $P"; exit 0; }
[ "$have" -gt "$WANT" ] && rm -f "$OUT"
for n in 1 2 3 4 5; do
  log "INDIR ($n) $P hedef=$WANT mevcut=$(fsize "$OUT")"
  curl -sSL --fail --retry 3 --retry-delay 10 --speed-limit 1000 --speed-time 120 -C - -o "$OUT" "$RAW/$P" 2>>"$LOG"
  have=$(fsize "$OUT")
  [ "$have" -eq "$WANT" ] && { log "TAMAM $P $have B"; exit 0; }
  [ "$have" -gt "$WANT" ] && rm -f "$OUT"
  sleep 15
done
log "HATA $P boyut=$(fsize "$OUT") beklenen=$WANT"; exit 1
