#!/usr/bin/env bash
# ACOLITE Windows paketi + 22.07.2025 T35TNE L1C SAFE indirme betigi.
# Kaynaklar YALNIZCA: github.com/acolite/acolite (releases) ve gcp-public-data-sentinel-2.
# Dosyalar tek tek, sirayla indirilir. curl -C - ile kesilirse kaldigi yerden devam eder.
# Her dosya beklenen boyutla karsilastirilir; tutmazsa en fazla 5 kez yeniden denenir.
# Tekrar calistirmak guvenlidir: tamamlanmis dosyalar atlanir.
set -u
ROOT="/c/tools/acolite"
DL="$ROOT/downloads"
SAFE_NAME="S2A_MSIL1C_20250722T090411_N0511_R007_T35TNE_20250722T095837.SAFE"
SAFE_PREFIX="tiles/35/T/NE/$SAFE_NAME/"
GCS="https://storage.googleapis.com/gcp-public-data-sentinel-2"
ACO_URL="https://github.com/acolite/acolite/releases/download/20260421.0/acolite_py_win_20260421.0.tar.gz"
ACO_SIZE=298880204
LOG="$ROOT/download_log.txt"
mkdir -p "$DL" "$ROOT/l1c"

log(){ echo "$(date '+%F %T') $*" | tee -a "$LOG"; }

fsize(){ [ -f "$1" ] && stat -c %s "$1" || echo 0; }

# get URL HEDEF BOYUT
get(){
  local url="$1" out="$2" want="$3" n=0 have
  mkdir -p "$(dirname "$out")"
  have=$(fsize "$out")
  if [ "$have" -eq "$want" ]; then log "ATLA (tamam) $out"; return 0; fi
  if [ "$have" -gt "$want" ]; then log "BUYUK, siliniyor $out"; rm -f "$out"; fi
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

FAIL=0
# 1) ACOLITE paketi
get "$ACO_URL" "$DL/acolite_py_win_20260421.0.tar.gz" "$ACO_SIZE" || FAIL=1

# 2) SAFE dosya listesi (GCS JSON API, adlar + boyutlar)
MAN="$ROOT/l1c/${SAFE_NAME}.manifest.tsv"
curl -sS "https://storage.googleapis.com/storage/v1/b/gcp-public-data-sentinel-2/o?prefix=${SAFE_PREFIX}&fields=items(name,size)&maxResults=1000" \
 | python -I -c "import sys,json;[print(i['name']+'\t'+i['size']) for i in json.load(sys.stdin)['items']]" > "$MAN"
log "SAFE listesi: $(wc -l < "$MAN") dosya"

while IFS=$'\t' read -r name size; do
  rel="${name#tiles/35/T/NE/}"
  case "$rel" in
    *'_$folder$')  # bos klasor isaretleri -> bos klasor olustur
      mkdir -p "$ROOT/l1c/${rel%_\$folder\$}"; continue;;
  esac
  get "$GCS/$name" "$ROOT/l1c/$rel" "$size" || FAIL=1
done < "$MAN"
# SAFE icinde beklenen bos klasorler (yoksa)
mkdir -p "$ROOT/l1c/$SAFE_NAME/AUX_DATA" "$ROOT/l1c/$SAFE_NAME/HTML" "$ROOT/l1c/$SAFE_NAME/rep_info"

if [ $FAIL -eq 0 ]; then log "HEPSI TAMAM"; else log "BAZI DOSYALAR EKSIK, betigi tekrar calistir"; fi
exit $FAIL
