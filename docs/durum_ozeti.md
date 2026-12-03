# Durum özeti: ACOLITE kurulumu ve tek sahne testi
Son güncelleme: 12 Kasım 2026, 23:10

## KARAR (kullanıcı, 12.11.2026, ~23:10): ACOLITE denemeleri burada bırakıldı
- **Tiled atlandı.** `dsf_aot_estimate=tiled` çalıştırması için ACOLITE, depodaki `ACOLITE-LUT-202110-Reverse/S2A_MSI/` altından `romix+rsky_t` ters LUT takımını istiyor: MOD1 ve MOD2 için 13'er bant, **26 dosya, toplam ~189 MB** (dosya başına en fazla 7,3 MB; boyutlar `C:\tools\acolite\luts_tree.json` listesinden). Kullanıcı indirmeyi reddetti. Hiçbir dosya inmedi.
- İleride gerekirse indirilebilir: kaynak `raw.githubusercontent.com/acolite/acolite_luts`, hedef `C:\tools\acolite\acolite_py_win\data\LUT\ACOLITE-LUT-202110-Reverse\S2A_MSI\`, betik `scripts/download_acolite_one_lut.sh <depo_ici_yol>` (her dosya 50 MB altında, boyut kontrolü ve kaldığı yerden devam var). Ayar dosyası hazır: `config/acolite/settings_bandirma_20250722_tiled_arayuzsuz.txt`. İndirmeden önce kullanıcıya sorulmalı.
- Eldeki en iyi ACOLITE sonucu: **fixed arayüzsüz** (`outputs/acolite/20250722_T35TNE_fixed_arayuzsuz/`; `dsf_interface_reflectance=False`, `dsf_residual_glint_correction=True`). Kuşkular (704-783 nm'de düz ~0,008, AOT 0,144) aşağıdaki "Arayüzsüz çalıştırma" bölümünde.
- Aşağıdaki "Sonraki adım" listesindeki ACOLITE maddeleri (tiled testi, 20/25 Temmuz tutarlılık testi) bu kararla askıya alındı.
- Boş kalan klasör: `C:\tools\acolite\acolite_py_win\data\LUT\ACOLITE-LUT-202110-Reverse\S2A_MSI\` (zararsız). Yarım tiled çıktısı: `outputs/acolite/20250722_T35TNE_tiled_arayuzsuz/` (L1R ve yarım L2R, kullanılmayacak).

## Biten
1. **İndirme hızı ölçüldü** (11.11.2026): GCS (gcp-public-data-sentinel-2) 266-305 KB/s, GitHub (acolite/acolite sürümleri) 62-82 KB/s.
2. **ACOLITE paketi indirildi ve doğrulandı:** `acolite_py_win_20260421.0.tar.gz`, 298.880.204 B (GitHub sürüm sayfasındaki boyutla aynı). İndirme 22:35-23:55 arası sürdü.
3. **ACOLITE kuruldu:** `C:\tools\acolite\acolite_py_win\` (828 MB). Proje `.venv`'ine dokunulmadı. Çalıştırılabilir dosya: `C:\tools\acolite\acolite_py_win\dist\acolite\acolite.exe`. CLI sözdizimi teyit edildi: `acolite.exe --settings <dosya>` (`--inputfile`, `--output` isteğe bağlı).
4. **22 Temmuz 2025 35TNE L1C SAFE indirildi ve doğrulandı:** `C:\tools\acolite\l1c\S2A_MSIL1C_20250722T090411_N0511_R007_T35TNE_20250722T095837.SAFE`. 66 dosyanın hepsi GCS listesindeki boyutla aynı, uyuşmayan dosya yok (802,7 MB). Boş klasör işaretleri (`_$folder$`) gerçek boş klasörlere çevrildi. İndirme 23:55-00:42 arası sürdü.
5. **Ayar dosyaları hazır:** `config/acolite/settings_bandirma_20250722_fixed.txt` ve `..._tiled.txt`. Bandırma kutusu `40.33,27.85,40.60,28.21` (G,B,K,D), 20 m, DSF, `dsf_interface_reflectance=True`, `dsf_residual_glint_correction=True`, `ancillary_data=False`, `dem_pressure=False`, L2W çıktısı `Rrs_*` ve `rhow_*` GeoTIFF olarak. Tüm ayar adları sürümün `config/defaults.txt` ve `config/defaults/S2A_MSI.txt` dosyalarıyla teyit edildi.
6. **Betikler:**
   - `scripts/download_acolite_test.sh`: paket ve SAFE indirmesi. Kaldığı yerden devam eder (resume), boyut kontrolü yapar, en fazla 5 deneme. Kayıt: `C:\tools\acolite\download_log.txt`.
   - `scripts/download_acolite_luts.sh` + `scripts/acolite_lut_select.py`: LUT indirmesi, aynı yöntemle. Kayıt: `C:\tools\acolite\download_luts_log.txt`.

## LUT indirmesi: TAMAMLANDI (12.11.2026, 01:56)
14 dosyanın hepsi listedeki boyutla aynı, toplam 384.557.632 B, uyuşmayan dosya yok. 01:43'teki bağlantı kopmasında 8. dosya kaldığı yerden devam ederek tamamlandı. Kullanıcı 01:56 civarında internet bağlantısını değiştirdi, son dosyalar o sırada saniyeler içinde indi.

### İndirme ayrıntıları
- **LUT indirmesi (384,6 MB, 14 dosya).** Paketin içinde LUT yok. Kaynak `raw.githubusercontent.com/acolite/acolite_luts`, kullanıcı onayıyla (12.11.2026). Dosyalar `C:\tools\acolite\acolite_py_win\data\LUT\` altına iniyor:
  - ACOLITE-LUT-202110 S2A_MSI, MOD1/MOD2 × 500/750/1013/1100 mb (8 × 42,8 MB)
  - RSKY-202102 S2A_MSI, MOD1/MOD2 (2 × 18,0 MB)
  - SKYDOME FFSS-202511 S2A_MSI (4 dosya, 6,3 MB)
- İlk deneme (00:45) hiç dosya indirmeden durdu. Neden GitHub API sınırı değildi. Betikteki Python kodu bash tırnakları içinde bozulmuştu ve dosya listesi boş geliyordu. Ayrıştırıcı ayrı dosyaya taşındı. İkinci deneme 00:52'de başladı, 14 dosyanın hepsi listede.
- Tahmini süre: 60-80 KB/s hızla yaklaşık 80-105 dk.

## Sonraki adım
1. LUT kaydında "HEPSI TAMAM" satırını ve 14 dosyanın boyutlarını kontrol et.
2. Bandırma testini çalıştır:
   `C:\tools\acolite\acolite_py_win\dist\acolite\acolite.exe --settings C:\Users\yasin\Desktop\tubitak_marmara\config\acolite\settings_bandirma_20250722_fixed.txt`
   ardından aynısını `..._tiled.txt` ile.
3. Sen2Cor ile karşılaştır (`outputs/glint_test_bandirma_202507.csv`, 22 Temmuz satırı): B02-B8A su medyanları, B04 ve B8A negatif piksel oranı, dikiş çizgileri. ACOLITE'in sonucu `rhow`, Sen2Cor'unki BOA yansıması. İkisi doğrudan aynı nicelik değil, bu yüzden karşılaştırmada parlama çıkarılmış Sen2Cor değerleri de kullanılmalı.
4. Sonuç iyiyse aynı yörüngede (7) 20 ve 25 Temmuz SAFE'leri, tutarlılık testi için.

## Bandırma fixed denemesi 1 (12.11.2026, 09:56): DURDURULDU
- L1R dönüşümü tamamlandı (17,7 s, 1516×1546 px, 13 bant): `outputs/acolite/20250722_T35TNE_fixed/`.
- 09:57:02'de ACOLITE beklenmeyen bir uzak LUT istedi: `https://raw.githubusercontent.com/acolite/acolite_luts/main/Gas/Gas_202106F.nc` (gaz geçirgenliği LUT'u, listemizde yoktu). İşlem kural gereği durduruldu, kullanıcı onayı bekleniyor.
- Dosya inmedi: `data/LUT/Gas/` klasörü oluştu ama boş, `data/` altında başka değişiklik yok.
- Kullanıcı onayıyla `Gas/Gas_202106F.nc` indirildi (10:04, 31.251.577 B, boyut doğru, 17 s).
- **Fixed denemesi 2 (10:05): DURDURULDU.** L1R tamam, 10:06:12'de ikinci uzak LUT istendi: `WV/WV_201710C.nc` (7.032.219 B, su buharı). Bekçi betiği ACOLITE'i otomatik durdurdu, dosya inmedi, `data/` değişmedi. Onay bekleniyor.
- Kullanıcı onayıyla `WV/WV_201710C.nc` indirildi (10:11, 7.032.219 B, boyut doğru). Fixed denemesi 3 başlatıldı (10:13).
- **Kalıcı kural (kullanıcı, 12.11.2026):** ACOLITE aynı depodan (acolite_luts) başka bir dosya isterse ve dosya 50 MB'tan küçükse indirilebilir. İndirmeden önce kullanıcıya dosya adı ve boyutu tek satırda söylenir. Başka bir adres ya da 50 MB ve üstü bir dosya çıkarsa dur ve sor. Betik: `scripts/download_acolite_one_lut.sh <depo_ici_yol>` (bu kuralı uygular).
- Depodaki klasörler: ACOLITE-LUT-202102(-Reverse), ACOLITE-LUT-202110(-Reverse), Gas, WV, RSKY-202102, SKYDOME. Bizde olmayan genel tablolar yalnızca Gas ve WV; WV_201710C dışında eksik genel LUT görünmüyor (Reverse LUT'lar DSF'de kullanılmıyor, kesin değil).
- Karşılaştırma betiği hazır: `scripts/compare_acolite_sen2cor_bandirma.py` (henüz çalıştırılmadı).
- **Fixed denemesi 3 (10:14) yarıda kalmış:** 10:29'da B11'de, kayıtta hata olmadan durmuş, L2W yok. Çıktıları `outputs/acolite/20250722_T35TNE_fixed_eski_deneme1-3/` klasörüne, konsol kayıtları `outputs/acolite/eski_konsol/` klasörüne taşındı (silinmedi).

## Bandırma fixed denemesi 4 (12.11.2026, 18:20-18:29): TAMAMLANDI
- ACOLITE arayüzünden (Load Settings + Run processing) çalıştırıldı. Arayüz kendi varsayılanından `rgb_rhos=True` ve `map_l2w=True` ekledi (yalnızca PNG).
- L1R 5,3 s; bant başına RevLUT 41-51 s (3. denemede 40-198 s idi); toplam yaklaşık 9 dk.
- Uzak istek yok, ACOLITE `data/` klasöründe yeni dosya yok, kayıtta hata yok.
- Çıktı: `outputs/acolite/20250722_T35TNE_fixed/` (865 MB): L1R/L2R/L2W `.nc`, 22 adet L2W GeoTIFF (`Rrs_*` ve `rhow_*`, 11 bant) + `l2_flags.tif`, PNG önizlemeler.
- Sıradaki: Sen2Cor karşılaştırması (`scripts/compare_acolite_sen2cor_bandirma.py`), ardından tiled ayarıyla aynı test.

## Sen2Cor karşılaştırması, deneme 4 (12.11.2026, ~18:45): ACOLITE SONUCU KULLANILAMAZ
- L2W GeoTIFF'lerde yalnızca 867 geçerli piksel var, gerisi 9.96921e36 dolgu değeri (nodata etiketi nan olduğu için okuyucu maskelemiyordu; betik düzeltildi).
- l2_flags: bit0 SWIR %34,7 ve bit2 TOA %21,9 (kara), **bit3 negatif rhow %66,7 (denizin neredeyse tamamı)**.
- L2R rhos (su pikselleri, medyan): 443 0,0089 | 492 0,0008 | 560 -0,0082 | 665 -0,0185 | 704-865 -0,021..-0,025. Negatif oranı: 492 %44, 560 %83, 665-865 %98-100.
- AOT_550 = 0,01 (alt sınır), model MOD1, uyum bantları B1+B2. rhot-rhos farkı 665-865 nm'de ~0,045-0,05 ve düz: aerosol değil, spektral olarak düz bir terim (parlama/arayüz) fazla çıkarılmış gibi. SWIR rhot yalnızca ~0,01. Kesin neden henüz belli değil.
- Sen2Cor (aynı su maskesi): BOA medyan B03 0,0223, B04 0,0141; BOA-B11 B03 0,0134, B04 0,0059 (B04 negatif %4,8).
- Çıktılar: `outputs/acolite_vs_sen2cor_bandirma_20250722.csv/.png` (ACOLITE sütunları dolgu değeri yüzünden anlamsız).

## Tanı çalıştırması rhog (12.11.2026, 18:57-19:07): TAMAM
- Ayar: `config/acolite/settings_bandirma_20250722_fixed_tani_rhog.txt` (fixed + `glint_write_rhog_all=True`). Çıktı: `outputs/acolite/20250722_T35TNE_fixed_tani_rhog/`. Uzak istek yok, hata yok, rhos deneme 4 ile birebir aynı.
- Su pikseli medyanları (1.530.760 px):

| nm | rhot | rhog (çıkarılan parlama) | rhos (son) | rhos+rhog (parlama öncesi) | negatif % son / parlama öncesi |
|---|---|---|---|---|---|
| 443 | 0,1274 | 0,0057 | 0,0089 | 0,0179 | 0,5 / 0,0 |
| 492 | 0,0935 | 0,0067 | 0,0008 | 0,0121 | 44 / 1 |
| 560 | 0,0617 | 0,0075 | -0,0082 | 0,0043 | 83 / 33 |
| 665 | 0,0385 | 0,0082 | -0,0185 | -0,0063 | 98 / 67 |
| 865 | 0,0246 | 0,0086 | -0,0225 | -0,0110 | 100 / 76 |
| 1614 | 0,0099 | 0,0085 | 0,0010 | 0,0097 | 0 / 0 |

- **Sonuç:** Parlama düzeltmesi bantlarda düz ve makul (~0,006-0,009, SWIR ile tutarlı), negatifliğin ana kaynağı değil. Parlama çıkarılmadan önce bile kırmızı/NIR negatif: atmosfer adımı (AOT alt sınırda 0,01 iken) 865 nm'de ~0,035 fazla çıkarıyor. Şüpheli: `dsf_interface_reflectance` (gökyüzü yansıması). Parlamasız çalıştırma bunu ayıracak.

## Parlamasız çalıştırma (12.11.2026, 21:02-21:10): TAMAM
- İlk deneme (20:52) bekçinin YANLIŞ ALARMIYLA durduruldu: TaskStop arka plandaki eski bekçi kopyalarını öldürmemişti, üçü aynı geçici dosyaya yazınca yarım liste okundu. Gerçekte `data/` değişmedi (2010 dosya, yeni dosya yok). Yarım çıktı: `outputs/acolite/20250722_T35TNE_fixed_parlamasiz_yarim_yanlis_alarm/`. Bekçi düzeltildi (kendi dosyası, eksik listede alarm yok); durdururken süreç PID ile de öldürülmeli.
- Ayar: `config/acolite/settings_bandirma_20250722_fixed_parlamasiz.txt` (`dsf_residual_glint_correction=False`, `dsf_interface_reflectance=False`). Çıktı: `outputs/acolite/20250722_T35TNE_fixed_parlamasiz/`. Uzak istek yok, hata yok.
- **DSF seçimi tamamen değişti:** AOT_550 0,144, model MOD2, uyum bantları B8+B8A (arayüz yansıması açıkken: AOT 0,01 alt sınır, MOD1, B1+B2).
- rhos medyanı (aynı su pikselleri): 443 0,0350 | 560 0,0241 | 665 0,0144 | 865 0,0105 | 1614 0,0041. 400-900 nm'de negatif piksel %0, L2W negatif bayrağı %0.
- Yorum: arayüz yansıması açıkken DSF'nin kullandığı karanlık NIR değeri gökyüzü yansıması çıkarılınca negatife düşüyor, AOT alt sınıra oturuyor ve bütün bantlardan ~0,020-0,025 düz bir terim fazla çıkarılıyor. Kapalıyken negatiflik yok ama parlama rhos'ta kalıyor: değerler Sen2Cor BOA'ya çok yakın (B03 0,0241 vs 0,0223; B04 0,0144 vs 0,0141), NIR 0,0105 (Sen2Cor BOA-B11 0,0036). Parlama kısmen aerosole de yüklenmiş olabilir (AOT 0,14 yaz Marmara için yüksek; doğrulanmadı).
- Bu hâliyle ikisi de SDD modeli için hazır değil.

## Arayüzsüz çalıştırma (12.11.2026, 22:04-22:14): TAMAM, şimdiye kadarki en iyi ACOLITE sonucu
- Ayar: `config/acolite/settings_bandirma_20250722_fixed_arayuzsuz.txt` (`dsf_interface_reflectance=False`, `dsf_residual_glint_correction=True`, `glint_write_rhog_all=True`). Çıktı: `outputs/acolite/20250722_T35TNE_fixed_arayuzsuz/`. Uzak istek yok, hata yok, `data/` değişmedi.
- DSF: AOT_550 0,144, MOD2, B8+B8A (parlamasız ile aynı; parlama düzeltmesi DSF'den sonra uygulanıyor).
- L2W negatif bayrağı %0,7, geçerli L2W su pikseli %99,3.
- rhos medyanı / çıkarılan rhog: 443 0,0323/0,0025 | 492 0,0269/0,0029 | 560 0,0195/0,0034 | 665 0,0101/0,0037 | 704 0,0081 | 740 0,0079 | 783 0,0080 | 833 0,0049 | 865 0,0063/0,0039. 400-900 nm negatif %0 (833'te %0,7).
- Oranlar: B02/B03 1,368 (Sen2Cor BOA-B11 1,348), B03/B04 1,939 (Sen2Cor BOA-B11 2,217).
- Tiled arayüzsüz denemesi (23:00, `config/acolite/settings_bandirma_20250722_tiled_arayuzsuz.txt`): **DURDURULDU.** 23:00:41'de uzak LUT istendi: `ACOLITE-LUT-202110-Reverse/S2A_MSI/ACOLITE-LUT-202110-MOD1-reverse-S2A_MSI-romix+rsky_t-1.nc` (7,3 MB). Bu bantların ilki; takım MOD1 için 13 dosya (94,7 MB), MOD2 için de muhtemelen aynısı (toplam ~189 MB). Bekçi durdurdu, dosya inmedi (yalnızca boş `ACOLITE-LUT-202110-Reverse/S2A_MSI/` klasörü oluştu). Fixed çalıştırmalar bu dosyaları istememişti. Kullanıcı indirmeyi reddetti (bkz. aşağıdaki karar).
- Kuşku: 704-783 nm düz ~0,008 (su bu bantlarda güçlü soğurur, beklenen daha düşük) ve AOT 0,144 parlamayla şişmiş olabilir. Kalan düz terim bant oranlarını etkiler. Doğrulanmadı.

## İlk SDD modeli: SYB bant oranı, Temmuz 2025 Sen2Cor kompoziti (12.11.2026, ~23:40): MODEL BAŞARISIZ
- Yeni indirme yok. Girdi: `outputs/glint_composite_jul2025_100m.tif` (Sen2Cor L2A, 100 m, 11.07-01.08.2025, pikselde G=B11<=0,02 olan en az parlamalı gün), `data/syb_polygons/marmara_syb_4326.geojson`, bülten `temmuz_agustos_2025_arti` sütunu. Betik: `scripts/sdd_ratio_model_jul2025.py`.
- Reflektans: Bx-B11 (aynı piksel, aynı gün). SYB oranı = SYB içi geçerli su piksellerinin ortalama (Bx-B11) değerlerinin oranı (B04-B11 sıfıra yakın, piksel oranları kararsız; piksel oran medyanı CSV'de duyarlılık için).
- Model: ln(SDD) = a + b·ln(oran), her oran için ayrı (2 parametre). Bir-SYB-dışarıda çapraz doğrulama (LOO). Karşılaştırma için boş model: SDD = diğer SYB'lerin geometrik ortalaması.
- **Kullanılan 14 SYB:** MRM02, 03, 04, 05, 06, 08, 09, 10, 14, 17, 18, 19_1, 20, 21.
- **Dışarıda bırakılanlar:** MRM01, MRM11, MRM12, MRM13, MRM15 (güvenilmeyen poligon); MRM16 (yaz 2025 işareti gizli, tahmini ~3,7); ACIK ve MRM22 (açık deniz poligonu, bültende karşılığı yok); MRMDG ve MRMDK (bültende var, poligon dosyasında yok; açık deniz); **MRM07 ve MRM19_2** (ortalama B04-B11 negatif: piksellerin %84 / %54'ü negatif, B11 0,014 / 0,007; basit SWIR çıkarma fazla düzeltiyor, oran tanımsız). MRM07 bültenin en berrak kıyı SYB'lerinden (14,75 m), dışarıda kalması aralığı daraltıyor.
- **Sonuçlar (SDD metre ölçeğinde, LOO):**

| Model | a | b | R² (iç) | R² LOO | RMSE LOO | MAE LOO |
|---|---|---|---|---|---|---|
| Boş model | | | 0 | -0,22 | 2,35 m | 1,74 m |
| ln(B03/B04) | 2,15 | 0,22 | -0,03 | -0,51 | 2,61 m | 2,01 m |
| ln(B02/B03) | 1,93 | 1,25 | 0,22 | -0,18 | 2,32 m | 1,78 m |

- **Yorum:** İki oran da boş modelden anlamlı biçimde iyi değil. B02/B03 ln-ölçekte zayıf bir ilişki gösteriyor (r = 0,57, işaret fiziksel olarak doğru) ama LOO'da boş modelle aynı (2,32'ye karşı 2,35 m). B03/B04 bilgi taşımıyor (r = 0,13). Hatalar (~2,3 m) bültenin kendi belirsizliği (~1-3 m) düzeyinde; bülten değerlerinin çoğu dar bir aralıkta (8,5-14 m), tek düşük değer MRM17 (4,83 m) ve o da yaklaşık 11,6 m tahmin ediliyor (MRM16/17 sınır belirsizliği burada etkili olabilir).
- Çıktılar: `outputs/sdd_ratio_syb_jul2025.csv` (tüm SYB'ler, oranlar, dışarıda bırakma nedeni), `outputs/sdd_ratio_loo_jul2025.csv` (LOO tahminleri), `outputs/sdd_ratio_model_metrics_jul2025.csv`, `outputs/sdd_ratio_loo_jul2025.png` (LOO tahmin ve bülten, SYB etiketli, ±2 m bandı).
- **Sınırlamalar:** (1) Sığ su / dip yansıması maskesi YOK (batimetri kaynağı seçilmedi); kıyı SYB'lerinde dip yansıması oranları bozabilir. (2) Kıyıdan yalnızca 100 m aşındırma var. (3) B11 çıkarma kaba bir parlama düzeltmesi; bulanık ve parlamalı sularda fazla düzeltiyor (MRM07, MRM19_2). (4) Tek mevsim, tek yıl, n = 14; bülten noktası tarihleri bilinmiyor, kompozit günleri pikselden piksele değişiyor. (5) Bülten değerleri grafikten okundu (±0,1-0,3 m).

### Tek değişkenli ek özellikler (aynı 14 SYB, aynı LOO), 12.11.2026: hiçbiri boş modeli geçmiyor
- Betik: `scripts/sdd_single_feature_jul2025.py`. Çıktılar: `outputs/sdd_single_feature_jul2025.csv`, `outputs/sdd_single_feature_jul2025.png`.
- **B05 kompozitte YOK** (kompozit yalnızca B02, B03, B04, B8A, B11 içeriyor). ln(B05), B05/B04, B04+B05 yeni indirme olmadan hesaplanamadı.
- ln(B8A-B11): MRM20'de ortalama ≤ 0 (piksellerin %49'u negatif), aynı 14 SYB'de tanımsız; hesaplanmadı. Diğer SYB'lerde ortalama B8A-B11 de çok küçük (0,0008-0,0048).

| Özellik | r (ln) | R² LOO | RMSE LOO | MAE LOO |
|---|---|---|---|---|
| Boş model | | -0,22 | 2,35 m | 1,74 m |
| ln(B02/B03) (önceki) | 0,57 | -0,18 | 2,32 m | 1,78 m |
| ln(B04) ham | -0,08 | -0,34 | 2,46 m | 1,89 m |
| ln(B8A) ham | -0,06 | -0,42 | 2,54 m | 1,97 m |
| ln(B03/B04) (önceki) | 0,13 | -0,51 | 2,61 m | 2,01 m |
| ln(B04-B11) | -0,16 | -0,62 | 2,71 m | 2,00 m |

- Yorum: kırmızı ve NIR tek başına SYB farklarını açıklamıyor (|r| ≤ 0,16; beklenen işaret negatif, öyle ama çok zayıf). Hâlâ en iyisi B02/B03 ve o da boş modelle aynı.

## Not
- ACOLITE çalışırken başka bir şey indirmemeli (LUT'lar yerel, `ancillary_data=False`, `dem_pressure=False`). İlk çalıştırmanın kaydında beklenmeyen bir indirme görülürse dur ve kullanıcıya sor.
- İzin verilen kaynaklar: github.com/acolite/acolite sürümleri, gcp-public-data-sentinel-2 ve (12.11.2026 onayıyla) raw.githubusercontent.com/acolite/acolite_luts.

---

# Çok mevsimli test (kış, ilkbahar, yaz 2025): ÖN KAYIT (26.11.2026, sonuçlar görülmeden yazıldı)
Amaç: Sentinel-2 bant oranları bülten SYB SDD değerlerini boş modelden anlamlı iyi tahmin ediyor mu? Sonucu zorlamak değil, ölçmek.

## Veri
- Sen2Cor L2A (Planetary Computer), 100 m, EPSG:32635, ızgara mevcut yaz kompozitiyle birebir aynı (`outputs/glint_composite_jul2025_100m.tif`: 2895×1265, sol üst 465900/4576500).
- Pencereler: yaz 11.07-01.08.2025 (mevcut kompozit penceresi), ilkbahar 03-14.05.2025, kış 07-23.01.2025.
- Her pikselde G = B11 ≤ 0,02 olan sahneler arasından G'si en küçük gün. Bantlar B02, B03, B04, B05, B8A, B11. Yaz B05 içermediği için yeniden üretilir (aynı yöntem).
- Su maskesi: SCL = 6, sahne başına 5 piksel (500 m) aşındırma (önceden 1 piksel/100 m), SYB poligonlarıyla kesişim.
- Reflektans: Bx' = Bx − B11 (aynı piksel, aynı gün). SYB değeri: geçerli piksellerin ortalama Bx' değeri; oran = ortalamaların oranı.
- Bülten: `ocak_2025_kare` (kış), `nisan_2025_baklava` (ilkbahar, gerçek tarih Mayıs), `temmuz_agustos_2025_arti` (yaz).

## Hariç tutma (önceden sabit)
- Poligon: MRM01, MRM11, MRM12, MRM13, MRM15. Açık deniz/karşılıksız: ACIK, MRM22, MRMDG, MRMDK.
- `not` sütununa göre gizli/tahmini/eksik 2025 değerleri (SYB-mevsim çifti olarak): kış MRM10 (~5,3 gizli), MRM11 (yok), MRM13 (gizli), MRM20 (yok); ilkbahar MRM03 (gizli ~6,0), MRM17 ("kısmen gizli"); yaz MRM16 (gizli ~3,7). MRM04 notu yalnızca 2014-24 serisini ilgilendirir, 2025 değerleri kullanılır.
- B11 çıkarınca negatif: bir SYB-mevsim çiftinde B02', B03', B04', B05' ortalamalarından biri ≤ 0 ise çift dışarıda (tüm özellikler aynı örneklem üzerinde karşılaştırılsın diye).
- Geçerli piksel oranı < %30 ise çift dışarıda. Oran = (kompozitte geçerli piksel) / (SYB poligonu ∩ üç mevsimin herhangi birinde 500 m aşındırılmış su görülen pikseller). Payda üç mevsimde aynı.

## Model ve doğrulama (önceden sabit)
- Özellikler: ln(B02'/B03'), ln(B04'), ln(B05'), ln(B05'/B04'). Her biri için ln(SDD) = a + b·ln(x), mevsimler havuzlanmış, tek a ve b.
- CV1: bir SYB'yi tüm mevsimleriyle dışarıda bırak. CV2: bir mevsimi tamamen dışarıda bırak.
- Boş model: eğitim kümesindeki SDD'nin aritmetik ortalaması (metre ölçeğinde RMSE'yi en aza indiren sabit; geometrik ortalamadan daha zor geçilir).
- Metrikler, tüm katlardaki dışarıda tahminler havuzlanarak, metre ölçeğinde: R² = 1 − SSE/SST (SST gözlem ortalamasına göre), RMSE, MAE, r (Pearson, tahmin-gözlem).
- **Başarı ölçütü:** en az bir özellik hem CV1 hem CV2'de R² > 0 VE RMSE ≤ 0,85 × boş model RMSE. Güçlü başarı: ek olarak R² ≥ 0,4 (her iki CV'de).
- İterasyon politikası: en fazla 3 iterasyon, yalnızca teknik hata düzeltmesi, her iterasyon `outputs/multiseason/iterasyon_N.csv`.

## Çalıştırma durumu (26.11.2026, ~17:20): DURDURULDU, durma koşulu 4 (hata iki denemede çözülemedi)
- Hazır betikler: `scripts/multiseason_composite.py` (kompozit, kaldığı yerden devam, log `outputs/multiseason/composite_log.txt`), `scripts/multiseason_sdd_model.py` (ön kayıttaki model, CV ve ölçüt; `python scripts/multiseason_sdd_model.py 1`). İkisi de henüz tam çalışmadı. **İterasyon 1 başlamadı, model sonucu yok.**
- Tek sahne testi (ilkbahar, 13.05.2025 35TPF) iki kez zaman aşımına uğradı (600 s ve 900 s). 1. denemede ~11 dk sonra `WarpOperationError: Chunk and warp failed` (SCL 20 m COG okunamadı), 2. deneme bitmedi.
- Teşhis ölçümü: STAC API normal (200, ~4 s), SAS token normal (1,6 s), ama blob deposundan okuma **~6,7 KB/s** (1 MB'lık parça 120 s'de bitmedi). Geçen sefer yaz kompoziti (130 sahne) ~30 dk sürmüştü. Darboğaz yerel bağlantı ya da Azure blob tarafı; kodla ilgili değil.
- Bu hızla üç mevsim (yaklaşık 76 ilkbahar + 130 yaz + kış sahnesi) bitmez. Bağlantı düzelince aynı komutla başlatılmalı:
  `.venv\Scripts\python.exe -u scripts\multiseason_composite.py ilkbahar kis yaz`
  ardından `.venv\Scripts\python.exe scripts\multiseason_sdd_model.py 1`. Ön kayıt (yukarıda) değişmeden geçerli.
- Arama sonucu: ilkbahar penceresinde 76 sahne. Ağ dışı yan etki yok: yalnızca `outputs/multiseason/_ara/test_log.txt` yazıldı.

## Ön kayıt eki: pencere değişikliği (26.11.2026, 17:45; kullanıcı kararı, model sonucu görülmeden)
- Bağlantı değişti, blob okuma hızı ~1,9 MB/s'ye çıktı. Kompozit 17:33'te başladı.
- **İlkbahar:** 03-14.05.2025 penceresinin tamamı kullanıldı (76 sahne, okunamayan 0). Bitti 17:48.
- **Kış:** yalnızca **18-19.01.2025** sahneleri (10 sahne: 18.01 yörünge 107, 35TNE/TPE/TPF/TQE/TQF/36TTK/36TTL; 19.01 yörünge 50, 35TME/TMF/TNF). Kampanya penceresi 07-23.01. Not: 18.01'de 35TNE, 19.01'de 35TNF karelerinin ~%93'ü veri dışı. Orta-batı Marmara (35TNE/35TNF) kışta zayıf kapsanabilir.
- **Yaz:** yeniden okunmayacak. Mevcut kompozit (`outputs/glint_composite_jul2025_100m.tif`, 11.07-01.08.2025, aynı ızgara, B05 yok) kullanılacak. Bu kompozit 100 m kıyı aşındırmasıyla üretildi; 500 m tampon, geçerli su alanını 4 piksel daha aşındırarak yaklaşık uygulanacak (sahne başına bulut kenarı tamponu yazda 100 m kalıyor, ilkbahar ve kışta 500 m). Yaz B05'i için ek okuma kararı kullanıcıda.
- Bütçe: toplam yeni okuma ≤ 1,5 GB (kullanıcı). Ölçütler ve diğer kurallar değişmedi.
- Okunan veri (ağ kartı sayacı, bağlantı değiştikten sonra, sistemin diğer trafiği dahil, üst sınır): ilkbahar sonunda 1209 MB; sahne başına ~15,4 MB (61. ve 76. sahne arası ölçüm). Önceki yavaş bağlantıdaki testler birkaç MB.

## Ön kayıt eki 2: yaz B05 (26.11.2026, ~17:55; kullanıcı kararı, model sonucu görülmeden)
- Yaz B05 yalnızca **20 ve 22 Temmuz 2025** sahnelerinden (B05+B11) okunur (`scripts/multiseason_yaz_b05.py`). Bu günler yaz kompozitinde seçilen piksellerin ~%84'ü. Her pikselde, kompozitin o pikseli seçtiği günün sahnelerinden B11'i kompozit G'siyle eşleşen (|fark| < 5e-5) sahnenin B05'i alınır. Seçilen piksellerin ~%32'si aynı gün iki yörüngeden görüldüğü için bu eşleştirme gerekli.
- Yazda B05 özellikleri (ln(B05), ln(B05/B04)) yalnızca B05'i olan piksellerden hesaplanır; ln(B05/B04)'teki B04 de aynı piksel kümesinden. ln(B02/B03) ve ln(B04) tüm geçerli piksellerden. Kış ve ilkbaharda iki küme aynı.
- Ortak örneklem korunur: bir çift ancak hem tüm geçerli piksel oranı hem B05'li piksel oranı ≥ %30 ise ve B02', B03', B04', B05' (ve B05 alt kümesindeki B04') ortalamaları > 0 ise dahil.

## SONUÇ: Çok mevsimli test, iterasyon 1 (26.11.2026, 18:00). ÖLÇÜT SAĞLANMADI
- **Tek iterasyon yapıldı.** Sonuç sonrası teknik hata aranırken bulunmadı: ofset dönüşümü tutarlı, ızgaralar hizalı, yaz B05 eşleşmesi %100, hariç tutmalar ön kayda uygun. İkinci iterasyona gerekçe yok. Çoklu karşılaştırma: 1 iterasyon × 4 özellik × 2 CV. Tek özelliğin bir CV'de iyi çıkması, 4 özelliğin denendiği düşünülerek yorumlanmalı.
- **Örneklem:** 35 SYB-mevsim çifti, 17 SYB (kış 9, ilkbahar 14, yaz 12).
  - Dahil: MRM02, 03, 04, 05, 06, 07, 08, 09, 10, 14, 16, 17, 18, 19_1, 19_2, 20, 21 (her biri en az bir mevsimde).
  - Hariç tutma nedenleri (çift sayısı):
    - güvenilmeyen poligon 15
    - açık deniz 12
    - gizli/tahmini bülten değeri 5 (kış MRM10, MRM20; ilkbahar MRM03, MRM17; yaz MRM16; MRM11 ve MRM13 zaten poligon nedeniyle dışarıda)
    - geçerli piksel < %30: 9
      - Kış MRM03, 04, 05, 06, 08, 09: 18-19 Ocak'ta 35TNE/35TNF kareleri görüntü dışında, orta-batı Marmara kapsanmadı.
      - İlkbahar MRM04.
      - Yaz MRM09 ve MRM10: kuzey kıyıda parlama.
    - yazda B05'li piksel < %30: 1 (MRM19_2)
    - B11 çıkarınca negatif: 1 (yaz MRM07)
  - Tablo: `outputs/multiseason/syb_mevsim_gecerli_piksel.csv`.
- **Sonuçlar** (`outputs/multiseason/iterasyon_1.csv`, grafik `sacilim_iterasyon_1.png`, dışarıda tahminler `oof_tahminler_iterasyon_1.csv`):

| Özellik | CV1 (SYB dışarıda) R² | RMSE (boş) | RMSE oranı | r | CV2 (mevsim dışarıda) R² | RMSE (boş) | RMSE oranı | r | Ölçüt |
|---|---|---|---|---|---|---|---|---|---|
| ln(B02/B03) | **0,53** | 1,93 (2,88) m | 0,67 | 0,73 | **−0,06** | 2,91 (3,89) m | 0,75 | 0,27 | hayır (CV2 R² < 0) |
| ln(B04) | −0,07 | 2,92 m | 1,02 | 0,01 | −1,49 | 4,45 m | 1,14 | −0,56 | hayır |
| ln(B05) | −0,12 | 2,98 m | 1,04 | −0,33 | −1,17 | 4,15 m | 1,07 | −0,71 | hayır |
| ln(B05/B04) | −0,08 | 2,93 m | 1,02 | −0,37 | −2,36 | 5,17 m | 1,33 | −0,47 | hayır |

- **Ölçüt:** sağlanmadı. ln(B02/B03), CV1'de güçlü başarı eşiğini geçiyor (R² 0,53 ≥ 0,4; RMSE boş modelden %33 düşük). CV2'de RMSE boş modelden %25 düşük, ama R² −0,06 (> 0 koşulu sağlanmıyor). Kırmızı ve kırmızı kenar özellikleri hiçbir CV'de bilgi taşımıyor.
- **Betimsel** (test değil, ölçütü etkilemez):
  - ln(B02/B03), CV2'de yazı ciddi düşük tahmin ediyor (yaz RMSE 4,38 m, sapma −3,88 m), kış ve ilkbaharda iyi (RMSE 1,28 / 1,90 m). Kış+ilkbahardaki SDD aralığı dar (3-7,9 m), yaz değerleri (8,5-14 m) eğitim aralığının dışında kalıyor; model dışdeğerlemede eğimi yetersiz.
  - Mevsim ortalamaları: B02/B03 kış 1,09, ilkbahar 1,22, yaz 1,46; SDD sırasıyla 5,7, 6,0, 10,8. Sıralama tutarlı, ama mevsimler arası farkın ne kadarının su, ne kadarının güneş açısı ve atmosfer olduğu bu tasarımla ayrılamaz.
  - Mevsim içi r(ln): kış 0,74 (n=9), yaz 0,58 (n=12), ilkbahar 0,17 (n=14).
- **Sınırlamalar:**
  - n küçük (35 çift, 17 SYB, mevsim başına 9-14). CV2'de yalnızca 3 kat var.
  - Bülten SYB değerlerinin kendi belirsizliği ~1-3 m ve grafik okuma hatası ±0,1-0,3 m; CV1'deki 1,9 m RMSE bu belirsizlikle aynı düzeyde.
  - Batimetri yok, sığ su için yalnızca 500 m kıyı tamponu var (yazda yaklaşık uygulandı, bulut kenarı tamponu yazda 100 m).
  - B11 çıkarma kaba bir parlama düzeltmesi.
  - Kış yalnızca 18-19 Ocak, orta-batı kapsanmadı.
  - Yaz B05 yalnızca 20/22 Temmuz piksellerinden (~%84).
  - Bülten örnekleme günleri bilinmiyor.
  - SYB poligonlarının %78'i istasyonlarla doğru eşleşiyor.
- **Okunan veri:** bağlantı değiştikten sonra toplam ~1476 MB (ağ kartı sayacı, sistem trafiği dahil, üst sınır): ilkbahar ~1170, kış ~145, yaz B05+B11 ~123 MB, geri kalan STAC metadata.

## POST-HOC, KEŞİF AMAÇLI: ln(B02/B03), her mevsim ayrı, bir SYB dışarıda (26.11.2026; ön kayıtta yoktu)
- Kullanıcı isteğiyle, iterasyon 1 sonuçları görüldükten sonra yapıldı. Ölçüt kararını değiştirmez, kanıt olarak sunulmamalı. Yeni veri yok, yeni özellik yok, iterasyon 1'in dahil çiftleri kullanıldı. Boş model: aynı mevsimin eğitim SYB ortalaması.
- Betik `scripts/multiseason_posthoc_mevsim_ici.py`. Çıktılar `outputs/multiseason/posthoc_mevsim_ici_B02B03.csv`, `..._tahmin.csv` ve `.png`.

| Mevsim | n SYB | SDD aralığı | r(ln), tüm veri | LOO R² | LOO RMSE (boş) | LOO r | Ön kayıt eşiği |
|---|---|---|---|---|---|---|---|
| Kış (18-19 Ocak) | 9 | 3,00-6,64 m | 0,74 | −0,38 | 1,24 (1,18) m | 0,14 | tutmuyor |
| İlkbahar (3-14 Mayıs) | 14 | 4,00-7,85 m | 0,17 | −0,68 | 1,28 (1,06) m | −0,82 | tutmuyor |
| Yaz (11.07-01.08) | 12 | 4,83-14,00 m | 0,58 | −0,26 | 2,56 (2,49) m | 0,16 | tutmuyor |

- Hiçbir mevsimde tek başına boş modelden iyi değil.
  - **Kış:** Tüm veride görülen r = 0,74 neredeyse tamamen tek noktaya, MRM16'ya (3,0 m, en düşük oran) dayanıyor. MRM16 dışarıda bırakılınca 5,7 m tahmin ediliyor.
  - **Yaz:** MRM17 (4,83 m) 10,3 m tahmin ediliyor ve hatayı o belirliyor. MRM16/17 sınırı zaten belirsiz.
  - **İlkbahar:** SDD aralığı çok dar (ss 1,0 m, bülten belirsizliğinin altında), sinyal yok.
- Yorum: Havuzlanmış CV1'deki R² 0,53 büyük ölçüde mevsimler arası farktan geliyor (yaz SDD ve B02/B03 birlikte yüksek). Mevsim içi SYB'ler arası ayrım bu veriyle gösterilemiyor. n çok küçük (9-14), mevsim içi SDD yayılımı (ss 1,0-2,4 m) bülten belirsizliğiyle (1-3 m) aynı düzeyde.

---

# SON TEST: Kalibrasyonsuz fiziksel Secchi (QAA v6 + Lee ve ark. 2015). ÖN KAYIT (26.11.2026, sonuç görülmeden)
- Veri: `outputs/multiseason/composite_{kis,ilkbahar,yaz}_100m.tif`. Yeni okuma yok. Bantlar B02 (490), B03 (560), B04 (665), B05 (705). Reflektans ρ = Bx − B11.
- Rrs = ρ/π. rrs = Rrs/(0,52 + 1,7·Rrs). u = (−g0 + √(g0² + 4·g1·rrs))/(2·g1), g0 = 0,089, g1 = 0,1245.
- **Uyarlama 1 (443 yok):** QAA v6'da rrs(443) geçen her yerde rrs(490) kullanılır. 560 dalında χ = log10[(rrs443 + rrs490)/(rrs560 + 5·rrs670/rrs490·rrs670)] ifadesindeki rrs443 + rrs490 yerine 2·rrs490 yazılır. 670 dalında a(670) = aw + 0,39·(Rrs670/(Rrs443 + Rrs490))^1,14 ifadesinde payda 2·Rrs490 olur. η = 2·(1 − 1,2·exp(−0,9·rrs443/rrs555)) ifadesinde rrs490/rrs560 kullanılır.
- **Uyarlama 2 (bant eşleştirme):** 555 → B03 (560), 670 → B04 (665). Referans bant QAA v6 kuralıyla seçilir: Rrs(665) < 0,0015 ise λ0 = 560, değilse λ0 = 665. a(λ0): 560 için aw(560) + 10^(−1,146 − 1,366χ − 0,469χ²). bbp(λ0) = u·a/(1 − u) − bbw. bbp(λ) = bbp(λ0)·(λ0/λ)^η. a(λ) = (1 − u)·(bbw + bbp)/u.
- Su sabitleri (literatürden, bültene göre ayarlanmadı):
  - aw (m⁻¹, Pope & Fry 1997): 490: 0,0150; 560: 0,0619; 665: 0,4290; 705: 0,70 (700 ve 710 nm arasından yaklaşık, belirsiz).
  - bbw = 0,0038·(400/λ)^4,32 (Morel 1974, QAA'daki biçim).
- Kd (Lee ve ark. 2013): Kd = (1 + 0,005·θs)·a + (1 − 0,265·bbw/bb)·4,259·(1 − 0,52·exp(−10,8·a))·bb.
  - **Uyarlama 3 (θs):** Kompozitte güneş açısı yok. θs, pikselin kompozit günü ve enleminden, saat 09:00 UTC (Marmara'da Sentinel-2 geçişi ~08:45-09:10 UTC) için standart güneş konumu formülüyle hesaplanır. Veri okunmaz.
- Secchi (Lee ve ark. 2015): Kd_min = B02-B05 arasındaki en küçük Kd ("en şeffaf pencere"). Rrs_tr = o bandın Rrs'i (su üstü, sr⁻¹). Zsd = 1/(2,5·Kd_min)·ln(|0,14 − Rrs_tr|/0,013).
  - **Uyarlama 4:** Orijinal 443-665 nm aralığı burada 490-705 nm. Yazda B05'i olmayan piksellerde yalnız B02-B04 kullanılır.
- Geçersiz piksel: B02', B03' ya da B04' ≤ 0 olan, ya da QAA'da u, a veya bb pozitif/sonlu çıkmayan pikseller dışarıda kalır. SYB değeri: geçerli piksellerdeki Zsd'nin medyanı. Piksel kümesi iterasyon 1'deki gibi (SYB ∩ üç mevsimde su görülen ∩ kompozitte geçerli).
- Karşılaştırma: iterasyon 1'deki aynı 35 SYB-mevsim çifti (aynı dahil/hariç). Hiçbir parametre bültene göre ayarlanmaz.
- Raporlanacaklar: tüm veride ve mevsim başına Spearman ρ ve p, Pearson r, ortalama sapma, RMSE, MAE; boş model (bülten ortalaması, tüm veride ve mevsim içinde) RMSE'siyle karşılaştırma; saçılım grafiği.
- **Ölçüt:** tüm veride Spearman ρ > 0 ve p < 0,05 → "fiziksel model bültenle tutarlı sıralama veriyor". Bias ve RMSE ek bilgi. Tek iterasyon; yalnızca kod hatası düzeltilir ve yazılır.

## SON TEST SONUCU (26.11.2026): ÖLÇÜT SAĞLANMADI
- Tek iterasyon. Kod `scripts/fiziksel_secchi_qaa.py`. Çıktılar `outputs/multiseason/fiziksel/`: `fiziksel_sonuc.csv`, `fiziksel_syb_zsd.csv`, `fiziksel_sacilim.png`, `zsd_{kis,ilkbahar,yaz}_100m.tif` (Zsd ve Kd_min).
- Kod denetimi: formüller (QAA v6, Lee 2013 Kd, Lee 2015 Zsd) yayımlanmış biçimleriyle karşılaştırıldı. Birim testi makul: berrak su ρ = (0,020; 0,015; 0,004) → 7,4 m; bulanık su → 2,4 m. θs kışta ~64°, yazda ~26°. Kod hatası bulunmadı, düzeltme yapılmadı.
- Örneklem: iterasyon 1'deki 35 SYB-mevsim çifti. Zsd geçerli piksel oranı çiftlerin çoğunda %83-100.

| Küme | n | Spearman ρ (p) | Pearson r (p) | Bias | RMSE | MAE | Boş model RMSE |
|---|---|---|---|---|---|---|---|
| Tüm veri | 35 | −0,04 (0,84) | −0,16 (0,36) | −4,39 m | 5,67 m | 4,60 m | 2,82 m |
| Kış | 9 | 0,15 (0,70) | 0,20 (0,60) | −3,64 m | 3,93 m | 3,64 m | 1,05 m |
| İlkbahar | 14 | 0,34 (0,23) | 0,37 (0,20) | −1,43 m | 2,33 m | 1,95 m | 0,98 m |
| Yaz | 12 | 0,00 (1,00) | 0,00 (1,00) | −8,39 m | 8,70 m | 8,39 m | 2,28 m |

- **Ölçüt** (tüm veride ρ > 0 ve p < 0,05): sağlanmadı. Fiziksel model bültenle tutarlı bir sıralama vermiyor ve büyük, sistematik biçimde düşük tahmin ediyor. Ortalama Zsd 3,2 m, bülten ortalaması 7,6 m. En kötü durum yaz: 2,4 m'ye karşı 10,8 m.
- Betimsel tanı (sonuçtan sonra, ölçütü etkilemez):
  - Yazda Kd_min ~0,35 m⁻¹ (bülten SDD ~11 m için beklenen ~0,1). Pikselin ~%74'ünde Rrs(665) ≥ 0,0015 olduğu için 665 referans dalı seçiliyor. Berrak suda kırmızıda kalan ~0,0015 sr⁻¹'lik artık (B11 çıkarmasıyla giderilemeyen gökyüzü/parlama/atmosfer) yüksek bbp olarak yorumlanıyor, Kd büyüyor.
  - SYB içinde Zsd iki tepeli (ör. MRM05 ilkbahar çeyrekler 3,3-6,8 m). Nedeni QAA v6'nın 560/665 referans bandı geçişindeki süreksizlik.
  - Kışta θs ~64° ve Zsd 1,2-2,1 m: düşük güneşte Sen2Cor artıkları daha büyük.
  - Yorum: Sorun büyük olasılıkla atmosfer ve parlama düzeltmesinin mutlak doğruluğu. Fiziksel model, bant oranı modellerinden farklı olarak mutlak Rrs ister.
- **Sınırlamalar:**
  - 443 nm yok, uyarlama 1-4 (ön kayıtta).
  - Sen2Cor BOA su yüzeyi yansımasını çıkarmaz; B11 çıkarma kaba bir düzeltme.
  - θs saat 09:00 UTC varsayımıyla hesaplandı.
  - aw(705) yaklaşık bir değer (705 nm hiç en şeffaf bant olmadı, etkisi yok).
  - n = 35 ve çiftler bağımsız değil: aynı SYB üç mevsimde tekrar ediyor, bu yüzden p değerleri iyimser.
  - Bülten belirsizliği 1-3 m.
