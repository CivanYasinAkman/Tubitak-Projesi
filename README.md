# Sentinel-2 ile Marmara Denizi Işık Geçirgenliği (Secchi Derinliği) Haritalama

TÜBİTAK 2209-A üniversite öğrencileri araştırma projesi.

## Amaç

1. **Faz 1:** Marmara Denizi'nin tamamında Secchi disk derinliğini (SDD) ve ışık zayıflamasını Sentinel-2 görüntülerinden haritalamak. Kalibrasyon ve doğrulama, Çevre, Şehircilik ve İklim Değişikliği Bakanlığı DEN-İZ deniz kalitesi bültenlerindeki **SYB (Su Yönetim Birimi) ortalamalarıyla** yapılır. Yöntem daha sonra deniz başına katsayı ayarlanarak Karadeniz ve Ege'ye genelleştirilecek (Akdeniz ve göller kapsam dışı).
2. **Faz 2:** Faz 1'in ışık haritalarıyla askıda makroalg (deniz yosunu) yetiştiriciliği için uygunluk analizi (ışık, derinlik, kıyı kısıtları, literatürden tür eşikleri).

Temel kararlar:
- Doğrulama yalnızca **SYB ortalaması düzeyinde** yapılır: uydu SDD'si SYB poligonu içinde ortalanır ve bültenin SYB ortalamasıyla karşılaştırılır. Piksel ya da istasyon düzeyinde doğruluk iddia edilmez.
- Az parametreli, fiziksel temelli model (ln(SDD) ile bant oranları, 2-3 parametre). Bir SYB'yi dışarıda bırakan çapraz doğrulama zorunlu.
- Veri hesapsız indirilir: Microsoft Planetary Computer (Sentinel-2 L2A) ve AWS Earth Search / Google Cloud (L1C).
- Her testin başarı ölçütü sonuç görülmeden önce yazılır (ön kayıt, bkz. `docs/durum_ozeti.md`).

## Pilot sonuçların dürüst özeti (Kasım 2026)

Pilot çalışma 2025 yılının üç Marmara kampanyasıyla (kış 18-19 Ocak, ilkbahar 3-14 Mayıs, yaz 11 Temmuz-1 Ağustos) ve Sen2Cor L2A verisiyle yapıldı. **Önceden belirlenen başarı ölçütlerinin hiçbiri sağlanmadı.**

| Test | Örneklem | Sonuç | Ölçüt |
|---|---|---|---|
| Tek mevsim bant oranı, Temmuz 2025 | 14 SYB | En iyi ln(B02/B03): LOO RMSE 2,32 m, boş model 2,35 m | Boş modelden iyi değil |
| Çok mevsimli bant oranı (ön kayıtlı) | 35 SYB-mevsim çifti, 17 SYB | ln(B02/B03): SYB dışarıda R² 0,53 (RMSE 1,93 m, boş model 2,88 m); mevsim dışarıda R² −0,06 | **Sağlanmadı** (mevsim dışarıda R² > 0 değil) |
| Mevsim içi ln(B02/B03) (sonradan, keşif amaçlı) | 9-14 SYB / mevsim | Hiçbir mevsimde boş modelden iyi değil | Kanıt olarak sunulmaz |
| Kalibrasyonsuz fiziksel model (QAA v6 + Lee 2015, ön kayıtlı) | 35 çift | Spearman ρ −0,04 (p 0,84); ortalama 3,2 m tahmin, bülten 7,6 m | **Sağlanmadı** |

Yorum:
- Çok mevsimli modeldeki R² 0,53 büyük ölçüde **mevsimler arası** farktan geliyor (yazın hem SDD hem B02/B03 yüksek). Aynı mevsim içinde SYB'ler arasındaki farklar bu veriyle gösterilemedi. Mevsimler arası farkın ne kadarının suya, ne kadarının güneş açısı ve atmosfere ait olduğu bu tasarımla ayrılamıyor.
- Ana darboğaz **atmosfer ve güneş parlaması düzeltmesi**. Sen2Cor L2A su yüzeyi yansımasını ve parlamayı düzeltmiyor (berrak suda B8A medyanı ~0,011, beklenen 0,001-0,003). Kaba bir B11 çıkarmasıyla düzeltmeye çalışıldı. Fiziksel model mutlak Rrs istediği için kırmızıda kalan küçük artık bile Kd'yi büyütüp SDD'yi sistematik olarak düşük tahmin ettiriyor.
- ACOLITE (DSF) tek sahnede (22.07.2025, Bandırma) denendi: varsayılan ayarlarla denizin %67'si negatif yansıma verdi. Arayüz yansıması kapatılınca negatiflik kalktı ama sonuç henüz doğrulanmadı (kırmızı kenarda düz ~0,008 artık, AOT 0,144 şüpheli). ACOLITE, C2RCC ve Polymer karşılaştırması sıradaki iş.
- Örneklem küçük (35 çift, mevsim başına 9-14 SYB) ve mevsim içi SDD yayılımı (standart sapma 1,0-2,4 m) bültenin kendi belirsizliğiyle (~1-3 m) aynı düzeyde.

Diğer sınırlar: batimetri/sığ su maskesi henüz yok (yalnızca 500 m kıyı tamponu); kışta yalnızca 18-19 Ocak sahneleri kullanılabildi ve orta-batı Marmara kapsanamadı; bülten örnekleme günleri bilinmiyor; bülten değerleri grafiklerden okundu (±0,1-0,3 m); SYB poligonları bülten haritasından georeferanslandı (2017 istasyonlarının %78'i doğru SYB'ye düşüyor). Ayrıntılar ve tüm sayılar: `docs/durum_ozeti.md`.

## Klasör yapısı

```
config/acolite/         ACOLITE ayar dosyaları (Bandırma testi, 22.07.2025, farklı DSF seçenekleri)
data/
  bulten_sdd/           Bülten SDD değerleri, grafiklerden sayısallaştırıldı
                        (Marmara 23 SYB, Karadeniz 22 SYB, Ege 28 SYB)
  syb_polygons/         Marmara SYB poligonları (EPSG:3857 .gpkg ve EPSG:4326 .geojson)
  georef/               Poligonların üretim kaydı: kaynak harita (Şekil 3.1), yer kontrol noktaları,
                        piksel koordinatlı poligonlar
  validation/           2018 bülteni Ek-1 istasyon koordinatları (poligon doğrulaması için)
docs/
  durum_ozeti.md        Tüm testlerin ön kayıtları, sonuçları ve sınırları (ana kayıt)
  acolite_plani.md      ACOLITE kurulum ve test planı
scripts/                Analiz betikleri (aşağıda)
outputs/                Sonuç tabloları (.csv), grafikler (.png) ve kayıtlar (.txt)
requirements.txt        Python paketleri
```

### Veri uyarıları
- SDD değerleri bülten grafiklerinden (Şekil 4.6 Marmara, Şekil 4.4 Karadeniz/Ege) eksen kalibrasyonuyla okundu ve bülten metnindeki aralıklarla kontrol edildi. Tek tek değerlerde ±0,1-0,3 m okuma hatası olabilir.
- Başka işaretlerin altında kalan değerler tahmindir ve CSV'lerin `not` sütununda işaretlidir. Bunlar kalibrasyonda dışarıda bırakılır.
- `nisan_2025` ve `temmuz_agustos_2025` sütun adları bülten grafiğinin etiketidir. 2025 Marmara kampanyalarının gerçek tarihleri: kış 07-23.01, ilkbahar 03-14.05, yaz 16-27.07.
- MRM01, MRM11, MRM12, MRM13, MRM15 poligonları istasyonlarla uyuşmadığı için kalibrasyonda kullanılmaz.

## Kurulum

Windows, Python 3.13 ile denendi. 16 GB RAM yeterli (okumalar dask ile parça parça yapılıyor).

```bash
git clone https://github.com/CivanYasinAkman/Tubitak-Projesi.git
cd Tubitak-Projesi
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Sentinel-2 L2A verisi için hesap gerekmez (Planetary Computer anonim imzalı adres verir). Betikler veriyi indirmeden, bulut üzerindeki COG dosyalarından yalnızca gereken kutuyu okur. Bu yüzden internet hızı önemlidir: üç mevsimlik kompozit yaklaşık 1,5 GB okuma demektir.

ACOLITE ayrı kurulur (proje ortamına değil): Windows paketi `C:\tools\acolite\` altına açılır, LUT dosyaları `acolite/acolite_luts` deposundan indirilir. Betiklerdeki yollar buna göre sabittir, başka makinede düzenlenmelidir.

## Betikler ve çalışma sırası

Betikler proje kökünden çalıştırılır, örneğin `python scripts/search_scenes_2025.py`. Yollar betiğin konumuna göre hesaplanır.

**1. Sahne arama ve okuma testleri**

| Betik | Ne yapar | Çıktı |
|---|---|---|
| `search_scenes_2025.py` | 2025'in üç kampanya penceresi (±5 gün) için Marmara kutusundaki Sentinel-2 L2A sahnelerini listeler. İndirme yok. | `outputs/scene_search_2025.csv` |
| `read_test_bandirma.py` | Tek tarih, küçük kutu (Bandırma, 22.07.2025, 20 m) okuma testi: reflektans dönüşümü ve SCL su maskesi. | `outputs/test_bandirma_20250722.png` |
| `glint_test_bandirma.py` | Aynı kutuda 20/22/25 Temmuz için güneş parlaması tanısı ve B11 (SWIR) çıkarma denemesi. | `outputs/glint_test_bandirma_202507.*` |

**2. Tek mevsim (Temmuz 2025) kompozit ve ilk model**

| Betik | Ne yapar | Çıktı |
|---|---|---|
| `glint_flag_composite_jul2025.py` | 11.07-01.08.2025, 100 m, her pikselde parlaması en düşük günü seçen kompozit (B11 ≤ 0,02). | `outputs/glint_composite_jul2025_100m.tif` (depoda yok), sahne ve SYB kapsama tabloları |
| `sdd_ratio_model_jul2025.py` | SYB ortalamalarıyla ln(SDD) ~ ln(B02/B03) ve ln(B03/B04), bir-SYB-dışarıda doğrulama. | `outputs/sdd_ratio_*` |
| `sdd_single_feature_jul2025.py` | Aynı SYB'lerle tek değişkenli ek özellikler (kırmızı, NIR). | `outputs/sdd_single_feature_jul2025.*` |

**3. Çok mevsimli test (ön kayıtlı)**

| Betik | Ne yapar | Çıktı |
|---|---|---|
| `multiseason_composite.py kis ilkbahar` | Kış ve ilkbahar için aynı ızgarada en az parlamalı gün kompoziti (B05 dahil, 500 m kıyı tamponu). Kaldığı yerden devam eder. Önce adım 2'deki yaz kompoziti gerekir (ızgara ondan alınır). | `outputs/multiseason/composite_{kis,ilkbahar}_100m.tif` |
| `multiseason_yaz_b05.py` | Yaz kompozitine 20/22 Temmuz sahnelerinden B05 ekler. | `outputs/multiseason/composite_yaz_100m.tif` |
| `multiseason_sdd_model.py 1` | Ön kayıttaki model: 4 özellik, SYB-dışarıda ve mevsim-dışarıda çapraz doğrulama, boş model ve ölçüt. | `outputs/multiseason/iterasyon_1.csv`, `syb_mevsim_gecerli_piksel.csv`, saçılım grafiği |
| `multiseason_posthoc_mevsim_ici.py` | Sonradan, keşif amaçlı: her mevsim ayrı ln(B02/B03). | `outputs/multiseason/posthoc_*` |

**4. Kalibrasyonsuz fiziksel model**

| Betik | Ne yapar | Çıktı |
|---|---|---|
| `fiziksel_secchi_qaa.py` | QAA v6 + Lee ve ark. (2013, 2015) ile bültene hiç ayarlanmamış Secchi derinliği. Adım 3'ün kompozitlerini kullanır. | `outputs/multiseason/fiziksel/` (SYB tablosu, sonuçlar, saçılım; Zsd rasterleri depoda yok) |

**5. ACOLITE atmosfer düzeltmesi testi (tek sahne)**

| Betik | Ne yapar |
|---|---|
| `download_acolite_test.sh` | ACOLITE Windows paketini ve 22.07.2025 T35TNE L1C SAFE'ini indirir (kaldığı yerden devam, boyut kontrolü). |
| `download_acolite_luts.sh` + `acolite_lut_select.py` | Gereken ACOLITE LUT dosyalarını seçip indirir. |
| `download_acolite_one_lut.sh <yol>` | ACOLITE'in çalışırken istediği tek bir LUT'u indirir (50 MB sınırı). |
| `config/acolite/*.txt` | ACOLITE ayarları: `acolite.exe --settings <dosya>` ile çalıştırılır. |
| `compare_acolite_sen2cor_bandirma.py` | ACOLITE `rhow` ile Sen2Cor BOA (ve BOA−B11) değerlerini aynı su maskesinde karşılaştırır. Çıktı: `outputs/acolite_vs_sen2cor_bandirma_20250722.*` |

**Diğer:** `georef_apply_reference.py`, SYB poligonlarını piksel koordinatından EPSG:3857'ye dönüştüren ve 2018 istasyonlarıyla doğrulayan referans betiktir. İçindeki yollar başka bir ortama aittir, doğrudan çalışmaz. Sonucu zaten `data/syb_polygons/` içinde.

## Depoda olmayan büyük veriler ve yeniden üretimi

GitHub'a 50 MB'tan büyük dosya yüklenmez. Aşağıdakiler `.gitignore` ile dışarıda bırakıldı ve betiklerle yeniden üretilir:

| Dosyalar | Boyut (yaklaşık) | Nasıl üretilir |
|---|---|---|
| `outputs/glint_composite_jul2025_100m.tif` | 17 MB | `glint_flag_composite_jul2025.py` |
| `outputs/multiseason/composite_*_100m.tif` | 3 × 15-21 MB | `multiseason_composite.py kis ilkbahar` + `multiseason_yaz_b05.py` |
| `outputs/multiseason/fiziksel/zsd_*_100m.tif` | küçük | `fiziksel_secchi_qaa.py` |
| `outputs/multiseason/_ara/` (`*.npz`) | 2 × 120 MB | Kompozit betiğinin ara durumu, kendiliğinden oluşur |
| `outputs/acolite/` (`.nc`, `.tif`) | ~4,7 GB | `download_acolite_test.sh` + `download_acolite_luts.sh`, ardından `config/acolite/` ayarlarıyla ACOLITE |
| L1C `.SAFE` klasörleri, ACOLITE paketi ve LUT'lar | ~2 GB | `download_acolite_test.sh`, `download_acolite_luts.sh` |

Sentinel-2 arşivi sabit olduğu için aynı tarih ve kutuyla yeniden okunan veri aynıdır. Tablo ve grafik çıktıları (`.csv`, `.png`) depoda tutulur, böylece sonuçlar betikleri çalıştırmadan da incelenebilir.

## Sıradaki işler
- Atmosfer düzeltmesi karşılaştırması: ACOLITE (arayüz yansıması kapalı ayar), C2RCC, Polymer.
- Sığ su/dip yansıması maskesi için batimetri kaynağı (EMODnet ya da GEBCO).
- 2016-2024 çok yıllı iklimatoloji testi ve deniz-arası test (Marmara katsayılarıyla Karadeniz).
- Karadeniz ve Ege SYB poligonları.
- Faz 2: makroalg türü, ışık ve tuzluluk eşikleri literatürü.

## Önceki sürüm
Deponun bu yeniden düzenlemeden önceki hâli `v0-eski-surum` etiketinde saklanıyor.
