# Short Agent

Yerel MP4 dosyasını denetleyen, YouTube Shorts metadata'sını hazırlayan ve açık YouTube Studio oturumunda onay kapılı yükleme yapan Codex Desktop agent paketidir.

## Kullanım

### En kolay yöntem

1. Yayınlanacak `output.mp4` dosyasını `BASLAT.cmd` dosyasının üzerine sürükleyip bırakın.
2. Ön kontrol raporu hazırlanır ve Codex Desktop bu klasörde açılır.
3. Codex'te yeni görev açıp `başlat` yazın. Başlangıç metni panoya da kopyalanır; doğrudan `Ctrl+V` kullanabilirsiniz.
4. Agent videoyu gizli yükler, metadata'yı doldurur ve YouTube kontrollerini bekler.
5. Son herkese açık yayın öncesinde sizden yeniden onay ister.

`BASLAT.cmd` dosyasına çift tıklarsanız MP4 veya video klasörü yolunu sorar. Her yeni videoda güncel dosyayı sürükleyebilirsiniz; dizinler sabit değildir ve companion dosyaları seçilen MP4'ün yanında aranır. Önceki iş yolu artık yoksa agent tüm diski taramaz, yeni mutlak yolu ister.

Başlatıcı npm içindeki `codex app` komutunu kullanmaz. Kurulu Windows uygulamasının kayıtlı `codex:` protokolünü çağırarak agent klasöründe yeni görev açar ve iş metnini aktarır; bu nedenle Microsoft Store kurulum sayfasına yönlendirme yapmaz.

Uygulama açıldığında görev metni hazır gelir. İşlemi başlatmak için yalnızca **Gönder** düğmesine basın; launcher YouTube'daki son **Yayınla** onayını otomatik vermez.

## Yalnız denetim

MP4'ü `DENETLE.cmd` üzerine sürükleyin veya dosyaya çift tıklayıp yolu girin. Codex açılmadan JSON/Markdown raporu `outputs/` içine yazılır.

## Denetlenen dosyalar

- `output.mp4`
- `build.json`
- `attribution.txt`
- `captions_top.ass`
- `edit_score.md`

## Güvenlik

- Bu klasörde parola, çerez, OAuth anahtarı veya API anahtarı tutulmaz.
- Video ilk olarak gizli yüklenir.
- Bilinmeyen kaynaklar, eksik countdown veya boş kalite formu açıkça raporlanır.
- `data/publish-history.json` mükerrer yükleme korumasıdır; eksik veya bozuksa yükleme durur.
- Son `Yayınla` tıklaması kullanıcı onayı olmadan yapılmaz.
