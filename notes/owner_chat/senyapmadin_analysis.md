# @senyapmadin: iki videonun ayrıntılı analizi (25 Ara 2026)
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
