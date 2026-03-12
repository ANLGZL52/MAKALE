# GitHub'a Sadece Web Sitesi Dosyalarını Yükleme

Bu projede **sadece web sitesi için gerekli klasör ve dosyalar** Git'e gönderilir. GitHub'ın **tek dosya 100 MB** sınırına uyulur; toplam `web/` klasörü yaklaşık **86 MB** civarındadır.

**Dinamiklerin bozulmaması:** Harita ve ilçe GDP sayfalarında veri yükleme artık sadece `file://` açılışta engellenir; `http://` veya `https://` ile (yerel sunucu veya canlı domain) açıldığında veriler yüklenir. Push sonrası hem yerelde hem Netlify/Vercel vb. canlı sitede aynı şekilde çalışır.

---

## 1. Git'e Gidenler (Özet)

| İçerik | Açıklama |
|--------|----------|
| **web/** | Tüm site: HTML, CSS, JS, `data/*.geojson`, `figures/*.png` |
| **export_geojson_for_web.py** | Web verilerini (GeoJSON) üretmek için script |
| **DEPLOYMENT_PLAN.md** | Yayına alma planı |
| **WEB_SURECI.md** | Web süreci adımları |
| **.gitignore** | Bu kurallar |

Git'e **girmeyenler**: Excel (*.xlsx), shapefile (*.shp vb.), diğer Python scriptleri, .idea/, zip, docx, catboost_info/ vb.

---

## 2. İlk Kez GitHub'a Gönderme (Adımlar)

### 2.1 Repo'yu hazırla

```bash
cd c:\Users\anlgz\PycharmProjects\PythonProject
git init
git add .gitignore
git add web/
git add export_geojson_for_web.py
git add DEPLOYMENT_PLAN.md WEB_SURECI.md
git add GITHUB_YUKLEME.md
# README varsa:
git add README.md
```

### 2.2 Boyutu kontrol et

```bash
git status
git add --dry-run .
```

`web/data/ilce_gdp.geojson` büyük olabilir; tek dosya 100 MB'ı geçmemeli. Geçiyorsa bu dosyayı `.gitignore`'a ekleyip, "Veri export script ile üretilir" notu düşebilirsiniz.

### 2.3 Commit ve GitHub’a push

```bash
git commit -m "Web sitesi: haritalar, tablolar, ilce GDP, export script"
# GitHub'da yeni repo olustur (github.com -> New repository)
# Sonra:
git remote add origin https://github.com/KULLANICI_ADI/REPO_ADI.git
git branch -M main
git push -u origin main
```

---

## 3. Sonraki Güncellemelerde

Sadece değişen dosyalar gidecek. Yine sadece web ve yukarıdaki dosyalar takip edilir (`.gitignore` sayesinde).

```bash
git add web/ export_geojson_for_web.py *.md
git status   # Kontrol
git commit -m "Site guncellemesi: ..."
git push
```

---

## 4. Netlify / Vercel / GitHub Pages ile Yayın

- **Publish directory:** `web` (repo kökü değil, `web` klasörü site kökü olacak).
- GitHub’a push ettikten sonra Netlify/Vercel’de "Deploy from Git" ile bu repo’yu seçin; root’u `web` yapın.

---

## 5. Tek Dosya 100 MB’ı Geçerse

- `web/data/ilce_gdp.geojson` çok büyürse:
  - **Seçenek A:** Bu dosyayı `.gitignore`’a ekleyin; sitede "Veri yerel export ile üretilir" deyin; canlıda CI veya manuel export ile üretin.
  - **Seçenek B:** [Git LFS](https://git-lfs.github.com/) ile büyük dosyayı takip edin (GitHub’da LFS kotası ayrıdır).

Bu projede şu an tek dosya 100 MB altında olduğu için ek işlem gerekmez.
