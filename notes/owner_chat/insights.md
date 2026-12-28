# İstatistikler: altyapı, sınırlar, bulgular

Ayrıntılı haftalık analiz `notes/strategy.md`'de (analist her pazartesi günceller). Bu dosya sahibinin
sohbetinde öğrenilenleri toplar.

## Veri nereden geliyor

`scripts/insights.py` (GitHub `nightly.yml`, günde iki kez: 22:41 ve 10:41 UTC):
- `history/insights.json`: son 45 günün her paylaşımı (reach, views, likes, comments, saved, shares,
  Reels'te ortalama izlenme ve atlanma), hesap bloğu (takipçi, kitle dağılımı, çevrimiçi saatler),
  `manual_posts` (sistemin paylaşmadığı, sahibinin elle paylaştığı gönderiler; hesabın medya listesinden),
  `followers_check` (aşağıda).
- `history/account_daily.jsonl`: 20 Ekim 2026'dan dünkü güne her Instagram günü (Pasifik saati gece
  yarısından gece yarısına) tek başına: follows, unfollows, reach_total, reach_followers,
  reach_non_followers, views_total, accounts_engaged. Son 7 gün her çalışmada yeniden ölçülür.
- `history/followers.jsonl`: her çalışmada takipçi sayısı ve okuma zamanı.
- `history/story_insights.jsonl`: Story'ler (24 saat içinde okunabiliyor).

## 10 Kasım düzeltmesi (sahibinin fark ettiği hata)

Eski kod günü `since = gece yarısı, until = ertesi gece yarısı` diye istiyordu; Instagram `until`'in gününü
de dahil sayıyor, yani her gün ertesi günü de içeriyordu (3 Kasım "100 takip" = 46 + 54). GitHub'da test
edildi (`insights-probe` dalı): `until = ertesi gece yarısı − 1 sn` Instagram'ın kendi günlük serisiyle
(reach, follower_count) her gün birebir aynı. Kod düzeltildi, 20 Ekim'den beri bütün günler yeniden çekildi.
Gönderi bazlı sayılar etkilenmedi.

**Kalıcı kontrol (`followers_check`):** her takipçi sayısı okuması, o güne kadarki net takipten çıkarılınca
"20 Ekim öncesi takipçi" için bir aralık verir; bütün aralıklar ortak bir sayıda kesişmeli (şu an 51–55) ve
her gün Instagram'ın günlük serisiyle aynı olmalı. Tutmazsa nightly açık sorun kaydeder ("Hesap
istatistikleri tutarsız"). Analist kuralı: `followers_check.ok` false ise hesap düzeyindeki sayıları yazma.

**Neden ders:** ilk analizde ve analist raporunda API sayıları hiç sağlaması yapılmadan kullanıldı; analist
aynı cümlede "121 → 335 takipçi" ve "net +398" yazmıştı. Bir sayıyı yazmadan önce onu doğrulayan başka bir
sayıyla karşılaştır.

## Bilinen API sınırları

- Instagram API bir günün takip sayısını ancak gün bitince veriyor ("bugün" 0 döner); uygulamadaki canlı
  "net takipçi" API'de yok. Canlı olan tek şey toplam takipçi sayısı: günlük net = gün sonu − gün başı.
  Kesin günlük net / kesin başlangıç için takipçi sayısını gece yarısında okumak gerekir (öneri, onay bekliyor).
- Veri 20 Ekim'de başlıyor: ilk gönderi Instagram saatiyle 20 Ekim 17:26 (İstanbul 21 Ekim 03:26);
  12–19 Ekim her şey 0.
- Reels başına `follows` / `profile_visits` dönmüyor; `reposts` hiç dönmüyor.
- Instagram'ın "ses kullanılamıyor" uyarısıyla arşive alınan gönderinin istatistiği boş (49:12, 6 Kas).

## Bulgular (11 Kasım'a kadar)

- **Büyüme tamamen keşiften:** erişimin ~%99'u takipçi olmayanlardan. Takip, erişimle birlikte artıyor
  (günlük takip ↔ takipçi-dışı erişim korelasyonu 0,89); 1.000 takipçi-dışı erişim başına ~4,1 takip.
- Takipçi: 26 Eki 58 → 2 Kas 121 → 9 Kas 335 → 11 Kas 447. 1-7 Kasım net +202 (önceki hafta +57).
- **Format:** fotoğraf gönderileri ~0 (30 Ekim'de bırakıldı); carousel üç denemede de 50 erişimin altında
  (10 Kasım'da kapatıldı); hadis Reels'i ayet Reels'inin ~%30'u (reel-us 10 Kasım'dan beri ayet).
- **Elle quiz'ler:** Guess the Surah aynı yaştaki ayet Reels'inin ~1,8 katı erişim aldı; yorum ve
  takip/görüntüleyen oranı en yüksek format (ikinci quiz %0,99). Trivia zayıf (~1.100 erişim). Tesbih en
  yüksek kayıt ve paylaşım (47 / 31) ama atlanma yüksek. Sesli mesaj 17:32: 1. günde 2.320 erişim, 32 kayıt,
  17 paylaşım (iyi).
- **Konu:** tanınan kısa sureler (Nâs, Felak, Kevser), peygamber duaları, günlük hayata dokunan pratik ahlak
  ayetleri (49:6 haber doğrulama, 17:23) en iyi; soyut ahlak hadisleri en zayıf.
- **Saat:** slot farkları küçük; takipçilerin çevrimiçi saati belirleyici değil (erişim takipçi dışından).
- **Kâri:** Alafasy en iyi (atlanma en düşük); Abdul Basit en zayıf.

## İstatistik panosu (artifact)

"Halal Algorithm Insights" — https://claude.ai/artifact/KZ1WE7TDMVcAPgXY38X1wx. Dashboard türünden;
veri kümeleri dosya olarak artifact'a yüklü (`Artifact` publish `asset: true` ile yükle, sonra
`ArtifactData` ile `datasets/<id>` → `source.url` güncelle; her yazımda `edit` ve `updated` damgası).
Veri kümeleri: `account`, `audience`, `daily` (10 Kas düzeltilmiş veriyle), `manual`, `online`, `reels`.
Hazırlama betikleri `notes/owner_chat/dashboard/`: `series.py` (git geçmişinden her gönderinin zaman içindeki
okumaları) → `build.py` (gönderi satırları, 24. saate enterpolasyon) → `analyze.py` (`res.json`: format,
kategori, slot, kâri karşılaştırmaları). Artifact'ın sayfası ve veri kümesi tanımlarının son hali
`dashboard/docs/` içinde (`files_index.html.json` = sayfa).

## Trial Reels bizde erişimi kısıyor (24 Ara 2026)
Dört trial Reels: SubhanAllah koşusu 114, Rajab 115, deve 137 görüntüleyen; kaş videosu ~1.480 (33 paylaşım, 26 kayıt). Hepsi %100 takipçi dışı.
Aynı günlerin 45 normal ayet Reels'i: en düşük 1.088, ortanca 1.267, izleyicinin %97'si zaten takipçi dışı. Deveden bir saat sonra çıkan normal Reels (92:5-7) 1.512 kişi.
- Fark takipçi izlenmesinden gelmiyor (normal Reels'te takipçi payı %3): normal Reels ~1.100 takipçi dışı kişiye ulaşıyor, trial ilk ~115-140 kişide kalıyor.
- Trial'dan çıkan tek video paylaşılan videoydu. Deve: atlanma %48 (normal ortanca %71), 0 paylaşım, 1 kayıt.
- Örnek sayısı az (4); normal olsaydı kesin tutardı denemez, ama tabanı ~1.100 olurdu. Güçlü videoyu trial paylaşma. Trial ile normali birbirine kıyaslama.
- Örnek hesap @barakahraaz 87,8 bin takipçili; "Build a camel" 3,3 Mn, Urducası 8 Mn, ama öbür videolarının çoğu 35-115 bin.

## @senyapmadin incelemesi (25 Ara 2026)
Aralık 2026'da açılmış Türkçe hayvan sayfası, 2 Reels, ~7.700 takipçi. Zürafa (23 Ara 17:12 UTC, 65 sn): 739 bin görüntülenme, 27,6 bin beğeni, 6.065 gönderme.
Deve (24 Ara 16:01 UTC, 69 sn): 21 saatte 945 bin, 43,2 bin beğeni, 9.693 gönderme (%1,0). Kurgu bizim deveyle aynı; sonunda 88:17 meali var, tilavet görünmüyor.
- Gelir: biyografide Shopier linki, 499 TL "Blender ve Claude ile film rehberi" (satıcı dijitalakcin). Araçları bizimkiyle aynı: Blender + Claude, ses ElevenLabs.
- **Önceki tahminim yanlış çıktı:** "aynı konuyu günler sonra paylaşmak" engel değil; bu deve bizimkinden iki gün sonra çıktı ve patladı.
- Bizden farkları: (1) profilde normal paylaşım, bizimki trial; (2) Türkçe (@barakahraaz'da da Urduca deve 8 Mn, İngilizcesi 3,3 Mn);
  (3) ilk saniyede kemikler havadan düşüp birleşiyor ve cümle merakla başlıyor; (4) sürekli hareket (sahne ortalaması 3,1 ve 4,6 sn, kesme sayısı bizden fazla değil; ayrıntı senyapmadin_analysis.md), ekranda büyük sayı ve esprili nesneler
  (50 derece, 35 KG, SU YOK, terlik, küvet); (5) sayfanın tek konusu hayvanlar; (6) caption "sıradaki hayvan hangisi olsun?" diye bitiyor.
- Hangisinin belirleyici olduğu bilinmiyor. Denenecek: sıradaki hayvan videosu daha güçlü giriş ve bu yoğunlukla, normal Reels olarak.


## Arı Reels'i ve ikinci "kapı kapalı" penceresi (26 Ara 2026)
Arı (25 Ara 19:34 UTC, normal Reels): 12,6 saatte 215 görüntülenme, 170 kişi (%76 takipçi dışı), 4 beğeni, 2 kayıt, 1 gönderme.
Atlanma %34,4: elimizdeki 251 Reels'in en düşüğü (normal ortanca ~%72). Ortalama izleme 15,8 sn.
- **Yalnız arı değil:** ondan sonraki 21:107 (26 Ara 01:27) 6,8 saatte 164 görüntülenme / 130 kişi. Arıdan 1,5 saat önceki 17:30 ise 8,7 saatte 1.128 kişi.
- **Aynısı 10-11 Aralık'ta oldu (S-028):** 10 Ara 17:58 - 11 Ara 17:58 arası 5 ayet Reels'i 163-181 kişide kaldı, 12 Ara 01:26'da kendiliğinden düzeldi. O gönderiler sonradan toparlanmadı.
- **"Kur'an olduğu için önerilmiyor" veriye uymuyor:** 12-25 Ara arası 55 otomatik ayet Reels'inin en düşüğü 1.076, ortancası 1.235 kişi, ~%97 takipçi dışı.
- Hesap Durumu (web, 26 Ara): üç başlık da yeşil. Tetikleyen bulunamadı (paylaşım sayısı, atlanma, konu iki pencerede de olağan).
- @senyapmadin'in 3. videosu (gökdoğan, 25 Ara 16:01 UTC) 16 saatte 18,1 B; aynı saatte çıkan devesi 21 saatte 945 B idi. Genel dağıtım sorunu mu bilinmiyor; @haramain_info'da belirgin düşüş yok.
- **AI etiketi:** arı ve devede "AI içeriği" var (hesap eklemiş; script eklemiyor). Instagram 2 Ara 2026'dan beri etiketsiz gerçekçi AI görüntü/ses içeren gönderiyi önermiyor, tekrarında bütün profil etkilenebiliyor; etiketli olan cezalandırılmıyor (Instagram'ın beyanı). Yapay seslendirmeli videolarda etiket açık kalsın. Rajab, evlilik ve seyyidü'l-istiğfar videolarında etiket yok.
- Plan (sahibinin onayıyla): kapı açılınca (iki otomatik Reels 1.000'i geçince) arıyı yeni giriş ve kapakla yeniden paylaşmak.
- **"Yüksek erişimli videodan sonra düşüyor" tahmini sınandı, tutmadı (26 Ara):** 3 Kasım'dan beri 4.500'ü geçen 6 Reels var (3 Kas 5,7 B; 11 Kas 10,1 B; 15 Kas 4,6 B; 18 Kas 8,2 B; 10 Ara 7,9 B; 17 Ara 13,5 B). Yalnız 10 Aralık'takinin ardından pencere geldi, onda da araya normal bir Reels (1.247) girdi. 17 Aralık'takinden sonraki 8 Reels 1.119-1.490. 25 Aralık penceresinden önce yüksek video yok (son 6 Reels en çok 1.235).
- AI etiketini arıya sahibi ekledi (26 Ara söyledi). Etiketli iki videomuz da ~150'de kaldı, ama deve trial'dı, arı pencereye denk geldi; deveden 1 saat sonraki etiketsiz Reels 1.537, arıdan sonraki etiketsiz Reels de takıldı. Etiketin etkisi ayrılamıyor; arının normal günde etiketli tekrarı bunu gösterir. @senyapmadin (gökdoğan, deve) ve @barakahraaz (deve) videolarında webde etiket görünmüyor.
- **Saat ve sıklık sınandı, ikisi de açıklamıyor (26 Ara):** 19-20 UTC'deki eski elle Reels'ler normal (14 Kas 19:46 2.135; 16 Kas 19:33 2.096; 18 Kas 19:08 2.066). Bir öncekinden 1-2 saat sonra çıkan 16 Reels'in ortancası 1.359, 6-9 saat sonra çıkan 78'inki 1.356. Aralıkta, önceki 24 saatteki gönderi sayısına göre ortanca: 3 → 1.282, 4 → 1.229, 5 → 1.348, 6 → 1.270. Haftalık: en sık paylaştığımız 9-22 Kasım (günde 5+) en yüksek (~1.700), şimdi günde 4 ile 1.235. Slotlar arası fark yok (1.236-1.271). Günde 1-2 Reels hiç denenmedi, onu bu veri söyleyemez.
- **Kısıtlama 26 Ara sabahı kalktı:** 21:47 (07:19 UTC) 2 saatte 1.369, 3,6 saatte 1.391 görüntülenme. Arının yeni girişli hâli panele kondu (2026-12-26-bee-16-68-v2).
- **Saat dilimi şüphesi (düzeltilmedi, sahibinin onayı gerekir):** `online_followers_by_utc_hour` büyük olasılıkla UTC değil Pasifik saati. Takipçi ülkelerinin uyanık olduğu saatlerle uyumu UTC sayılınca 0,08, Pasifik sayılınca 0,69. Öyleyse zirve 05-11 UTC değil 13-19 UTC'dir (686'ya karşı 11 UTC'de 604); strategy.md'deki "takipçi en az 14-20 UTC'de çevrimiçi" yorumu tersine döner.
- Elle paylaşım için 13-17 İstanbul (en uzun boşluk 10.20-18.30 arası) iyi: 16 örnekten sonraki otomatik Reels'lerin hiçbiri düşmedi.

## Arı 2 de takıldı: tesadüf değil (27 Ara 2026)
**Düzeltme:** 26 Ara'daki "arı kısıtlı zamana denk geldi, saat/sıklık/etiket açıklamıyor" yorumu yanlış çıktı. İki seferde de sıra aynı: arı takılıyor, ardından gelen ayet Reels'leri takılıyor, 6-13 saat içinde kendiliğinden açılıyor.
- 25 Ara 19:34 arı 1: 219 görüntülenme -> 26 Ara 01:27: 185 -> 07:20: 1.434 (açık).
- 26 Ara 12:34 arı 2: 211 (171 kişi, 5 beğeni, atlanma %40,4) -> 15:27: 169 -> 18:04: 220 -> 27 Ara 01:30: 1.272 (açık).
- 256 Reels içinde 250'nin altında kalan 13: üç deneme (trial) Reels'i (114, 115, 136), 10-11 Ara'daki 5 ayet, iki arı ve onları izleyen 3 ayet. 10-11 Ara'da arı ya da bilinen etiketli gönderi yoktu, o pencere hâlâ açıklanmadı.
- Hesap Durumu temiz, "takip etmeyenlere önerilebilir" yazıyor.
- **En güçlü şüphe (kanıt değil): AI etiketi.** publish.py etiketi göndermiyor; sahibi yayından sonra elle ekliyor, video bir süre etiketsiz yapay sesle yayında kalıyor. API'de `is_ai_generated` (22 Haz 2026) var, yalnız kapsayıcı oluşturulurken verilebiliyor, sonradan eklenemiyor. Etiketli üç videomuz da ~150'de kaldı (biri trial).
- Format değil: @senyapmadin'in 26 Ara videosu 14 saatte 641 B, gökdoğan 52,8 B.
- **Etiket zamanlaması şüphesi zayıfladı (27 Ara, sahibi):** etiketi iki arıda da paylaşır paylaşmaz, 0 görüntülenmedeyken ekledi. Geriye etiketin kendisi, yapay ses/içerik ya da ilk izleyicinin zayıf tepkisi (beğeni ~%3) kalıyor; hangisi olduğu bilinmiyor.
- **Panelde "AI etiketi ekle" anahtarı var (27 Ara, sahibi istedi):** elle gönderilerde, varsayılan kapalı; belgeye `ai_label` yazar -> `manual_post.py enqueue --ai-label` -> publish.py `is_ai_generated=true`. API'nin parametreyi tanıdığı kapsayıcıyla sınandı (hiçbir şey paylaşılmadı).
- **Deve yeniden paylaşılmasın:** kendi ölçümümüzde zayıf (hareket 1,56'ya karşı 4,84; duran kare %16'ya karşı %3; parlaklık 107'ye karşı 148; kuyruk 13,6 sn; bkz. animal_videos/reference_senyapmadin.md). Zayıf videoyla yapılan sınamanın sonucu yorumlanamaz.
- Yeni öneri yaparken önce ilgili analiz dosyasına bak; öneriyi ona dayandır.
- Arı üçüncü kez paylaşılmasın.
- **Yapay ses sorun değil (sahibi haklı, 27 Ara):** 2 Aralık kuralından sonraki beş yapay sesli, etiketsiz videomuz 1.196-3.680 kişiye ulaştı; etiketli üçü 136-174. Sessiz sürüm önerisi geri çekildi. Ayrıntı: `animal_videos/README.md` bölüm 6.

## At da takıldı, etiketsiz: etiket sebep değil (28 Ara 2026)
**Düzeltme:** 27 Ara'daki "en güçlü şüphe AI etiketi" tutmadı. At (27 Ara 13:34 UTC, `ai_label` kapalı, yayında etiket görünmüyor) 3,5 saatte 188, 13 saatte 216, 23 saatte 219 kişi (284 görüntülenme). Etiketli deve/arı 1/arı 2: 137/151/174. Aynı bant.
- İzleyici tepkisi tek başına açıklamıyor: atlanma %37 (haftanın ayet Reels'i %74), ortalama izleme 21 sn, gönderme %3,7 (ayet ~%0,6). Zayıf yanları: beğeni %5,5 (ayet ~%7,6), 0 yorum, 0 takip.
- Resmî kısıt görünmüyor: görüntülemelerin %78'i takipçi dışı (öneriye girmiş, ilk ~170 yabancıdan sonra genişlememiş); Hesap Durumu'nda üç başlık da yeşil (28 Ara).
- Attan sonraki ayet Reels'leri takılmadı (16:72 1.574, 58:10 1.591, 42:43 1.415, 3:200 5,5 saatte 1.189 görüntülenme). Yani "elle video ardından gelenleri düşürüyor" kuralı da kesin değil; S-034'teki "aynı video iki kez" açıklaması atı açıklamıyor.
- **Ayrım çizgisi 7-8 Aralık.** 3-7 Ara'da yapay sesli/elle videolar geçti (1.196-3.692). 8 Ara'dan beri 7 elle paylaşımın 6'sı 114-219'da kaldı; geçen tek video Guess the Surah (21 Ara, 1.150: tanıdık şablon, yapay ses yok, 3D yok).
  | 8 Ara'dan beri | 3D | yapay ses | trial | kişi |
  |---|---|---|---|---|
  | SubhanAllah koşusu 8 Ara | var | yok | evet | 114 |
  | Rajab 10 Ara | yok | yalnız Arapça dua (SILMA) | evet | 115 |
  | Guess the Surah 21 Ara | yok | yok | hayır | 1.150 |
  | Deve 22 Ara | var | var | evet | 137 |
  | Arı 1 / Arı 2 | var | var | hayır | 151 / 174 |
  | At 27 Ara | var | var | hayır | 219 |
- "Yapay ses sorun değil" sonucu yalnız 3-7 Ara videolarına dayanıyordu; 8 Ara'dan sonra yapay İngilizce anlatımla geçen video yok. İki şüpheli kaldı: 3D görsel/konu uyumsuzluğu ve yapay ses. Bugünkü veri ikisini ayıramıyor.
- Etiketin faydası ya da zararı görülmediğine göre yapay sesli videolarda açık kalması daha güvenli (etiketsiz tekrarında bütün profil önerilerden çıkabiliyor).
- **Önerilen sınama (sahibine soruldu):** (A) atın son bölümü, 100:1-6, yalnız tilavet: 3D var, yapay ses yok. (B) A-Z quiz yeni bölüm: yapay ses var, 3D yok. İkisi de sonuçlanmadan yeni 3D hayvan filmine başlanmasın.

