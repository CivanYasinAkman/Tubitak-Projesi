#!/usr/bin/env bash
# ACOLITE LUT dosyalarini (S2A_MSI, bu testte gerekenler) onceden indirir.
# Kaynak YALNIZCA: raw.githubusercontent.com/acolite/acolite_luts (kullanici onayi 12.11.2026).
# Boyutlar GitHub API agacindan alinir; curl -C - ile kaldigi yerden devam; boyut kontrolu.
set -u
LUTDIR="/c/tools/acolite/acolite_py_win/data/LUT"
RAW="https://raw.githubusercontent.com/acolite/acolite_luts/main"
LOG="/c/tools/acolite/download_luts_log.txt"
MAN="/c/tools/acolite/luts_manifest.tsv"
mkdir -p "$LUTDIR"
log(){ echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
fsize(){ [ -f "$1" ] && stat -c %s "$1" || echo 0; }
get(){
  local url="$1" out="$2" want="$3" n=0 have
  mkdir -p "$(dirname "$out")"
  have=$(fsize "$out")
  if [ "$have" -eq "$want" ]; then log "ATLA (tamam) $(basename "$out")"; return 0; fi
  if [ "$have" -gt "$want" ]; then rm -f "$out"; fi
  while [ $n -lt 5 ]; do
    n=$((n+1))
    log "INDIR ($n) $(basename "$out") hedef=$want mevcut=$(fsize "$out")"
    curl -sSL --fail --retry 3 --retry-delay 10 --speed-limit 1000 --speed-time 120 \
         -C - -o "$out" "$url" 2>>"$LOG"
    have=$(fsize "$out")
    if [ "$have" -eq "$want" ]; then log "TAMAM $(basename "$out") $have B"; return 0; fi
    if [ "$have" -gt "$want" ]; then rm -f "$out"; fi
    sleep 15
  done
  log "HATA $out boyut=$have beklenen=$want"; return 1
}

TREE="/c/tools/acolite/luts_tree.json"
curl -sS --fail "https://api.github.com/repos/acolite/acolite_luts/git/trees/main?recursive=1" -o "$TREE"
python -I "$(dirname "$0")/acolite_lut_select.py" "$TREE" | tr -d '\r' > "$MAN"
log "LUT listesi: $(wc -l < "$MAN") dosya, $(awk -F'\t' '{s+=$2} END{printf "%.1f", s/1e6}' "$MAN") MB"
[ "$(wc -l < "$MAN")" -eq 14 ] || { log "HATA: 14 dosya bekleniyordu"; exit 2; }

FAIL=0
while IFS=$'\t' read -r path size; do
  get "$RAW/$path" "$LUTDIR/$path" "$size" || FAIL=1
done < "$MAN"
if [ $FAIL -eq 0 ]; then log "HEPSI TAMAM"; else log "BAZI DOSYALAR EKSIK, betigi tekrar calistir"; fi
exit $FAIL
