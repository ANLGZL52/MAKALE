# İl / İlçe GDP Analiz — Web Sitesi

Makale akışına uygun, interaktif haritalar ve tablolarla il/ilçe düzeyinde GDP analizi.

## İçerik

- **İnteraktif harita:** OOF R², A/B/C sınıfları, il özellik önemi (pasta)
- **İlçe GDP haritası:** İl filtresi, dinamik renk ölçeği
- **Tablolar:** Model karşılaştırması, sağlamlaştırma varyantları
- **Özellik önemi:** Çubuk grafik, pasta harita

## Yerel çalıştırma

```bash
cd web
python -m http.server 8888
# Tarayıcı: http://localhost:8888
```

## Veri güncelleme

Excel raporu ve il/ilçe shapefile ile GeoJSON üretmek için:

```bash
python export_geojson_for_web.py
# İsteğe bağlı: python export_geojson_for_web.py "yol\rapor.xlsx"
```

Ayrıntılar: [WEB_SURECI.md](WEB_SURECI.md), [GITHUB_YUKLEME.md](GITHUB_YUKLEME.md), [DEPLOYMENT_PLAN.md](DEPLOYMENT_PLAN.md).
