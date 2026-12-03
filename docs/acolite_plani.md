# ACOLITE kullanım planı (henüz kurulmadı)

Durum: 11.11.2026 tarihli plan. Kaynaklar sonda. "Teyit et" ile işaretli maddeler kurulumdan sonra kılavuzdan (acolite_manual_*.pdf) doğrulanmalı.

## Neden ACOLITE
- Sen2Cor (L2A) parlamayı düzeltmiyor. Temmuz 2025 Bandırma testinde B11 parlama tahmini günden güne 0,008 ile 0,039 arasında değişti. Basit SWIR çıkarma, yoğun parlamalı günlerde kırmızı bantta pikselin %27-36'sını negatife düşürdü.
- ACOLITE'in DSF (dark spectrum fitting) yöntemi suya özel aerosol düzeltmesi yapıyor. SWIR'e dayalı artık parlama düzeltmesi (`dsf_residual_glint_correction`) ve hava-su arayüz yansıması düzeltmesi (`dsf_interface_reflectance`) içeriyor.
- Çıktısı su yansıması (`rhow_*`) ve Rrs. SDD modelini bu değerler üzerine kuracağız.

## Girdi
- **Sentinel-2 L1C** gerekiyor (L2A değil). ACOLITE L1C'yi `.SAFE` klasörü ya da `.zip` olarak okuyor. Kullanıcı kılavuzundaki örnek zip, forumdaki örnekler SAFE klasörü. Son sürüm Sentinel-2 zarr formatını da okuyor.
- Karo başına SAFE yaklaşık 800 MB (TCI hariç ~670 MB). B01-B12'nin hepsi gerekli, çünkü DSF bütün bantları kullanıyor.

## L1C nereden indirilir (hesapsız)
| Kaynak | Hesap | Durum |
|---|---|---|
| **Google Cloud `gcp-public-data-sentinel-2`** (`tiles/35/T/NE/...SAFE/`) | **Gerekmiyor**, anonim HTTPS çalışıyor | 11.11.2026'da test edildi: `S2A_MSIL1C_20250722T090411_N0511_R007_T35TNE_...SAFE` 66 dosya, 803 MB, anonim listelendi. Yönerge: SAFE'i dosya dosya `https://storage.googleapis.com/gcp-public-data-sentinel-2/<yol>` adresinden indir. |
| AWS `sentinel-s2-l1c` (Earth Search L1C bunu gösteriyor) | **Requester pays**: AWS hesabı gerekiyor, ücretli | Proje kuralına uymuyor, kullanılmayacak |
| Planetary Computer | — | Yalnızca L2A var, L1C yok |
| Copernicus Data Space (CDSE) | Ücretsiz hesap | Yalnızca yedek (CLAUDE.md kararı) |

Not: Google kovasındaki SAFE'lerde boş klasörler (`AUX_DATA`, `HTML`, `rep_info`) yerine `*_$folder$` işaret dosyaları var. İndirince bu klasörleri boş olarak oluşturmak gerekebilir (Sen2Cor'da bilinen sorun; ACOLITE'te ilk testte bakılacak).

## Windows'ta kurulum (iki seçenek)
**A. Hazır ikili paket (önerilen, en kolay)**
1. https://github.com/acolite/acolite/releases → son sürüm `20260421.0` → `acolite_py_win_20260421.0.tar.gz` (299 MB) ve `acolite_manual_20260421.0.pdf`.
2. Örneğin `C:\acolite\` klasörüne aç (7-Zip veya `tar -xzf`).
3. GUI: `acolite.exe` çift tıkla. Toplu iş için komut satırı: `acolite.exe --cli --settings=C:\...\settings_marmara.txt` (teyit et).
4. İlk çalıştırmada LUT (arama tablosu) dosyalarını kendisi indiriyor (internet gerekli, hesapsız).

**B. Kaynak koddan (conda / micromamba)**
1. Miniforge veya micromamba kur. Proje `.venv`'ine KARIŞTIRMA: GDAL + JP2 desteği pip ile Windows'ta sorunlu, ayrı conda ortamı daha temiz.
2. `git clone --depth 1 https://github.com/acolite/acolite C:\acolite_src`
3. `micromamba create --file environment.yml` (paketler: gdal, libgdal-jp2openjpeg, libgdal-netcdf, netcdf4, pyhdf, pyresample, cartopy, scikit-image, pyproj, zarr ...)
4. `python launch_acolite.py --cli --settings=settings_marmara.txt` (teyit et)

Öneri: İlk test için A. Sürüm ve ayarları kayıt altında tutmak için ayar dosyası projede `config/acolite/` altına konacak.

## Hesap gerekir mi?
- ACOLITE'in kendisi ve LUT dosyaları: **hayır**.
- Copernicus DEM (basınç için, `dem_pressure=True`): AWS'den, **hesapsız**.
- Yardımcı veri (ozon, su buharı, basınç, rüzgar; NASA OBPG): **EarthData hesabı gerekiyor** (ücretsiz). Hesap yoksa `ancillary_data=False` yap; ACOLITE varsayılan değerleri kullanır (`uoz_default`, `uwv_default`, `pressure_default`, `wind_default`). Deniz seviyesinde Marmara için basınç ve ozon etkisi küçük. Rüzgar, parlama ve arayüz yansıması için önemli. Karar: ilk testte hesapsız, fark büyükse ücretsiz EarthData hesabı ayrıca tartışılacak.
- SRTM DEM / ASTER GED: EarthData gerekiyor ama bize gerekmiyor.

## Taslak ayar dosyası (settings_marmara.txt)
```
inputfile=D:\s2_l1c\S2A_MSIL1C_20250722T090411_N0511_R007_T35TNE_20250722T095837.SAFE
output=C:\Users\yasin\Desktop\tubitak_marmara\outputs\acolite\20250722_T35TNE
limit=40.33,27.85,40.60,28.21          # G,B,K,D sırası (S,W,N,E) - Bandırma test kutusu
s2_target_res=20
aerosol_correction=dark_spectrum
dsf_aot_estimate=fixed                 # geliştirici: parlama düzeltmesi fixed ile daha iyi; tiled ile karşılaştır
dsf_interface_reflectance=True
dsf_residual_glint_correction=True
glint_mask_rhos_threshold=0.05
ancillary_data=False
dem_pressure=False
l2w_parameters=Rrs_*,rhow_*
l2w_mask_threshold=0.05
l2w_export_geotiff=True
l1r_export_geotiff=False
l2r_export_geotiff=False
rgb_rhot=True
rgb_rhow=True
```

## İş adımları
1. Kurulum (A seçeneği) ve kılavuzdan CLI sözdizimini teyit et.
2. Tek SAFE indir: 22.07.2025 T35TNE (yaklaşık 700 MB, TCI hariç). İndirme betiği Google kovasından dosya dosya çeker, boş klasörleri oluşturur.
3. Bandırma kutusunda ACOLITE çalıştır: `fixed` ve `tiled` AOT, parlama düzeltmesi açık ve kapalı.
4. Karşılaştırma: Sen2Cor L2A (bu projedeki okumalar) ile ACOLITE `rhow`. Ölçütler: B04 ve B8A medyanı, negatif piksel oranı, dedektör dikişleri, aynı yörüngede 20/22/25 Temmuz arası tutarlılık (su 5 günde değişmemeli).
5. Sonuç iyiyse ölçek büyüt: önce temmuz penceresinin en az parlamalı günleri, sonra ocak ve mayıs. Disk: kampanya başına 10 karo × 3-5 gün × 0,7 GB ≈ 20-35 GB. SAFE'i işledikten sonra sil, yalnızca `limit` ile kırpılmış L2W GeoTIFF'leri sakla.
6. C2RCC (SNAP) ve Polymer karşılaştırması ayrı adım (CLAUDE.md planı).

## Kaynaklar
- https://github.com/acolite/acolite (README: kurulum, environment.yml, EarthData)
- https://github.com/acolite/acolite/releases (20260421.0)
- https://acolite.readthedocs.io/en/latest/user_guide.html (ayarlar: limit, dsf_*, glint, l2w, GeoTIFF)
- https://odnature.naturalsciences.be/remsem/acolite-forum/viewtopic.php?p=391 (DSF parlama düzeltmesi, fixed AOT önerisi)
- https://registry.opendata.aws/sentinel-2/ (AWS L1C requester pays)
- https://cloud.google.com/storage/docs/public-datasets/sentinel-2 (Google kamu kovası)
