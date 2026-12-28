# "Hayvanı sen yap" videoları: üretim rehberi

3D hayvan videosu (parçalar birleşir, her çözüm yeni sorun çıkarır, "sen yapmadın, Allah yarattı") hazırlamadan
**önce bu dosyayı oku.** Sahibi arı videosunu beğendi ve sonrakilerin buna benzemesini istiyor (27 Ara 2026).

- Referans hesabın ölçümleri: [reference_senyapmadin.md](reference_senyapmadin.md)
- Örnek yapım (kod, ses, kaynaklar): [`samples/story_video/bee_built/BRIEF.md`](../../../samples/story_video/bee_built/BRIEF.md)
- Genel video kuralları: [../video_playbook.md](../video_playbook.md) · kullanılan ayetler: [../content_log.md](../content_log.md)

## 1. Bizim sonuçlar
| Video | Tarih | Erişim | Atlanma | Hareket | Duran kare | Parlaklık | Not |
|---|---|---|---|---|---|---|---|
| Deve (88:17) | 22 Ara, trial | 136 | %48,9 | 1,56 | %16 | 107 | Koyu, tek renk, durgun. Yeniden paylaşılmasın. |
| Arı 1 (16:68) | 25 Ara | 170 kişi | %34,4 (251 Reels'in en düşüğü) | 7,1 | %2 | 136 | Ardından hesap ~10 saat kısıldı. |
| Arı 2, bal girişi | 26 Ara | 171 kişi | %40,4 | 7,1 | %2 | 138 | Yine kısıldı. İlk 3 sn daha sakindi (hareket 2,2). |
Arıda izleyen kalıyor (ortalama 16 sn) ama tepki vermiyor: 170 kişiden 3-5 beğeni. **Açılış çalışıyor, eksik olan duygu ve paylaşma isteği.**

## 2. Kurgu
1. **0-2 sn:** parçalar havadan birleşir. İlk kare neye baktığını hemen anlatmalı (arı 1'de beyaz parçalar anlaşılmıyordu).
2. **İlk cümle:** imkânsız görünen tek bir özellik, 3 sn'den kısa. Özellik *gösterilsin*: balinada 2,5. saniyede yağan filler.
3. **İlk büyük sayı 2,5-5 sn arasında**, üstte, sarı, sayarak artan.
4. **2-3. saniyede gövde tamamlanmış ve siluetinden tanınıyor olsun:** kadrajın büyük kısmında, düz ve zıt renkli zeminde. Deve ve zürafada iskelet bile hemen tanınıyor; gökdoğanda küçük ve karışık zeminde kayboluyor. **Gerçek deri sona saklanabilir:** en çok izlenen ikisinde 46-58. sn'de geliyor, bizim arıda ~50. sn, yani sorun bu değil (27 Ara'da düzeltildi).
   Hayvan 0. kareden itibaren sahnede olsun: arı 2'de bal girişi yüzünden arı 3,5. saniyede geldi, atlanma %34'ten %40'a çıktı.
5. **6-7 halka:** sorun -> çözüm -> yeni sorun. Sorun çocuğun anlayacağı türden (ezilir, boğulur, üşür, acıkır, yalnız kalır); teknik anlatım değil.
6. **Her benzetme sahnede nesne** (ataş, pipet, alışveriş çantası, dalgıç, filler). Yalnız sözle söylenen benzetme olmaz.
7. **Final:** tebrik ("You just made a ...") -> tek kelime ret ("No.") -> "Allah did." Işık gün batımına döner, hayvan doğal ortamında.
8. **Kuyruk kısa:** onlarda bu cümleden sonra 3,5-6 sn, bizim arıda 17 sn. Tilaveti kısa ayet seç (<= 7-8 sn), logo 1-1,5 sn.
9. Toplam 60-70 sn, sahne ortalaması 3-4,5 sn.

## 3. Metin ve ses
- Çok basit İngilizce, cümle 4-8 kelime, günlük benzetme. Sahibine gönderirken "videoda okunacak metin" diye yaz.
- **Anlatım sesi şart** (sahibi, 27 Ara: "yapay ses olmadan videoların tutması çok zor"). Kanal sesi: Chatterbox, referans am_echo hız 1,0, exaggeration 0,7, cfg 0,35; satır başına 3-4 seed üret, tanıma + süreyle seç. Kadın sesi yalnız isterse.
- Bilgilerin her biri kaynaklı (üniversite, hakemli yayın); BRIEF'e yaz. Ayet yalnız `content.get` ile.
- Altyazı 1-3 kelime, bir sarı anahtar kelime. @thehalalalgorithm altyazının altında, video boyunca 40 px.
- **Efekt konuşmayı bastırmasın:** `voice_balance.py KLASÖR BAŞ SON` ile her 0,25 sn'de konuşma efektten en az 10 dB yüksek olmalı. Toplam ses seviyesi ve kelime tanıma bunu yakalamaz (arı 2'de sahibi fark etti).
- Müzik yok; efektler koddan. Kapanıştan önce ~0,5 sn sessizlik.

## 4. Görüntü
- Hedef: hareket >= 4,5 · duran kare <= %3 · parlaklık 135-150 (`motion_stats.py VIDEO`). İlk 3 saniyenin hareketi de >= 4 olsun.
- Zemin sade ve tek renge yakın; hayvan zeminle zıt renkte ve kadrajın en az yarısı. Vinyet ve koyu filtre yok.
- Kamera hep hareket eder; hızlı hayvanda hız yazıyla değil, görüntüyle anlaşılsın.
- Yiyen hayvanda ağız gerçekten açılır. Yüz ve gözler kameraya döner, tüy gözü kapatmaz.
- **Kapak:** bitmiş gerçek hayvan, temiz zemin. Referans hesap yazısız kullanıyor; bizim arı kapakları yazılıydı.

## 5. Yapım sırası (arıdaki gibi)
1. Hayvan + ayet + 6-7 halka + kaynaklar -> sahibine kısa plan.
2. Model: Sketchfab'da **CC BY**, parçaları ayrı model en hızlısı (eklemler ve uçuşan parçalar bedavaya gelir). NC lisans olmaz. Model sahibi caption'da yazılır. İndirmeyi sahibi yapar (GLB, "original format"), release olarak yüklenir.
3. İlk 6 saniyenin taslağı + 3 tam kalite kare -> onay.
4. Küçük boy (360x640) film taslağı YOK (sahibin kararı, 27 Aralık: son render kadar oyalıyor). Her sahneden 5-8 kareyi 360x640'ta kendin kontrol et, sonra doğrudan tam kalitede render al. Beğenilmeyen sahne tek başına yeniden render edilir (sahne = ayrı kare aralığı).
5. Son render GitHub'da (`render-work` dalı, `render/job.env`): 720x1280, 8-16 örnek, 24-40 dengeli parça. Arının tamamı 65 dk, 217 karelik ek 9 dk sürdü.
6. Birleştirme, ses, altyazı, logo (`make.py` / `make2.py`), ölçümler, konuşma tanıma, 1 sn aralıklı kare sayfası.
7. Sohbete gönder; onaydan sonra panele koy. Sahibine sesi dinlemesini hatırlat (ben duyamıyorum).
Yeniden kullanılacaklar: `stage.py` (çayır, masa, çiçek), `common.py` (kamera, ayarlar), `page.html` (altyazı, sayı, ayet, logo), `honey2.py` (sıvı), `plan2.py` (yalnız değişen kareler).

**Zaman kaybettiren hatalar:** "fast GI" ışığı öldürür, kullanma · göndermeden önce `py_compile` + burada 2 gerçek kare · başladıktan 2-3 dk sonra gerçekten çiziyor mu bak · boş sahne aç (`read_factory_settings(use_empty=True)`), yoksa küp kalır · üretilen sıvı yüzeylerde normalleri yeniden hesapla · parçadan parçaya değişen bir şeye göre konum verme · AgX turuncuyu somona çevirir, sarıya kaydır.

## 6. AI etiketi (27 Ara 2026 itibarıyla bildiklerimiz)
| Yapay sesli videomuz (2 Aralık kuralından sonra) | Etiket | Erişim |
|---|---|---|
| Kaş 3 Ara · Dört zikir 3 Ara · Eş bekleyenler 4 Ara · Seyyidü'l-istiğfar 5 Ara · A-Z 1 5 Ara | yok (webden bakıldı) | 1.512 · 1.196 · 3.680 · 1.410 · 1.497 |
| Deve 22 Ara (trial) · Arı 1 · Arı 2 | var | 136 · 151 · 174 |
| At 27 Ara (anahtar kapalı) | yok | 219 (23 saat) |
- **28 Ara güncellemesi:** at etiketsiz de takıldı, etiket sebep değil. 8 Ara'dan sonra yapay anlatımla ya da 3D ile geçen video yok; ayrıntı ve sınama planı `insights.md` son bölüm.
- (27 Ara'daki yorum) Yapay ses tek başına sorun değil; referans hesaplarda da ses yapay ve etiket görünmüyor. En belirgin fark etiket.
- Kanıt değil: etiketli üçü aynı zamanda 3D hayvan ve caption'ında "AI voice" yazan tek üç video. 10-11 Aralık'taki düşüşte etiketli gönderi de yoktu.
- Instagram'ın kuralı: gerçek sanılabilecek yapay ses/görüntü etiket ister; etiketsiz yakalanan gönderi önerilmez, tekrarı bütün hesabı etkileyebilir. Meta etiketin erişimi düşürmediğini söylüyor.
- Karar sahibinin: panelde "AI etiketi ekle" anahtarı (varsayılan kapalı). Her paylaşımdan sonra etiket durumunu ve ardından gelen 2-3 Reels'in erişimini buraya yaz.

## 7. Sıradaki hayvanlar için ayet adayları (metin `find.py`'den; 27 Ara'da kontrol edildi)
| Hayvan | Ayet | Kelime | Durum |
|---|---|---|---|
| Kuş (baykuş, gökdoğan, kırlangıç) | 16:79 | 19 | boş (67:19 kullanıldı) |
| Örümcek | 29:41 | 20 | boş; ayet bir benzetme, bağlamı doğru anlatılmalı |
| Karınca | 27:18 | 20 | boş |
| İnek / süt | 16:66 | 18 | boş |
| At | **100:1-6** (tilavet 23,7 sn) | 2+2+2+3+3+4 | panelde (27 Ara), `manual/2026-12-27-horse-100-1`, kaynak `samples/story_video/horse_built` |
| Fil | 105:1 | 8 | boş; ayet Fil Vakası'nı anlatıyor, yaratılışı değil |
| Genel (her hayvan) | 24:45 | 32 | boş, uzun |
| Balina | 37:142 | 5 | kullanıldı; Yunus (a.s.) kıssası |
Seçim ölçütü: **iskeleti bile siluetinden tanınacak iri bir hayvan** (küçük ve kuş/böcek gibi benzeşen gövdeler riskli), çocuk bile tanıyacak, tek bir inanılmaz sayısı olacak, ayet kısa olacak, uygun CC BY model bulunacak.

## 8. Yayından önce son kontrol
- [ ] İlk karede ne olduğu belli, 3 sn'de cümle bitti, 2-3 sn'de hayvan siluetinden tanınıyor, 5 sn'den önce sayı
- [ ] Hareket / duran kare / parlaklık hedefte (ilk 3 sn ayrıca)
- [ ] Konuşma-efekt farkı her yerde >= 10 dB
- [ ] "Allah did"den sonra <= 10 sn
- [ ] Ayet, meal, caption kaynakla birebir; model ve kâri yazılı
- [ ] Kapak sade; hesap adı görünüyor
- [ ] Hesap normal gidiyor (son 2 otomatik Reels >= 1.000)

## 9. At videosu (27 Ara 2026, sahibi onayladı)
- 71,4 sn; hareket 9,0 (ilk 3 sn 8,9), duran kare %1,7, parlaklık 131, -11,0 LUFS. "Allah did"den sonra 24 sn: 10 sn hedefinin üstünde, sahibi bilerek uzattı (her ayete ayrı sahne). Atlanma ve ortalama izlenmeyi arıyla karşılaştırırken bunu hesaba kat.
- Ayet sahneleri tefsire göre kuruldu (tablo: horse_built/BRIEF.md). Sınırlar: isimsiz süvari, bayrakta yazı yok, kan/ölüm/çığlık yok, düşman yüzsüz.
- Sahibinin geri bildirimi: ses genel olarak kısıktı (artık -11 LUFS); bütün filmin küçük taslağı gereksiz (kareleri ben kontrol ederim, doğrudan tam kalite render).
- Öğrenilen: hızlı kamerada kıvılcım gibi ince parçalar hareket bulanıklığıyla kalınlaşır, kamerayla birlikte taşı (`land.Sparks fol=`). Üç renkli gökyüzü geçişi sert çizgi yapar, `field.sky(soft=True)`.
- Panel sınırı 32 MiB: 71 sn için iki geçişli 3450k (iki geçişte `-g` aynı olmalı).
