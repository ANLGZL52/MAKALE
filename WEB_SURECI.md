# Web sitesi süreci

Bu belge, proje kökündeki Excel + shapefile verilerinden web sitesi verilerini üretip yerel sunucuda görüntülemek için adımları açıklar.

## Gereksinimler

- Python 3.x
- `geopandas` (ve bağımlılıkları: `pandas`, `geopandas`, `shapely`)

Kurulum:
```bash
pip install pandas geopandas openpyxl
```

## Adım 1: Excel raporunu üretmek

Önce il–ilçe analiz raporunu oluşturun. Aşağıdakilerden **biri** yeterli:

- **il-il-summary.py** (CatBoost, tek model):  
  `INPUT_EXCEL` ve `SHAPE_PATH` ayarlarını kendi dosya yollarınıza göre düzenleyip çalıştırın.  
  Çıktı: `ilce_gdp_rapor_PLUS_YYYYMMDD_HHMM.xlsx`

- **il_ilce_6algoritma_LOG_YOK_excel_aynen.py** (6 algoritma):  
  Girdi/çıktı yollarını ayarlayıp çalıştırın.  
  Çıktı: `Ilce_GDP_6Algoritma_Rapor_*.xlsx` veya benzeri

Excel dosyasında en az şu sayfalar olmalı:
- **IL_METRICS** (OOF R² için)
- **IL_CLASSIFICATION** (A/B/C için)
- **IL_IMPORTANCES** veya **IL_IMPORTANCES_STAB** (il özellik önemi için)

## Adım 2: Web için GeoJSON’ları üretmek

Proje kökünde (PythonProject klasöründe):

```bash
python export_geojson_for_web.py
```

Excel dosyasını açıkça vermek için (örn. İndirilenler'deki rapor):
```bash
python export_geojson_for_web.py "C:\Users\...\Downloads\Ilce_GDP_6Algoritma_Rapor_....xlsx"
```

Bu script:

- Proje kökünde veya İndirilenler'de `Ilce_GDP_6Algoritma_Rapor_*.xlsx` arar; komut satırından yol da verilebilir.
- Seçilen model: **RF** (Random Forest).
- `tur_polbnda_adm1.shp` ile il sınırlarını okur (proje kökünde olmalı).
- **web/data/** altına yazar:
  - **il_oof.geojson** – il bazında OOF R²
  - **il_class.geojson** – A/B/C sınıfları
  - **il_importance.geojson** – il bazında özellik önem payları

İl adları hem **IL** (büyük harf, normalize) hem **adm1_name** (shapefile’daki orijinal) olarak tutulur; böylece haritada eşleşme ve önem düzeylerinin doğru görünmesi sağlanır.

## Adım 3: Yerel sunucuyu başlatmak

Web klasöründen HTTP sunucusunu başlatın:

```bash
cd web
python -m http.server 8888
```

Tarayıcıda açın: **http://localhost:8888**

- **Ana sayfa:** http://localhost:8888/
- **İnteraktif harita:** http://localhost:8888/harita.html

## Dosya yapısı (özet)

```
PythonProject/
├── export_geojson_for_web.py   # Adım 2’de çalıştırılır
├── tur_polbnda_adm1.shp        # İl sınırları (script bunu kullanır)
├── ilce_gdp_rapor_PLUS_*.xlsx  # veya Ilce_GDP_6Algoritma_Rapor_*.xlsx
├── WEB_SURECI.md               # Bu dosya
└── web/
    ├── index.html
    ├── harita.html
    ├── data/
    │   ├── il_oof.geojson
    │   ├── il_class.geojson
    │   └── il_importance.geojson
    └── figures/
        └── (PNG görseller)
```

## Sık karşılaşılan sorunlar

1. **“Excel raporu bulunamadı”**  
   Önce Adım 1’i yapın; çıkan Excel dosyasının proje kökünde (veya script’in aradığı isimlerle) olduğundan emin olun.

2. **“İl shapefile bulunamadı”**  
   `tur_polbnda_adm1.shp` (ve .dbf, .shx) dosyalarının `export_geojson_for_web.py` ile aynı klasörde olduğunu kontrol edin. Script içinde `SHP_ADM1` yolunu kendi konumunuza göre değiştirebilirsiniz.

3. **Haritada bazı illerde veri yok / kayma**  
   Export script’i tüm il sınırlarını shapefile’dan alıp Excel’deki verilerle birleştirir; il adları **IL** ve **adm1_name** ile tutarlı yazılır. Değişiklikten sonra mutlaka `python export_geojson_for_web.py` tekrar çalıştırın.

4. **Port 8888 meşgul**  
   Farklı port kullanın: `python -m http.server 8080` → http://localhost:8080
