# shortswebsite — YouTube Shorts kiosk sayfası

Bir YouTube kanalının Shorts videolarını tam ekran, kesintisiz ve arayüzsüz biçimde döngüde
oynatan tek dosyalık statik web sayfası. Dükkân içindeki TV veya dik asılı ekran gibi gözetimsiz
(kiosk) kullanım için yazılmıştır; varsayılan olarak Kebapçı Yalçın'ın (@kebapciyalcin) kanalını oynatır.

## Özellikler

- Videoları `videos.json` içindeki kimliklerle tek tek oynatır (kanalın tüm videoları; YouTube'un gömülü listesi en fazla 200 video verir ve bazen hiç yüklenmez). Dosyayı bir GitHub Actions görevi saatte bir günceller; açık sayfa listeyi 10 dakikada bir yeniden okur ve yeni videoları sıranın önüne alır
- `videos.json` okunamazsa veya `?channel=` verilmişse YouTube'un otomatik "yalnızca Shorts" oynatma listesine (`UUSH…`) döner
- `/noshorts` adresi veya `?noshorts` ile kanalın normal (yatay, 16:9) videolarını (`UULF…`) oynatır
- Her açılışta rastgele bir videodan başlar ve karışık sırayla oynatır
- YouTube başlığı, logosu ve önerileri görünen alanın dışında kalır; videolar arası geçişte siyah perde küçük resimleri gizler
- Oynatıcıyı hedef çözünürlük (varsayılan 1080p) kadar büyük kurup CSS ile küçültür; YouTube kaliteyi oynatıcı boyutuna göre seçtiği için küçük pencerede de 1080p istenir
- Önbelleğe takılmaz: 5 dakikada bir sunucudaki sürümü denetler, değişmişse video geçişinde kendini önbelleği atlayarak yeniler
- `?debug=1` ekranın altında durum bilgisi gösterir (kalite, oynatıcı durumu, hata kodu)
- Dik asılı ama yatay görüntü veren TV'ler için görüntüyü 90° / 270° döndürebilir
- Bekçi döngüsü: takılan videoyu atlar, tamamen takılırsa veya YouTube API yüklenmezse sayfayı yeniler, duraklatılan videoyu yeniden başlatır, gömülemeyen videoyu geçer
- Yeni yüklenen videoları almak için sayfayı belirli aralıkla (varsayılan 3 saat) video geçişinde yeniler
- Ekranın uykuya geçmesini Screen Wake Lock API ile engeller (tarayıcı destekliyorsa)
- Sessiz başlar; tıklama / dokunma veya Enter, boşluk, M tuşu sesi açıp kapatır

## Kullanım

Derleme adımı ve bağımlılık yoktur. Klasörü herhangi bir statik sunucuda yayınlayıp sayfayı
tarayıcıda (tercihen tam ekran / kiosk kipinde) açmak yeterlidir. Oynatıcı için internet
bağlantısı gerekir (YouTube IFrame API, `youtube-nocookie.com`).

```bash
python3 -m http.server 8000
# http://localhost:8000/            → Shorts (9:16)
# http://localhost:8000/noshorts/   → normal videolar (16:9)
```

Repodaki `.nojekyll` dosyası, GitHub Pages'in dosyaları olduğu gibi sunması içindir.

## Adres parametreleri

Ayarlar `index.html` içindeki `CONFIG` nesnesindedir ve adres çubuğundan değiştirilebilir,
örneğin `?rotate=90&sound=1`.

| Parametre | Varsayılan | Açıklama |
|---|---|---|
| `channel` | @kebapciyalcin kanalı | Oynatılacak kanalın `UC…` ile başlayan kimliği |
| `noshorts` | kapalı | Shorts yerine normal videoları oynatır (`?noshorts=0` kapatır); `/noshorts` adresi de aynı işi görür |
| `rotate` | `0` | `90` veya `270`: görüntüyü döndürür |
| `quality` | `1080` | Hedef kalite: `1080`, `max` (4K'ya kadar), `1440`, `720`, `auto` |
| `debug` | kapalı | `1`: teşhis bilgisini ekranda gösterir |
| `sound` | kapalı | `1`: sesli oynatmayı dener; tarayıcı izin vermezse sessiz devam eder |
| `shuffle` | açık | `0`: karıştırmayı kapatır, liste sırasıyla oynatır |
| `refresh` | `3` | Sayfayı yenileme aralığı (saat); `0` kapatır |

## Proje yapısı

```
index.html           sayfanın tamamı (HTML + CSS + JavaScript)
videos.json          oynatılacak video kimlikleri (shorts / videos)
scripts/update_videos.py           videos.json dosyasını yt-dlp ile üretir
.github/workflows/update-videos.yml  üretimi saatte bir çalıştırır
noshorts/index.html  ../index.html dosyasını yükleyip aynen çalıştıran ince sarmalayıcı
.nojekyll            GitHub Pages için
```

`noshorts/index.html` kendi başına kod içermez; tek kaynak `index.html` dosyasıdır.
