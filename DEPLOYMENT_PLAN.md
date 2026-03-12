# Siteyi Domain ile Yayına Alma Planı

Bu belge, **İl / İlçe GDP Analiz** sitesini herkesin erişebileceği bir domain üzerinden yayına almak için adım adım planı içerir.

---

## 1. Mevcut Durum Özeti

- **Site türü:** Statik web sitesi (HTML, CSS, JavaScript, GeoJSON, PNG).
- **Sunucu ihtiyacı:** Yok. Sadece dosyaların bir web sunucusunda (veya CDN’de) servis edilmesi yeterli.
- **Veri:** Tüm veriler `web/data/*.geojson` ve `web/figures/*.png` içinde; haritalar `fetch()` ile aynı origin’den yükleniyor. Canlıda da aynı domain’den servis edilecek.

---

## 2. Genel Akış (Yüksek Seviye)

| Aşama | Ne yapılacak | Çıktı |
|-------|----------------|-------|
| **A** | Domain satın al / seç | Örn. `ililce-gdp-analiz.com` veya ücretsiz alt alan |
| **B** | Hosting platformu seç ve siteyi yükle | Site canlı URL’de açılır (örn. `https://xxx.netlify.app`) |
| **C** | Domain’i hosting’e bağla + SSL | `https://sizin-domain.com` ile erişim |
| **D** | Proje içi “localhost” referanslarını kaldır/güncelle | Canlıda doğru mesajlar ve veri yükleme |

Önce **B** ile ücretsiz bir adreste yayına alıp, sonra **A** ve **C** ile kendi domain’inizi bağlamanız mümkün.

---

## 3. Aşama A: Domain

### Seçenekler

1. **Ücretli domain (kendi adınız)**
   - **Nereden:** Namecheap, GoDaddy, Google Domains (Türkiye’de Getton, Turhost, Natro vb.).
   - **Maliyet:** Yıllık ~50–150 TL civarı (.com / .com.tr).
   - **Örnek:** `ililce-gdp.com`, `gdp-analiz.com`.

2. **Ücretsiz alt domain (önce buna gerek yok)**
   - Platform’un verdiği adres: `projeniz.netlify.app`, `projeniz.vercel.app` gibi.
   - Domain aşamasını atlayıp önce siteyi burada yayına alabilirsiniz.

### Yapılacaklar

- İstediğiniz domain adını belirleyin.
- Bir registrar’da (yukarıdakilerden biri) satın alın veya “ücretsiz alt domain ile devam” deyin.
- Domain’i **sonradan** seçtiğiniz hosting’e yönlendirmek için gerekli bilgileri (DNS veya nameserver) not edin; Aşama C’de kullanacağız.

---

## 4. Aşama B: Hosting (Siteyi Yayına Alma)

Site tamamen statik olduğu için aşağıdaki seçenekler uygun. Hepsi **ücretsiz katman** sunar.

| Platform | Avantaj | Nasıl yüklenir | Örnek canlı URL |
|----------|---------|----------------|------------------|
| **Netlify** | Sürükle-bırak veya Git, otomatik SSL, custom domain kolay | `web` klasörünü sürükle-bırak veya GitHub’a bağla | `xxx.netlify.app` |
| **Vercel** | Git entegrasyonu, hızlı | GitHub repo bağla, build: yok, output: `web` | `xxx.vercel.app` |
| **Cloudflare Pages** | Ücretsiz, hızlı CDN, sınırsız bant | Git veya sürükle-bırak | `xxx.pages.dev` |
| **GitHub Pages** | Ücretsiz, repo ile birlikte | Repo’da `web` içeriğini `gh-pages` veya `/docs` ile yayınla | `kullanici.github.io/repo` |

### Öneri (en az teknikle)

- **Netlify** veya **Cloudflare Pages**: Tarayıcıda sadece `web` klasörünü sürükleyip bırakarak siteyi yayına alabilirsiniz. Hesap açıp “Deploy” demeniz yeterli.

### B adımları (Netlify örnek)

1. [netlify.com](https://netlify.com) → Sign up (e-posta veya GitHub).
2. Dashboard → **Add new site** → **Deploy manually**.
3. **`web`** klasörünün **içeriğini** (index.html, css, data, figures, tüm html dosyaları) bir klasörde toplayıp o klasörü sürükleyip bırakın.  
   (Veya projeyi GitHub’a atıp “Deploy from Git” ile repo’yu bağlayın; publish directory: `web`.)
4. Deploy bitince size `https://rastgele-isim.netlify.app` gibi bir adres verilir. Bu aşamada site herkese açıktır (domain olmadan).

---

## 5. Aşama C: Kendi Domain’inizi Bağlama

1. **Hosting panelinde:** Site ayarları → **Domain management** → **Add custom domain** → `sizin-domain.com` yazın.
2. **Domain satıcısında (registrar):** DNS ayarlarına gidin. Netlify için genelde şunlardan biri istenir:
   - **A record:** `75.2.60.5` (Netlify’ın verdiği IP) veya  
   - **CNAME:** `xxx.netlify.app` (Netlify’ın verdiği isim).
3. Kaydettiğinizde 5–48 saat içinde domain yönlenir. Platform otomatik **SSL (HTTPS)** verir.
4. İsterseniz “www” yönlendirmesini de panelden ayarlayabilirsiniz (örn. www → ana domain).

---

## 6. Aşama D: Proje İçi Düzenlemeler (Yayına Hazırlık)

Canlıda doğru çalışması için projede yapılması gerekenler:

| Ne | Neden |
|----|--------|
| **Harita / ilçe GDP sayfalarındaki “sadece localhost” kontrolü** | Şu an sadece `localhost` veya `127.0.0.1` kabul ediliyor; canlı domain’de veri yüklenmez. Kontrol, “file:// değilse kabul et” veya “belirli canlı domain’i de kabul et” şeklinde güncellenmeli. |
| **Ana sayfadaki localhost uyarısı** | Canlıda gereksiz. Kaldırılmalı veya “Canlı sitede veriler doğrudan yüklenir” gibi metinle değiştirilmeli. |
| **Footer’daki “localhost:8888”** | Canlıda anlamsız. “Sunucuyu web klasöründen başlatın” gibi yerel geliştirme notu kaldırılabilir veya sadece “Geliştirme için: …” diye bırakılabilir. |

Bu değişiklikler yapıldıktan sonra aynı `web` klasörü (veya repo) tekrar deploy edilir; böylece hem yerelde hem canlıda tutarlı çalışır.

---

## 7. Özet Checklist

- [ ] **B:** Bir hosting seç (Netlify / Vercel / Cloudflare Pages / GitHub Pages).
- [ ] **B:** `web` klasörünü (veya GitHub repo’yu) yükleyip siteyi canlıda aç; test et (haritalar, ilçe GDP, tablolar).
- [ ] **D:** Projede localhost kontrollerini ve metinleri güncelle; tekrar deploy et.
- [ ] **A:** (İsterseniz) Domain satın al.
- [ ] **C:** Domain’i hosting’e bağla; SSL’in otomatik açıldığını kontrol et.
- [ ] **Son:** Tarayıcıda `https://sizin-domain.com` ile tüm sayfaları ve haritaları test et.

---

## 8. Sonraki Adım

İlk pratik adım olarak **Aşama B** ile siteyi Netlify veya Cloudflare Pages’e yükleyip “herkesin görebileceği” hale getirebilirsiniz. Domain’i daha sonra ekleyebilirsiniz.

İsterseniz sıradaki adımda:
1. **D** için gerekli kod değişikliklerini (hangi dosyalarda ne değişecek) tek tek yazabilirim; veya  
2. **B** için Netlify/Cloudflare’da tam olarak hangi klasörü nasıl yükleyeceğinizi adım adım anlatabilirim.

Hangisiyle devam etmek istediğinizi yazmanız yeterli.
