# Referans: @senyapmadin videoları (ilk analiz 25 Ara 2026, son ekleme 27 Ara 2026)
Bizim rehber: [README.md](README.md). Yeni bir videosu çıkınca bu dosyaya eklenir.
Kaynak: Instagram'da kare kare ölçüm (zürafa DhTIpMLzakb, deve DhVlUbUsXLX), yorumlar ve Shopier ürün görselleri. Metinleri buraya kopyalamadık; bizimki kendi cümlemiz olacak.

## Ölçümler (aynı yöntem: 36x64 kare farkı, `samples/story_video/motion_stats.py VIDEO`)
| | Zürafa | Deve | Bizim deve |
|---|---|---|---|
| Süre | 65,0 sn | 69,1 sn | 74,6 sn |
| Sahne / ortalama | 14 / 4,6 sn | 22 / 3,1 sn | 20 / 3,7 sn |
| Ekrandaki hareket (kesme hariç kare farkı) | 5,43 | 4,84 | 1,56 |
| Neredeyse duran kare (<0,6) | %2 | %3 | %16 |
| Parlaklık (0-255) | 147 | 148 | 107 |
| "Allah yarattı"dan sonra | ~3,5 sn | ~5,6 sn | ~13,6 sn |
Sonuç: kesme sayımız az değil. Fark kameranın ve gövdenin sürekli hareket etmesi, aydınlık ve renk zıtlığı.

## Kurgu
- Açılış: 0. karede kemikler havada, 2,5-3 sn'de gövde tamam. İlk cümle imkânsız bir özellik söylüyor, ilk büyük sayı 4,5-5. sn'de.
- Halka: sorun -> çözüm -> beklenmeyen sonuç, ikisinde de 7 kez. Zürafada çözüm bir sonraki sorunu doğuruyor (güçlü kalp -> bacaklar şişiyor).
- Kademe: iskelet (zürafa 0-22, deve 0-12) -> kas (22-49 / 12-38) -> deri en sonda. Devede deri kum fırtınasının içinde geliyor, geçiş gizli.
- Her benzetme sahnede nesne: cetvel, izleyicinin kafatası, varis çorabı / kar ayakkabısı, şişme mont, klima, küvet. Bizde kar ayakkabısı, silecek, 300 kutu kola yalnız söylendi.
- Ters köşe: önce tebrik ("sen yaptın"), sonra tek kelimelik ret, sonra asıl cümle. Işık aynı anda gün batımına dönüyor, sürü + yavru yürüyor.
- Altyazı: 1-3 kelime, ekranın %78'i, bir sarı anahtar kelime; sayılar üstte ayrı ve büyük (sarı, tehlike kırmızı, su mavi).
- Cümleler ~4 kelime.
## Ses (tayf)
Sürekli alçak bir zemin; kalp sahnelerinde hızlanan atış; tehlikede derin uğultu; zürafada 43,9. sn'de tam sessizlik, ardından 46,5'te tek büyük vuruş; fırtınada rüzgâr; finalde müzik açılıyor.
## Görüntü
Doygun kırmızı kas ve fildişi kemik, açık mavi gökyüzü önünde; sert güneş gölgesi, vinyet yok. Hayvan zeminle zıt renkte. Bizde kahverengi kas + turuncu çöl + vinyet: koyu ve tek renk.

## Üretim (Shopier'den)
- Hazır model yok: Claude kod yazıyor, Blender çiziyor. 20 film, 37.770 kare = film başına ~1.890 kare = ~63 sn, 30 fps.
- 98 sayfa, 49 prompt, iş sırasıyla. Görülen üçü (26 iskelet, 27 göz-yüz, 28 kıl-tüy) 50-80 kelime ve aynı yapıda:
  parça listesi -> ne olmamalı -> kaynaktan alınan sayı -> teknik sınır -> kendi kendine kontrol (yarı saydam üst üste koy, 3 açıdan yakın kare, kapalı göz).
- Ortak motor var (motor/temel.py): ilk filmden sonra aynı kod tekrar kullanılıyor. Kaba kural: içi görünmeyecekse iskeleti ayrıntılı yapma.
- Kendileri de biçimin İngilizce hesaplardan geldiğini yazıyor.
- 20 filmin son sahneleri: fil, at, zürafa, balina, penguen, örümcek, deve, ahtapot, kutup ayısı, çiçek üstünde böcek (muhtemelen arı), bukalemun, yarasa, kaplumbağa, karınca, sinek kuşu, yunus, baykuş, ağaçkakan, kartal, sivrisinek.

## Silinmiş Reels ihtimali
Kanıtlanamaz. Aleyhine: okunan 304 yorumda eski videodan söz eden yok, "diğer videolar gelsin" diyen var; zürafanın görünen ilk yorumu paylaşımdan 2 sa 49 dk sonra (kitlesiz başlangıç); trial Reels için profesyonel hesapta 200 takipçi gerekiyor.
Daha olası: 20 film stokta, günde bir paylaşılıyor (23 ve 24 Aralık).

## Arı için hedefler (bir sonraki video, normal Reels)
1. 0. karede parçalar havada; ilk cümle imkânsız görünen bir özellik, 3 sn'de biter; ilk sayı 5. sn'den önce.
2. Hareket ortalaması >= 4,5; duran kare <= %3; parlaklık 140-150. Render'dan önce taslakta `motion_stats.py` ile ölç.
3. 6-7 halka, her çözüm bir sonraki sorunu doğurur; cümle ~4-6 kelime.
4. Söylenen her benzetme sahnede nesne olarak görünür.
5. Gövde kademeli: boş kabuk -> iç organ/kas -> tüy ve renk; gerçek arı yalnız sonda.
6. Zemin sesi müzik yerine kanat vızıltısı; en büyük andan önce ~0,5 sn sessizlik.
7. Son: tebrik -> ret -> "Allah" cümlesi, sonra ayet; toplam kuyruk <= 10-12 sn.
8. Arı zeminle zıt renkte: sarı-siyah arı, açık mavi/yeşil zemin; vinyet ve koyu filtre yok.

## Dört videonun durumu (27 Ara 2026, 07:10 UTC)
| Video | Yayın (UTC) | İzlenme | Süre | İlk büyük sayı | Gerçek hayvan ilk ne zaman tam görünüyor |
|---|---|---|---|---|---|
| Zürafa DhTIpMLzakb | 23 Ara 17:11 | 890 B | 65,0 sn | 4,5 sn | baş-boyun 50. sn, tamamı 58. sn |
| Deve DhVlUbUsXLX | 24 Ara 16:00 | 1,8 Mn | 69,1 sn | 4,5 sn | burun-göz yakın plan 39. sn, tamamı 46. sn |
| Gökdoğan DhYKJVxAGZL | 25 Ara 16:01 | 53,7 B (39 saatte) | 70,5 sn | ~3,5 sn (hız) | ~10 sn |
| Mavi balina DhavA6dqNNH | 26 Ara 16:02 | 661 B (15 saatte) | 62,6 sn | 2,5 sn (3 -> 13 -> 23 fil) | 4 sn |
Hesap 10,8 B -> 15,7 B takipçi (26 -> 27 Ara). Dördü de her gün 16:00-17:10 UTC arasında çıktı. Zürafa dışında hepsine webden bakıldı: AI etiketi görünmüyor.

**Dikkat (27 Ara, sahibinin sorusuyla düzeltildi):** en çok izlenen ikisinde (deve, zürafa) gerçek hayvan ancak 46-58. saniyede geliyor. "Gerçek hayvan ilk 5 saniyede görünsün" kuralı yalnız balinaya bakılarak yazılmıştı, yanlıştı.
**İlk 3 saniyede ortak olan (deve ve zürafa):** 0. karede iri kemikler havada; gövde 0,4-0,8 sn'de seçiliyor, boyun ve baş 2-3 sn'de yerine oturuyor. İskelet tek başına bile "deve" ya da "zürafa" diye tanınıyor, kadrajın büyük kısmını kaplıyor ve düz mavi gökyüzü önünde beyaz duruyor. Deri ödül gibi sona saklanıyor.

## Balina: neden iyi gitmiş olabilir (yorum, kanıt değil)
- Ağırlık sayıyla söylenmiyor, gösteriliyor: kumsalda kemikler birleşiyor (0-2 sn), 2,5. saniyede üstüne filler yağıyor, sayaç sayıyor. İlk 4 saniyede hem birleşme, hem sayı, hem şok var.
- 4. saniyeden sonra hayvan gerçek derisiyle ve kadrajın yarısından büyük. İskelet aşaması yalnız giriş.
- Tek renk zemin (su mavisi), hayvan her karede net seçiliyor. Uzaktan bile tanınıyor.
- Sorunlar herkesin hemen anlayacağı türden: kendi ağırlığı eziyor, burnu suyun altında kalıyor, üşüyor, çok yiyor ama lokması parmak kadar, nefesi yetmiyor, okyanusta yalnız.
- İnsanla ölçek: dalgıç balinanın yanında (~49-51 sn).
## Gökdoğan: neden geride kalmış olabilir (yorum)
- İlk 7 saniye küçük bir iskelet, karışık dağ-bulut zemininde. Fildişi kemik açık gri zeminde kayboluyor.
- Konu hız; duran karede hız görünmüyor, yazıyla anlatılıyor. Orta bölüm teknik (hava akımı çizgileri, saniyede kare sayısı, kemik karşılaştırması).
- Hayvan çoğu sahnede kadrajın küçük bir parçası.
## Dördünde ortak
- Giriş kalıbı: "öyle bir hayvan yapıyorsun ki" + imkânsız özellik. Bizde kendi cümlemizle.
- Son: tebrik -> "sen yapmadın" -> "Allah yarattı", gün batımı silueti. Bu cümleden sonra balinada ~5 sn, gökdoğanda ~6 sn kaldı (bizim arıda 17 sn). Ayet okunmuyor, meali 3-4 sn ekranda.
- Kapak: bitmiş gerçek hayvan, düz mavi/temiz zemin, **yazısız**. Profil ızgarası tek seri gibi duruyor.
- İlk yorumlar hayvan istiyor (baykuş istenmiş) ve ayet yazıyor; caption "sıradaki hayvan hangisi olsun?" diye bitiyor.

## Kare kare bakma yöntemi
Chrome'da videonun sayfasında `video` öğesini durdur, 48 zamana sar, küçük bir `canvas`'a çizip tek ekran görüntüsü al (0-5 sn sık, gerisi eşit aralık). Ekran görüntülerini repoya koyma (repo herkese açık, içerik onların).
