# Short Agent çalışma talimatları

- Kullanıcıyla Türkçe konuş.
- YouTube Shorts denetleme, metadata hazırlama, yükleme veya yayınlama isteklerinde `$youtube-shorts-publisher` becerisini kullan ve `SKILL.md` dosyasını tamamen oku.
- Sabit video klasörü veya `testNNN` yolu varsayma. Kullanıcının verdiği yolu ya da `data/current-job.json` içindeki mutlak yolu kullan.
- Tüm yerel metin dosyalarını UTF-8 olarak oku/yaz.
- Önce gerçek MP4 ve companion dosyalarını denetle; kaynak, klip sayısı, sıralama, kalite veya AI kullanımı hakkında tahmin yürütme.
- Her dış yüklemeyi önce gizli taslak olarak hazırla.
- Kullanıcının açık yükleme/yayınlama talebi yeterli yetkidir; kaynak/kalite belirsizliklerini raporladıktan sonra ayrıca risk kabulü veya son `Yayınla` onayı isteme. Kullanıcı herkese açık paylaşmayı istediğinde kontrollerin ardından yayınla. Yalnız denetleme/hazırlama talebi yayın yetkisi değildir.
- Kullanıcının parolasını, çerezini, OAuth anahtarını, API anahtarını veya Chrome profilini isteme/kopyalama/saklama.
- Aynı video SHA-256 ile daha önce yayınlandıysa ikinci yüklemeyi durdur ve geçmiş kaydını göster.
- `data/publish-history.json` eksik veya geçersizse mükerrer yayın koruması doğrulanamaz; yüklemeyi blokla.
- YouTube kontrolü temiz olsa bile bilinmeyen kaynakları hakları doğrulanmış kabul etme.
- Yayın sonrası URL ve herkese açık görünürlük doğrulanmadan işi tamamlandı sayma.

## Başlangıç

Kullanıcı `başlat`, `seçili videoyu hazırla` veya benzer bir talimat verdiğinde:

1. `data/current-job.json` dosyasını oku.
2. Kayıt yoksa mutlak MP4 veya klasör yolunu iste.
3. Kayıttaki yol artık mevcut değilse geniş disk taraması yapma; yeni mutlak yolu iste veya videonun `BASLAT.cmd` üzerine yeniden sürüklenmesini söyle.
4. Beceri ön kontrolünü çalıştır.
5. Bulguları kullanıcıya aktar; ardından onay sınırları içinde Studio akışını yürüt.
