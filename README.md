# Denge — Kişisel Finans
Telefon için kurulabilir, bağımlılıksız PWA. Hesap açman gerekmez. Finans kayıtları cihazın tarayıcısındadır; GitHub'a gönderilmez.

## GitHub üzerinden yayınlama
1. ZIP dosyasını bilgisayarında aç. Github.com'da New repository seç, örneğin `denge-finans` adını ver. Ücretsiz GitHub Pages için Public seç; repoya kişisel verilerini/Yedek JSON dosyanı yükleme.
2. Repoda Add file → Upload files. ZIP'i değil, içindeki dosya ve klasörleri yükle. `.github/workflows/pages.yml` dahil olmalı. Dosya yükleme arayüzü gizli klasörleri almazsa şu yolu kullan: Add file → Create new file, dosya adı olarak `.github/workflows/pages.yml` yazıp paketteki dosyanın metnini kopyala.
3. Commit changes ile kaydet; default branch main olmalı.
4. Settings → Pages → Build and deployment → Source: GitHub Actions seç.
5. Actions sekmesi → Denge yayınla ve kurları güncelle → Run workflow → Run workflow. İş akışı tamamlanınca Settings → Pages'teki adresi aç. İlk çalıştırma başarısız olduysa Pages ayarından sonra tekrar çalıştır.
6. Android'de Chrome ile adresi aç, ⋮ → Uygulamayı yükle veya Ana ekrana ekle. iPhone'da Safari → Paylaş → Ana Ekrana Ekle.
7. İlk açılıştan sonra uygulama çevrimdışı kullanılabilir. Kur güncellemesi için internet gerekir.

## Altın kurları
Döviz fiyatları TCMB'nin günlük XML verisindeki gösterge satış kurlarından iş günlerinde otomatik alınır. Altın için https://evds3.tcmb.gov.tr/ adresinde ücretsiz kayıt ol; Profilim bölümünden API Key al. GitHub reposu → Settings → Secrets and variables → Actions → New repository secret. Name: `EVDS_API_KEY`. Secret: aldığın anahtar. Sonra Actions'tan iş akışını yeniden çalıştır.
EVDS'deki külçe ve Cumhuriyet altını serileri son yayımlanan değeri kullanır; verinin frekansı/gecikmesi olabilir. 22 ayar bilezik ve ziynet altınları saf altın içeriğine göre yaklaşık değerlenir; işçilik, prim veya kuyumcu alış/satış farkı dahil değildir. Ayarlar bölümünden her birimi manuel olarak değiştirebilirsin. TCMB kurları gerçek zamanlı piyasa fiyatı değildir.
İş akışı hafta içi günde üç kez çalışır; GitHub zamanlayıcısı gecikebilir. Yeni fiyat alınamazsa uygulamada son cihazda kaydedilen değer korunur; hiç fiyat yoksa TL karşılığı eksik olarak işaretlenir.
EVDS serileri: TP.MK.KUL.YTL, TP.MK.CUM.YTL. API anahtarı hiçbir zaman tarayıcıya veya yayın dosyalarına eklenmez.

## Kullanım mantığı
- Kişisel, Arabam ve Evim işlemleri aynı defterde bir kez saklanır, ana ekranda birlikte gösterilir.
- Sabit gideri tanımla, her ay ödendiğinde işaretle. Planlanan tutar gider değildir; gerçek ödeme gider olarak eklenir.
- Hedefin tahmini fiyatı planlama içindir. Tamamla seçeneğiyle gerçek fiyat ve tarihi gir; bir gider oluşturulur ve hedef tamamlananlara taşınır.
- Borç/alacak miktarını kendi biriminde tanımla. Kısmi ödeme veya tümünü kapatma yap; gerçek TL karşılığı ayrı nakit hareketi olarak görünür. Asıl gelir/gider tekrar sayılmaz (örneğin kredi kartı harcamaları). Faiz gibi gerçek masrafları ayrıca gider gir.
- Birikimler mevcut varlık bakiyesidir; gelir/giderle otomatik hesaplaşmaz. Bakiye değiştiğinde güncelle.
- Rapor ayını değiştirebilirsin. Borç/alacak ve birikimler her zaman mevcut durumu, gelir/gider seçili ayı gösterir.
- Ayarlar → Yedek indir. Dosya özel finansal verilerini içerir. Başka cihaza taşımak için yedeği o cihazda içe aktar. Tarayıcı verisini silersen kayıtlar kaybolabilir. Uygulama otomatik bulut senkronu/şifreli kasa sunmaz.
- GitHub Pages adresi herkese açık olabilir ama kişisel veriler repoda değildir. Telefonunu ekran kilidi ile koru.

## Yerelde denemek
Python kuruluysa proje klasöründe `python -m http.server 8000` çalıştır, tarayıcıda http://localhost:8000 aç.
