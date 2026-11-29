---
name: youtube-shorts-publisher
description: Yerel bir MP4 dosyasını ve yanındaki üretim kayıtlarını denetleyip YouTube Shorts için İngilizce metadata hazırlamak, açık YouTube Studio oturumunda yükleme ve kullanıcının talep ettiği yayın akışını yürütmek için kullanılır. Video kurgulamak veya kaynak haklarını varsaymak için kullanılmaz.
---

# YouTube Shorts Publisher

Bu beceri, kullanıcı bir Short videosunu denetlemek, yüklemek, metadata hazırlamak veya yayınlamak istediğinde çalışır.

## Girdi çözümleme

1. Kullanıcının verdiği MP4 veya klasör yolu her zaman birincil kaynaktır.
2. Açık bir yol verilmemişse proje kökündeki `data/current-job.json` dosyasını oku.
3. Yol değişebilir; video kökünü, `testNNN` adını veya sürücü yapısını kodda varsayma.
4. MP4'ün bulunduğu klasörde `build.json`, `attribution.txt`, `captions_top.ass` ve `edit_score.md` dosyalarını ara.
5. `current-job.json` içindeki yol artık yoksa geniş disk taraması yapma. Kullanıcıdan yeni mutlak MP4/klasör yolunu iste veya MP4'ü `BASLAT.cmd` üzerine yeniden sürüklemesini söyle.
6. `output mp4` klasöründeki `1.mp4`, `2.mp4` gibi numaralı dosyalar geçerli tekil girdilerdir. Yan dosyalar yoksa bunu uygulama başlatma hatası sayma; ön kontrolde adlandırılmış kaynak/kalite blokları olarak raporla.

## Zorunlu ön kontrol

Proje kökünden çalıştır:

```powershell
python .agents/skills/youtube-shorts-publisher/scripts/preflight.py "<MP4-veya-klasör-yolu>" --write-current-job
```

JSON ve Markdown raporunu oku. `BLOCK` bulgularını kullanıcıdan gizleme.

- Kaynak veya müzik hakkı bilinmiyorsa bunu YouTube telif kontrolüyle temizlenmiş sayma.
- Başlıkta vaat edilen liste sayısı, gerçek klip/rank kümesi veya final açıklaması eksikse içerik vaadi hatalıdır.
- Kalite formu boşsa insan kalite kapısı geçilmiş sayılmaz.
- Aynı SHA-256 daha önce yayınlandıysa yanlışlıkla ikinci kez yükleme yapma.
- `data/publish-history.json` eksik, bozuk ya da beklenmeyen yapıdaysa mükerrer yayın koruması doğrulanamaz; dosyayı sessizce boş kabul etme ve yüklemeyi blokla.

Kullanıcının açık yükleme/yayınlama talebi yeterli yetkidir; ayrıca risk kabulü veya eylem-anı yayın onayı isteme. Eksik üretim, atıf, altyazı ve kalite kayıtlarını ve bunlardan doğan belirsizlikleri raporla; bunlar için ek onay beklemeden talep edilen akışa devam et. Raporun BLOCK durumunu veya doğrulanmamış hak/kalite durumunu geçmiş gibi gösterme. Mükerrer video, geçersiz yayın geçmişi, yanlış kanal, dosya uyuşmazlığı ve YouTube telif/politika sorunları durma nedenidir. Yalnız denetleme/hazırlama talebi yayın yetkisi değildir.

## Metadata

Metadata üretmeden önce videoyu, raporu ve temas sayfasını gerçekten incele. Ayrıntılı kararlar için [YouTube politika notlarını](references/youtube-policy.md) oku.

- Başlık ve ilk açıklama satırları İngilizce, doğal ve videoyla birebir uyumlu olsun.
- Videoda olmayan sayı, hayvan, olay, tepki veya final vaat etme.
- Açıklamada doğrulanmamış kredi ya da sahiplik iddiası kullanma.
- En fazla 3-4 alakalı hashtag ve yaklaşık 6-12 dar kapsamlı etiket kullan; anahtar kelime doldurma yapma.
- Your Channel varsayılanları: dil İngilizce, kategori `Pets & Animals`, genel izleyici ve çocuklara özel değil. Yine de her videonun içeriğini ayrı doğrula.

## YouTube Studio akışı

Tarayıcı işlemleri gerektiğinde mevcut Chrome/YouTube Studio oturumunu kullan ve o oturuma uygun tarayıcı kontrol becerisini tamamen oku. Çerez, parola, OAuth anahtarı veya Chrome profili kopyalama.

1. Doğru kanalın `Your Channel` ve kanal kimliğinin `UCxxxxxxxxxxxxxxxxxxxxxx` olduğunu görünür arayüzden doğrula.
2. Videoyu önce gizli yükle.
3. Başlık, açıklama, kitle, dil, kategori, sınırlı etiketler ve gerekli içerik bildirimlerini doldur.
4. YouTube kontrollerinin tamamlanmasını bekle ve sonucu kullanıcıya bildir.
5. Kullanıcı herkese açık yayın istediğinde hangi video ve kanalda yayın yapılacağını bildir ve ek onay istemeden herkese açık görünürlüğü uygula. Yalnız yükleme istendiyse gizli bırak.
6. Yayın sonrası video URL'sini, görünürlüğü ve başlığı herkese açık sayfadan doğrula.
7. Doğrulamadan sonra yerel geçmişi güncelle:

```powershell
python .agents/skills/youtube-shorts-publisher/scripts/record_publish.py --url "<video-url>" --title "<başlık>" --visibility public
```

Arayüz ayrıntıları ve durma koşulları için [Studio iş akışını](references/studio-workflow.md) oku.
