# Video yapım rehberi (elle yapılan Reels)

Sahibinin bu formatlarda verdiği bütün geri bildirimler ve teknik boru hattı. Yeni bir video yapmadan önce
oku; aynı hatayı ikinci kez yapma.

## Genel çalışma şekli

1. **Örnek video geldiyse önce incele.** Claude in Chrome ile Instagram linkini aç; `video` elemanını
   durdurup (`v.pause(); v.currentTime = X`) ve video alanını `zoom` ile yakınlaştırarak 6-10 kare al.
   Açıklama metni `meta[property="og:description"]`'da (kaynak, hadis numarası burada yazıyor). Süre:
   `v.duration`. Sahnelerin kurgusuna, kamera açısına, derinliğe (bulanıklık), karakterlerin nasıl
   çizildiğine, yazı kartlarına dikkat et. Gerekirse sahibi istemeden tekrar aç ve bak.
2. **Uyarla, kopyalama.** Fikir ve sahne akışı aynı, görsel dil bizim: koyu yeşil (#0b1a17 / #10241f),
   altın (#e8c66a), fildişi (#f6efdc); EB Garamond (İngilizce), Marcellus (etiketler), Amiri (hadis Arapçası
   ve ﷺ), KFGQPC Hafs (Kur'an); hepsi `assets/fonts/`.
3. **Belirsizlik varsa başlamadan sor** (metin kapsamı, ses, format, plan). Önerilen seçenek başta.
4. **Metin:** ayet/hadis yalnızca kaynaktan (`scripts/content.py get`). Uzun hadiste sahibine hangi kısmın
   kullanılacağını sor; kısmı kelimesi kelimesine kullan. Bizim cümlelerimiz (giriş sorusu, kapanış sorusu,
   yönlendirme) hadis metninden ayrı biçimde gösterilir.
5. **Önce kareleri kontrol et**, sonra tam render. Tam render'dan sonra bağımsız doğrulayıcı alt ajan:
   metin kaynakla birebir mi, Arapça harf harf aynı mı, vurgu sesle senkron mu, Peygamber gösterilmiyor mu.
6. **Süre:** render'ı arka planda çalıştır (Bash `run_in_background`), süreyi önceden ölç (birkaç kare) ve
   sahibine söyle. Kare başına ~0,3 sn hedefle; daha yavaşsa önce hızlandır (aşağıda).

## Ortak teknik boru hattı

- **Render:** HTML/SVG/CSS sayfası, Chromium'da Python Playwright ile kare kare (`window.render(t)` →
  `page.screenshot(jpeg)` → ffmpeg image2pipe, 30 fps, 1080×1920, libx264 veryfast crf 19, AAC 160k).
  Ortamda Playwright ve Chromium hazır (`playwright install` yapma).
- **Hız:** her karede yüzlerce SVG elemanı + filtre (blur) çok yavaşlatır (Muâviye'de 30 dakikayı geçti).
  Kıpırdamayan katmanları bir kez PNG'ye çizip her karede `<image>` olarak kullan (`window.prepLayer`,
  `muawiya_muslim537/page.html`), görüntü yolları mutlak olsun (`Path.resolve()`), kayıttan önce her çekimi
  bir kez gösterip resimleri yüklet. `innerHTML` ile her karede yeni `<image>` yaratma (her karede yeniden
  çözülür); sabit eleman tutup yalnızca `transform` değiştir.
- **Kur'an tilaveti:** `audio-fetch.yml` (everyayah + quran-align kelime zamanları) → `drafts-audio` dalı.
  Kelime zamanları: Alafasy, Sudais, Abdul Basit, Husary, Minshawi, Shuraym, Shatri, Hani Rifai, Tablawi.
  Varsayılan kâri: **Alafasy** (sahibi tercih etti). Hizalama `[w, w+1, start_ms, end_ms]` (0 tabanlı).
- **İngilizce TTS (ücretsiz):** Kokoro-82M (Apache-2.0), GitHub Actions'ta çalışır (sandbox modeli indiremez).
  Ses: **bm_george** (İngiliz erkek, sahibi seçti), hız 0.95. Kod: `samples/tts/make_tts.py`, workflow
  `samples/tts/tts-work.yml.txt`. Çalıştırma: `tts-work` dalında `tts/script.json`'u değiştir ve push et
  (workflow yalnızca o dalda, push ile tetiklenir) → çıktı `tts-out` dalına (`hook/body/note/outro .wav + .json`,
  kelime başlangıç/bitiş zamanlarıyla). Actions "artifact" indirme proxy'de kapalı, o yüzden dala yazılıyor.
  `script.json`: `words: [{d: ekranda görünen, s: okunan}]`; okunuş düzeltmeleri yalnızca `s`'de
  (ﷺ → "peace be upon him,", "Abu Ad-Darda'" → "Abud Darda", "b." → "ibn", "Qur'an" → "Quran").
  Ekranda metin kaynakla birebir kalır. Kokoro token'ları ekrandaki kelimelere sırayla eşlenir ve script
  harfleri karşılaştırarak bunu doğrular.
- **Kelime vurgusu (karaoke):** altyazı 4-7 kelimelik parçalar (cümle/virgül sonunda böl, `b.` gibi
  kısaltmada bölme); okunan kelime altın kutu, koyu yazı. Giriş ve kapanış soruları da kelime kelime vurgulanır
  (sahibi istedi: "izleyiciyi başta kaçırmamak için").
- **ﷺ:** Garamond'da bu karakter yok; tarayıcı bozuk bir yedek gösteriyor. Amiri ile, 1,5 em, altın renkte.
- **Kaynak kontrolü:** veri setimizde birçok hadisin sonundaki kapanış tırnağı/noktası eksik. Ekranda sonu
  görünen bir hadiste sunnah.com metniyle karşılaştır (sunnah.com doğrudan açılmıyor; WebSearch sonucu
  linkini WebFetch ile ya da dev.ihadis.com). Buhârî 1968'in sonu `"Salman has spoken the truth."`.
- **Logo kapanışı:** `samples/logo_draw/frames_800/059.png` (son kare). Resmin üstünde ~148, altında ~140 px
  boşluk var; kırpmadan koyarsan logo aşağıda kalır (sahibi fark etti). Kırpılmış kutu kullan
  (`muawiya_muslim537/page.html` → `#logo`).
- **Sonradan düzeltme:** sadece son kısım hatalıysa tamamını yeniden çizme: `make.py <out> <bitiş> start=<sn>`
  ile o kısmı render edip ffmpeg `trim + concat` ile birleştir (11 Kasım'da logo hatası böyle düzeltildi).

## Format: Guess the Surah / Trivia / 99 Names

Komutlar ve set dosyaları: `samples/README.md`. Skill: `quran-quiz-reels`.
- Guess the Surah sırası ORTA, KOLAY, ORTA, ZOR; cevap şıklarının yerini değiştir; video 100 sn'yi geçmesin
  (uzun ayetler süreyi hızla şişirir: 39:53 tek başına ~29 sn sürdü).
- Ayet sureyi ele vermemeli: sure adının ya da bilinen adının kelimesi yok (Al-Mulk = "Tabarak"), surenin
  meşhur açılışı değil. Aynı surenin sonraki ayeti olur.
- Çeldiricileri benzer temalı/komşu surelerden seç (ör. 54:17 için Ar-Rahman; tekrar eden ayet).
- Kullanılmış ayetler: `content_log.md`.

## Format: sesli mesaj (Al-Isra 17:32) — `samples/voice_note/`

Yapı (örnekteki yapı birebir korunur, sahibi bunu istedi): HIM 12:46 AM / HER 12:47 AM iki panel →
sohbet ekranı (unknown, Active now) → ayetin sesli mesaj olarak kaydı → gönderildi → sohbet kararır → kapanış.
Sahibinin geri bildirimleri (hepsi uygulandı):
- Logonun tamamı kullanılsın (yarım değil); HER panelindeki çerçevede `logo_crop.png`.
- Mesaj gönderme animasyonu, oturuş (yatak kenarında oturuyorlar), saç tek parça, saksı düzgün.
- Kapanışa doğru sohbet penceresi kararıp tekrar aydınlanmasın (kararma katmanı geri açılmaz).
- Yazma sesi yazı bitince durmalı: harf başına bir tık, yazı bitince ses yok.
- Balon gönderilince sağ üst köşeye kaybolmasın: **balon kalbe dönüşüp kızın telefonuna uçsun** ve orada
  kaybolsun; iki mesajda da. İlk sahnede de animasyonlu.
- **Kalp kırmızı** (#e0353f). Kalp mesajın son karakteri olarak yazılsın; aynı kalp bildirimde ve sohbette.
- İkinci balon ilkiyle **aynı noktada** çıksın; uzun metin iki satıra bölünsün ("Can we talk tonight?" /
  "Just us ❤"), balon yukarı doğru büyür, kuyruğu yerinde kalır.
- Kâri Alafasy. Meal okunurken vurgu: okunan Arapça kelimenin İngilizce karşılığı altın, okunmuşlar fildişi,
  gelecekler soluk. Eşleme Arapça kelime başına İngilizce kelime listesi (bitişik olmayabilir: إِنَّهُۥ →
  "for it … indeed", كَانَ → "is").
- Meal sonuna nokta eklemek gibi küçük "düzeltmeler" bile yapılmaz (doğrulayıcı yakaladı).

## Format: hikâye videosu, çizim sahneler + TTS (Buhârî 1968) — `samples/story_video/salman_bukhari1968/`

Akış: giriş sorusu (bizim, kelime vurgulu) → hadis metni birebir, sahnelere bölünmüş (kardeşlik, kapıdaki
ziyaret, yemek "I am fasting", gece "uyu" ×2, seherde birlikte namaz, Selmân'ın sözü, Ebü'd-Derdâ'nın mescide
gidişi; Peygamber gösterilmez) → kapanış sorusu → logo.
Karakter çizim kuralları (sahibinin geri bildirimleri, sırasıyla):
- **Yüzsüz**, düz çizim; karakterler **yandan** (profil) duruyor, yüzleri kameraya dönük değil.
- **Sakal:** top sakal değil; ilk kalın sakal biraz inceltilip yüze oturtuldu: kulak hizasından çene hattı
  boyunca çeneye, yüz elipsine kırpılmış (`clipPath`), başın arkasında sakal yok. Önden görünüm gibi
  (yüzü saran halka) çizme. "Sadece ince çizgi" de çizme. Doğru hali `page.html` → `BEARD()`.
- Saç çizilecekse ona da dikkat (şimdilik türban/sarık kapalı).
- Türbandan sarkan parça türbana ve başa **yapışık** olmalı, arada boşluk olmamalı.
- Cübbenin önünde **boylu boyunca beyaz şerit olmasın** (içteki entari şeridi kaldırıldı).
- **Ten rengi** biraz koyu (#a87a52, #97683f) + yüz çevresinde hafif koyu kontur; bej duvarlarda karışmasın.
- Yatan karakterde baş, ayaktakiyle aynı baş/türban/sakal çiziminin yan yatırılmış hali (türban başta kalır).
- Her karakter **ilk göründüğünde** başının üstünde küçük isim etiketi (Marcellus, koyu yeşil hap), birkaç
  saniye sonra kaybolur; sonraki sahnelerde tekrar yok.
- Kapanış alıntısı: hadisin sonunda kaynaktaki kapanış tırnağı olmalı.

## Format: hikâye videosu, cemaat sahneleri + Arapça kartlar (Müslim 537) — `samples/story_video/muawiya_muslim537/`

Akış: giriş sorusu → hadisin namaz kısmı (Muâviye'nin anlatımı, "…or words to that effect." ile biter),
çekimler: geniş açı → Muâviye'ye yakın (isim etiketi; hapşırma) → "يَرْحَمُكَ اللَّهُ" → başların ona
döndüğü çekim → ellerin uyluğa vurduğu yakın çekim → namaz biter, öne doğru ışık → kartlar: "مَا رَأَيْتُ
مُعَلِّمًا…" (öğretmen cümlesi), مَا كَهَرَنِي / وَلاَ ضَرَبَنِي / وَلاَ شَتَمَنِي (scold / beat / revile sırayla
yanar), "إِنَّ هَذِهِ الصَّلاَةَ…" → bizim cümle "Look at the three things he did not do." (üç fiil kartı tekrar)
→ kapanış sorusu "When you correct someone's mistake, how will they remember that moment?" → logo.
Metin, Arapça, ses ve senkron bağımsız doğrulayıcıdan geçti (11 Kas).

Sahibinin geri bildirimleri:
- Kişiler **arkadan ve hafif yukarıdan**: başın üstünde dikişli takke (kufi) ya da küçük sarık, altında koyu
  saç, geniş yuvarlak omuzlar; hiç yüz yok. Başını çevirenlerde yalnızca yanağın kenarı.
- Arkadan bakınca en önde imam olurdu; gösterilemez: **öndeki saflar uzaklaştıkça bulanıklaşıp sisin ve
  ışığın içinde kaybolmalı, saffın ucu hiç görünmemeli.** En yakındaki saf da hafif bulanık (alan derinliği).
- **Bütün çekimler aynı dünyadan** olmalı: yakın çekimde de Muâviye'nin önünde öne doğru uzanan çok sayıda saf
  görünmeli (sadece bir saf değil); başların döndüğü çekimde de saflar sonsuza gitmeli.
- El vurma: kolun tamamı yukarı-aşağı kaymasın (sıvazlama gibi görünür). Omuz ve üst kol sabit, ön kol
  dirsekten kalkar, hızla inip uyluğa vurur, kısa durur.
- Kapanışta logo ve yazılar ekranın ortasında olmalı.
- **11 Kas son hali (sahibinin referans karesine göre, onay bekleniyor):** saflar perspektifle bir noktaya
  daralmıyor; örnekteki gibi **yatay şeritler halinde üst üste** (her saf ~%7 küçük, sise karışıyor, aralarında zemin
  çizgisi). Kişiler normal yapılı: omuz ~1,5 baş genişliği (96 birim), gövde kısa (118), omuz omuza; başta takke +
  koyu saç. "Stare" kısmında sakal yok, sadece başın dönüşü ve kulak. Sahibi: "kişileri bu kadar geniş yapmana gerek
  yok, normal boyda kiloda olabilirler ama 3 metre olmasın." Kod: `page.html` → `personTop`, `world` (G, STEP, F, SP).
- **Ondan önceki deneme:** "3 metre boy" sorununun asıl nedeni saflar arası mesafeydi:
  ardışık iki saffın baş aralığı örnekte ~1,4 baş genişliği, bizde 3,6 idi. Şimdi `DZ = 0.12` (60 saf ufka kadar),
  kişiler omuz omuza (`SP = 222`), gövde ayakta biter (omuzdan +430), arkadaki saf `z = 0.7`'de (alçakta, bulanık),
  sis ve bulanıklık mesafeye (z) göre. Aşağıdaki not bu düzeltmeden önceki teşhistir.
- **Önceki teşhis:** son sürümde kişiler "3 metre boyunda" görünüyordu. Sahibi: "tek yapman gereken ufku
  düzeltmekti; ufuk düzelmiş ama başka şeyler bozulmuş." Nedeni: perspektif dünyasında (`world()`) kişi
  boyu (omuzdan ayağa ~520 birim × ölçek) satır aralığına göre çok büyük ve gövde aşağı doğru 1000 birim
  uzatıldı; yakın çekimde 1,6× zoom ile gövdeler upuzun görünüyor. Düzeltme yönü: önceki (beğenilen) karakter
  çizimini ve oranlarını koru (gövde kısa, omuzlar geniş, kişiler arası mesafe gerçekçi), sadece saf sayısını
  ve ufka doğru kaybolmayı bu tek dünyada sağla; satır aralığını kişi boyuna göre ayarla (önden arkaya bir
  sonraki saffın omuz çizgisi, öndekinin başının hemen üstünde kalmalı), gövdeyi ekran dışına taşacak kadar
  uzatma, yakın çekimde zoom'u Muâviye'nin omuzları ekranın altında kalacak şekilde ayarla. Örnek videonun
  geniş ve yakın çekim karelerine bakıp oranları karşılaştır. Çizimden önce birkaç kareyi sahibine gönder.

## Format: vaaz sesi + çizgi illüstrasyon (Şeyh Kişk "Ölüm" denemesi, 12 Kas) — `samples/story_video/death_kishk/`

**Deneme; kanalda paylaşılmaz** (Hadîsü's-Sûr zayıf/münker; sahibinin tek seferlik istisnası, bkz. README "Kaynak kuralı").
Örnek: tab.takhayal'ın Arapça aslı (https://www.instagram.com/p/DfSwENuBmbK/) ve TheTazkiyyahGuide'ın İngilizce kopyası.
Sahibi "bizimki de benzer olsun" dedi: aynı sahne akışı, bizim renkler (koyu yeşil zemin, fildişi çizgi, altın vurgu), kendi çizimimiz.
- **Ses yazıya dökme:** `samples/asr/` (faster-whisper large-v3, `asr-work` dalı → `asr-out`; sahibi onayladı). Sandbox modeli
  indiremiyor. Whisper Mısır vaazında birkaç kelimeyi yanlış duydu; Arapça videonun ekran yazısıyla karşılaştırıp düzelt.
- **Çeviri bizim;** örnek videonun altyazısı kopyalanmaz. Ayet satırları `find.py`'den birebir (make.py kontrol eder), ayet etiketi
  ses sırasıyla (Kişk 81:13'ü 81:12'den önce okuyor). Arapça kartlar kaynaktan **kelime konumuyla** kesilir (elle yazılan Arapça
  kaynakla eşleşmez, yazma).
- `lines.txt`: `başlangıç | metin ([vurgu]) | sahne | ayet`. Render iki paralel parça (2 çekirdek), ~10 dk; düzeltmede sadece ilgili
  aralık yeniden çizilip `trim + concat` ile eklenir.
- Künye: en sonda soluk, küçük ("Voice: … · Concept: @tab.takhayal"), sahibi istedi.

## Format: "Pray anyway" yukarıdan seccade animasyonu (13 Kas) — `samples/story_video/pray_anyway/`

Sahibinin seçimleri: **müziksiz ortam sesi**, **nötr eller** (cinsiyet belli değil), **kendi ifadelerimiz** (örneğin
"Pray it sleepy" kalıbı kullanılmadı), **zengin illüstrasyon** (yukarıdan oda, vakte göre ışık, bizim yeşil/altın seccade).
- Akış: 5 vakit (etiketli) + 4 ruh hali + "Pray. *Anyway.*" (ışık tek noktaya iner, ses kesilir) + hadis kartı + logo; 28,4 sn.
- Hadis kartı: metin `find.py`'den, `display_text`/`split_narrator` (yalnız tipografi); Arapça kelime konumuyla kesilir;
  son cümle altına döner. Kaynakta "Lying" büyük L ile; düzeltilmez.
- Ses: `sound.py` gürültü + sinüs sentezi (örnek ses yok, müzik/melodi yok), sahne başına oda sesi ve olaylar
  (titreşim, klavye, saat, kapı, anahtar, cırcır böceği, fincan, yağmur, gök gürültüsü, kuş, sayfa, tesbih). -18 LUFS.
- Render tek parça ~4 dk. Mushaf yere değil rahleye konur.

## Format: kelime kelime yanan ayet Reels'i (13 Kas) — `samples/word_reel/`

Sahibinin isteği: okunan kelime en parlak (ışıltılı), okunmuşlar altın, okunmamışlar soluk; meal eşleşerek yanar
("zinaya yaklaşmayın" sesli mesaj videosundaki gibi). Görünüm sistem şablonu v3'ün aynısı (`reels.plan` + `layers`).
- Set dosyası: `map` (her Arapça kelimenin İngilizce kelime numaraları; metin değişmez) ve `events` (duyulduğu sırayla
  her kelime, tekrarlar dahil). Kelime zamanları audio-fetch'in `align.json`'ından.
- **Kârinin geri dönüp tekrar okuduğu yerler** `align.json`'da boşluk olarak görünür (31:14'te 14,25-22,8 sn: Alafasy
  3-10. kelimeleri yeniden okuyor). Tekrarı MFCC + DTW ile bul (librosa; önce kelime aralıklarını boşlukta ara, sonra
  aralığı boşluğa hizala; tekrar eden kelimelerin süreleri ilk okumayla örtüşmeli). Bağımsız doğrulayıcıya `map` ve
  `events`'i kontrol ettir.
- Render ~1,5 dk (32 sn video).

## Format: ayet + tıp anlatısı animasyonu, İngilizce TTS (14 Kas) — `samples/story_video/kahf_turning/`

Sahibinin referansı: @ashabisuffetv Kehf 18:18 Reels'i (2:10, Türkçe). Sahibi **aynısını** istedi: anlatı orijinaldeki
gibi (köpek / sfenks pozisyonu dahil; benim kaynak uyarılarıma rağmen "Türkiye'de yaygın anlatı" diye), concept künyesi
yok, bizim normal kapanış (logo çizimi + THE HALAL ALGORITHM + FOLLOW), ses bm_george 0.95.
- Akış orijinalle aynı: kanca (yatan beden, oklar, X, kırmızı baskı noktaları) → yoğun bakım + EKG → sure başlığı + mağara →
  ayet kartı (Arapça 0-12. kelimeler + meal, kelime kelime) → "ونقلبهم ذات اليمين وذات الشمال" (Alafasy tilaveti, kelime kelime
  yanar) → neden? → doku kesiti (kemik/zemin, damar daralır, nekroz) → en temel kural + saat → köpek (باسط ذراعيه) →
  sfenks pozisyonu → yatak yarası oluşmaz → insanı koruyan dönüş / köpeği koruyan duruş + tilavet → logo.
- Türkçe anlatım asr-work (faster-whisper, `tr`) ile metne döküldü, cümle cümle İngilizceye çevrildi (`tts/lines.json`).
  Ayet meali ve "We turned them over on their right and left sides" / "stretching its forelegs" kaynaktan birebir.
- Görsel dil: koyu lacivert-yeşil zemin, Poppins Bold büyük harf, altın vurgu; yazılar konuşmayla aynı anda (kelime zamanlarından).
- Ses: anlatım + tilavet (aynı seviye), müziksiz oda sesi, sahne geçişi hışırtısı, EKG bip, -16 LUFS. Süre 2:35 (İngilizce uzun).
- Render: `python3 make.py <out>` (~7 dk), `--stills=t1,t2` kontrol kareleri. Tilavet: audio-fetch 018018 (`AUD` dizini).
- Sahibinin düzeltmeleri (14 Kas): arka plan bizim Reels zemini (`assets/reel_background.png`, sekiz köşeli yıldız deseni);
  altta sabit, soluk küçük logo + "THE HALAL ALGORITHM" (kapanış logosunda gizlenir); tilavet **Husarî**: Alafasy
  "الشمالِ"de durmadan devam ediyor, kesilince cümle yarım kalmış gibi duyuldu. 9 kâri tarandı (sessizlik analizi):
  bu ayette ۖ durağında yalnızca Husarî duruyor (Alafasy, Minşâvî, Tablâvî, Abdülbâsıt yalnızca رقود ve بالوصيد'de).
  **Kural:** ayetten parça keserken kârinin o noktada durduğunu (ardından sessizlik) kontrol et.

## Format: "Innocent habits blocking your rizq" (18 Kas) — `samples/story_video/rizq_habits/`

Referans: @reminders.in.frames (40 sn, 60 bin beğeni). Sahibi: bizim tasarım, cennet yeşili (Reels zemini + altın). Gece göğü, yıldızlar, ince serif yazı, 5 alışkanlık: başlık harf harf
yazılır, kırmızı çizgiyle üstü çizilir, altında kısa açıklama; küçük çizim dönüşür (kapı açılır, yağmur → ay, pencereler yanar,
filiz büyür, fener yanar); "Say instead" sözü altın renkte.
- Sahibinin kararları: referanstaki "Qur'an x:y" etiketli sözler ayet DEĞİL (65:3, 65:2-3, 4:32, 2:216 paraphrase). Sözler kaldı,
  altına kaynaktan birebir ayet cümlesi + numara eklendi (make.py substring kontrolü). Kapanış "Rizq isn't blocked because Allah
  withholds" 13:26 ile çeliştiği için Hud 11:6. Ses müziksiz ortam (gece, cırcır, kapı, yağmur, ışık, fener). Sahibi: yüksek "parıltı" sesi itici, yerine yumuşak hava sesi; başlık yazılırken klavye tuşu sesi.
- **Kural:** başka sayfadan uyarlarken ayet etiketli her sözü kaynakla karşılaştır; ayet değilse ayet gibi gösterme.
- Render: `python3 make.py <out>` (~4 dk), `--stills=...`. 57 sn, -21 LUFS.

## Format: "The Prophet ﷺ lost so much before 50" (19 Kas) — `samples/story_video/prophet_losses/`

Referans: @kulturselarsiv (70 sn, Türkçe, müzikli, seslendirme yok). Her kişi yaşa göre aşağı akan parlak bir çizgi (solda yaş
ekseni, baş satırı y=900); vefat edince çizgi biter, adı göğe yıldız olarak yükselir; 63'te Peygamberimiz ﷺ de yıldız olur,
yıldızlar takımyıldızda birleşir, "Of his seven children ONLY FATIMAH … six months", Enbiya 21:107 (find.py), bizim kapanış.
İngilizce, bizim yeşil zemin, ses müziksiz ortam + yıldız başına yumuşak "bloom". Siyer için sahibinin onayı var (README).
- Sahibinin düzeltmeleri (19 Kas): yıldızlar gerçek yıldız gibi ve parlak (4 uzun + 4 kısa ışın, renkli hale); "The Prophet" yerine
  "Prophet Muhammad ﷺ" (ﷺ Amiri fontuyla); arkada hafif yağmur (ilk deneme "karıncalı TV" gibi hışırdadı: 2. "rüzgarlı hışırtı", 3. tek tek sentez damlalar "yağmurla alakası yok"; **sentezle yağmur yapma**. Sahibinin onayıyla gerçek kayıt: Ylmir "Rain (loopable)" no. 4, OpenGameArt CC0, `rain_cc0_ylmir.mp3`, ayetin 46 dB altında, neredeyse duyulmaz (sahibi: önce "%90 kıs", sonra "neredeyse duyulmayacak kadar"; ayrıca tek geçişli loudnorm sessiz bölümleri yükseltiyordu, yerine sabit kazanç); tts-work dalının iş akışı `tts/fetch.txt`teki opengameart dosyalarını indirebiliyor), ayet okunurken yağmur yok; 21:107 Alafasy ile okunuyor, kelimeler
  okundukça yumuşak geçişle parlıyor (soluk altın → altın, okunan kelime parlak, parlama 0,35 sn gelir 0,7 sn söner); çizgi ayrılmaları yumuşak (kritik sönümlü yay + çocuğun dalgası
  ebeveyninkinden başlıyor).
- Render: `python3 make.py <out>` (~3 dk), `--stills=...`, tilavet `/home/claude/pl/rec` (audio-fetch 021107). 79,6 sn. Zaman/yaş eşlemesi make.py `KF`.

## Format: Al-Qiyamah 75:26-40, ayet ayet sahne (20 Kas) — `samples/story_video/qiyamah_26_40/`

Referans: @ahvalikuran (68 sn, Türkçe meal). Her ayet tek başına: Arapça (Hafs, tek satıra sığdırılır) + ﴿numara﴾ + İngilizce meal,
altında ayete özel küçük sahne (26 kalp ritmi, 27 gezinen ışıklar, 28 ayrılan iki ışık, 29 sarmal, 30 yükselen ışık, 31 sönen ışık,
32 uzaklaşan ışık, 33 yatay çizgiler, 34-36 sis, 37 damla + halkalar, 38 noktalar küre olur, 39 iki küre, 40 tepelerde gün doğumu).
Üstte logo + surenin Arapça adı + "SURAH AL-QIYAMAH · 75:26–40"; altta tilavete göre oynayan ses çubuklu profil hapı; sonda bizim kapanış.
Kari: Alafasy (kelime zamanları var, 15 ayet 85 sn; Husary 119 sn). Kelimeler yumuşak geçişle parlar (0,35 sn gelir, 0,7 sn söner).
Ses: yalnızca tilavet. Kullanmadan önce 15 dosya ses tanımayla doğrulandı (7:199 dersi). Render ~3 dk.
**Ders (sahibi, 20 Kas):** quran-align bazı ayetlerde son kelimenin uzatmasından önce bitiyor (29, 30, 40: 2 sn'ye kadar). Sesi align ile KESME:
her dosyayı tam çal (ses dosyanın sonuna kadar sürüyor), son kelimenin parlaması uzatma bitene kadar sürsün.
**Sorulmadan ayetler arasına boşluk/pay EKLEME** (0,5 sn nefes denedim, sahibi: "niye kafana göre pay koyuyorsun, kötü olmuş").
Kalp ritmi ışığı soldan sağa çizgiyi çizer; damla hızlanarak düşer, halkalar küçük doğup tek tek açılır. Gün doğumu (v4, sahibi "detaylı
inceleyip güzelleştir"): ayrı katmanda çizilir ve metne doğru söner; önce ufuk ısınır, güneş uzak tepenin ardından yükselir, bulanık yumuşak
ışık huzmeleri, sıcak pus bandı, 4 kat tepe (uzaktakiler soluk/sıcak, kenar ışığı güneşe yakın yerde güçlü), tepeler arası sis, yükselen zerreler.
Başlıktaki Arapça sure adı logodan 22 px aşağıda (hareke logoya biniyordu).

## Format: "Who said it?" (25 Kas) — `samples/story_video/who_said_it/`

Referans: DfR8FsygV58 (38 sn, 3 tur, açık zemin). Bizde yeşil-altın: başlık, ROUND x/3, alıntı kartı (find.py Arapçasının sözün ilk
kelimesinden ayet sonuna kadar olan dilimi + find.py İngilizcesinin tırnak içi kısmı), 2x2 şık, "Listen…" → 3 sn süre çubuğu →
doğru şık yeşil ✓, "Yunus, calling on his Lord · Al-Anbiya 21:87"; her turda ayrı kari; sonda bizim kapanış. Ses: yalnızca tilavet.
Turlar: Alafasy 21:87 (Yunus), Minşavi 12:18 (Yakub), Husary 37:102 (İsmail babasına). Sahibi: kari/ayet birebir olmak zorunda değil.
**Dersler:** quran-align her karide güvenilir DEĞİL. Abdulbasit 21:87: ~6 sn kaymış (veri dosyadan uzun) → kullanılmadı.
Minşavi 12:18 sona doğru 2,7 sn, Husary 37:102 3,2 sn kayıyor; Alafasy ±0,3 sn. Whisper'ın kelime zamanları da yetmedi (sahibi:
"kelime parlamalarına tekrar bak"): uzun meddi sonraki kelimeye veriyor. Çözüm: **zorla hizalama** (CTC, wav2vec2 Arapça;
asr-work dalında `asr/ctc_align.py`, `asr/words_<n>.json` varsa çalışır): gösterilen kelimeler kesilmiş klibe hizalanır, her kelime
sonrakinin başlangıcına kadar parlar (`word_times.json`). Şıklarda isim altında küçük "(Peace be upon him)". Arapça alıntıda
büyük altın tırnaklar Arapçaya aittir: açılış Arapçanın sağ üstünde, kapanış Arapçanın sol altında (mealin değil;
mealin kendi küçük tırnakları var). Arapça en fazla 2 satır, sığmazsa küçülür. Kesim: align başlangıcı + baştaki sessizliği atla; Minşavi "kāle bel"i nefes almadan okuyor,
bu yüzden 2. tur "قال"dan başlar, İngilizcesi "He said, …". Her kesim ses tanımayla doğrulandı.

## Format: Zemzem kesit anlatımı (29 Kas) — `samples/story_video/zamzam_well/`

Referans: @festigotur DgQKu1YPuOe (70 sn, 3D kesit, Türkçe seslendirme, kelime kelime altyazı). Bizde: çizilmiş 2D kesit (kamera
yakınlaşır/uzaklaşır), İngilizce TTS (bm_george 0.95, `tts/`), alt üçte birde kelime kelime altyazı (konuşulan kelime altın), sol
üstte küçük kaynak etiketi, "Illustration, not to scale", sonda bizim kapanış. Ses: yalnızca anlatım. 88 sn.
Bilgiler doğrulandı (make.py başında kaynaklar): Okaz (Kral Selman–Sudais telefonu), Saudipedia/Okaz (1979 dalgıçlı temizlik),
al-Azraqi/Asharq Al-Awsat (Kâbe, Safa, Merve yönünden üç çatlak; referans "Kâbe ve Ecyad" diyordu), Al-Barakah ve ark. 2017
(≈14 m kum-çakıl, ≈17 m kaya, pompa testi −10 m/11 dk, dağlardan beslenme, tuz 4.500→500 mg/l). Kokoro "Sudais"i "SOO-dize"
okuyor: metinde "Sudays" yazılır.

## Format: Zemzem 3D (29 Kas) — `samples/story_video/zamzam_3d/`

Sahibi 2D'yi beğenmedi ("örnekteki gibi 3D"). Referansın modeli bulundu: Fab "Masjid al-Haram" (Mostafa 1001, ücretsiz, CC-BY →
videoda "3D model: Mostafa 1001 (Fab, CC-BY)" yazılır). Sahibi indirip release `model-haram/kaaba.blend` olarak yükledi (433 MB).
Model ölçeği: 1 birim = 6 m; mataf zemini z=0.282. Dosyanın subsurf'ü render'da belleği patlatıyor → `zz3d.py` hepsini 0 yapar.
`zz3d.py`: modeli açar, çukur + kum/kaya kesiti + kuyu + su + üç çatlak + çevre tepeler ekler, kamera çekimleri SHOTS listesinde
(2D videonun anlatım zamanlarına göre); `ZZ_PROJ=proj.json` ile render etmeden her karede sahne noktalarının ekran konumunu yazar.
Render GitHub'da: `render-work` dalı (sahibinin onayı 29 Kas), `render/job.env` (kare aralığı, parça sayısı, %67, 12 sample),
her parça `render-out-<k>` dalına mp4. Koşucu ~13–25 sn/kare; ücretsiz hesapta aynı anda ~20 iş → parça sayısı 19 olmalı.
`make3d.py <out> <plates.mp4>`: zamzam_well'in metni/sesi/kaynakları + plaka üstüne etiketler (kuyu, çatlak yönleri, katman
parantezleri, pompa testi −m, yağmur, sızma, tuz parçacıkları), kapanış.
v2 (30 Kas, sahibi: "örneğe daha çok benzesin"): `zz3d2.py` + `page3d2.html` + `make3d2.py`. Referans kare kare incelendi:
köşeden kesit (kuyu iki duvarın birleştiği köşede, kamera çapraz), açık bej dalgalı kum, koyu çatlaklı kaya (çatlaklar mavi
ışır), sürekli kamera + bulanık savrulma geçişleri, çukur ortadan büyüyerek açılır/kapanır, altyazı ortada kutusuz kısa
parçalar + turuncu altı çizili anahtar kelime, ince altın ölçü çizgileri. Seslendirme "Sudays" der, altyazı "Sudais" yazar
(v1'de altyazıda "Sudays" çıkmıştı — hata). Render: koşucularda ~55–80 sn/kare (%67, 12 sample); 3 saatlik iş sınırına
takılan parçalar `ONLY=…` + `PRIOR_RUN=<run id>` ile kaldıkları yerden devam eder (kareler artifact olarak saklanır).
Kokoro'da "Allah": varsayılan okuma (ˈalə) çok hızlı "ala" gibi geçiyor. `[Allah](/ˈɑlˌlɑː/)` (çift l) "alala" oldu — sahibi
kızdı. Sahibinin dinleyip seçtiği: `[Allah](/ʌlˈɑːh/)` (zamzam z14). Okunuş denemesini tahminle değil, birkaç kısa ses
dosyası gönderip sahibine seçtirerek yap.

## Format: Kâbe'nin içi 3D (1 Ara) — `samples/story_video/kaaba_inside/`
Referans: @haramain_info DgSmGOMo1n_ (sahibinin seçimi). Kendi metnimiz + kaynaklar (Saudipedia, SPA, Arab News, Al Jazeera,
Makkah gazetesi); doğrulanamayan iki iddia çıkarıldı (çatı 145 m², 3:96'nın iç örtüde yazılı olması). Hadis Buhârî 505'ten
`find.py` ile aynen alınmış iki parça (kartta kelime kelime yanar; seslendirme aynı metni okur, (ﷺ) → "peace be upon him").
Sahne: iç mekân prosedürel (`kin_scene.py`, metre), dış mekân Harem modeli gece (`kout_scene.py`, + tik merdiven), lambalar
Sketchfab "Arabian Hanging Lamps" (cha, CC-BY; release model-lamps). `timeline.py` → `timeline.json` hem render hem composer.
Dikkat: `bpy.ops.object.transform_apply(scale=True)` konumu da uygular (location varsayılan True) → döndürülen kutular dünya
merkezi etrafında döner; `location=False, rotation=False` ver. Render koşucuda ~12 sn/kare iç, ~20+ sn dış (%67, 12 sample).
Panel 20 MiB sınırı: 124 sn video için 1130k iki geçiş.
Ses (1 Ara): sahibi Kokoro `am_echo`yu seçti (Amerikan erkek). Varsayılan hızı çok hızlı (~190 kelime/dk); ~135'e
yavaşlatmak "saçma" bulundu. Kâbe videosunda her cümle mevcut sahne süresine sığacak hızda okutuldu (0.82–0.94, cümle
başına `speed`). am_echo okunuşları: Hijrah `/ˈhɪdʒɹə/`; cümle başında "Allah says" için `/ʌlˈɑː/` (sondaki h "Allahi" yaptı);
Bukhari `/bʊˈxɑːɹi/`, Umar `/ˈʊmɑɹ/`.

## Format: kaş / Buhârî 4886 hikâye videosu, deneme Reels (3 Ara) — `samples/story_video/eyebrows_bukhari4886/`

Referans: @birkandil "Kaş aldırmak haram mı?" (128 sn, Türkçe, düz çizim, kelime kelime altyazı). Sahibi: "ayetli kısımları
tilavet yapabiliriz"; Arapçayı da okuyan ücretsiz TTS istedi. 5 ses denendi (Edge Brian/Andrew/Hamed, SILMA, Chatterbox
Multilingual); sahibi **SILMA TTS v1**'i seçti (MIT kod / Apache-2.0 ağırlık, Arapça MSA + İngilizce, am_echo referansıyla ses klonu).
- Akış: kanca (bizim) → Buhârî 4886 birebir (Arapça lanet cümlesi SILMA ile Arapça okunur, kartta kelime kelime parlar) →
  "Didn't you read:" → Haşr 59:7 (Alafasy, kelime 23'ten ayet sonuna; فانتهوا'da durmuyor, o yüzden ayet sonuna kadar) →
  hadisin sonu + künye → "Already done it? Allah says:" → Zümer 39:53 tam (Alafasy) → "Send this to someone you love." → logo.
  Referanstaki Diyanet fetvası kısımları (istisnalar, "âlimler arasında farklı görüş") sahih/hasan kaynak olmadığı için yok.
- Sahneler altın kemer çerçevesinde (göz + cımbız, oda, 4 karo, sokak, konuşma, mushaf, gece göğü); Peygamber gösterilmez,
  kadınlar yüzsüz ve kapalı.
- SILMA notları: CPU'da satır başına ~1 dk → tts-work'te 4 paralel parça (`tts/silma.txt` varsa, dallar `tts-out-silma-<k>`).
  Bazen kelime tekrarlıyor ("beautiful, full", "watch watch"): faster-whisper ile her satırı dinle, tohum değiştir (h03/h16
  seed 2) ya da kes (`CUT_END`). "Abdullah"ı "abdalla" okudu → "Abdool-lah"; "Mas'ud" → "Masood".
- Kelime zamanları: anlatım satırları tek dosyada faster-whisper (asr-work, `asr/lang_<k>.txt` = en), Arapça satır CTC.
- Render: `python3 make.py <out>` (~6 dk), `--stills=...`. 139 sn.

## Format: zikir videosu, Müslim 2726 (Cüveyriye) — `samples/story_video/juwairiya_muslim2726/`

Referans: @omar.iconic_1 "A billion good deeds in just 30 seconds" (57 sn): gece göğü, altın para yığını, cami, fenerli yol,
zikir 3 kez (sayaç 1/3, daireler dolar, yığın büyür). Sahibi: "aynısından, hadis kaynağını ekleyerek ve zikri biraz daha yavaşlatarak".
- Kaynaksız cümleler çıkarıldı: "bir milyar sevap", "öldükten sonra dağlar kadar sevap", "vallahi kıyamete kadar". Yerine:
  kanca "Four phrases that outweigh a whole morning of dhikr" (terazi: bir kefede bütün sabah, diğerinde 4 kelime) ve
  Müslim 1893 "One who guides to something good..." (fenerler sırayla yanar).
- Hadis birebir (veride `hadith:muslim:6913` = sunnah.com Müslim 2726; `muslim:4899` = Müslim 1893); anlatım "these words are:"da
  biter, zikir 3 kez Arapça (SILMA hız 0.72 + ffmpeg atempo 0.85 → ~8 sn/okuyuş), kartta kelime kelime parlar,
  altında İngilizcesi ve "1 OF 3 · SAHIH MUSLIM 2726".
- Arapça metni elle yazma/kopyalama: şedde+fetha sırası farklı çıkıyor (görünüşü aynı, kodu farklı). Açıklama metnini dosyadan
  ya da \u kaçışlarıyla (json.dumps) panele yaz.
- Düzeltmeler (sahibi, 3 Ara): SILMA "dhikr"i "dikr" okudu → İngilizce cümle içinde kelimeyi Arapça yazınca (ذِكْر) Arapçadaki
  gibi okuyor (faster-whisper "dhikr" duydu; "thikr" → "thyker", kötü). Hilaller koyu daire bindirmesiyle bozuk görünüyordu →
  maske ile gerçek hilal. Güneş pencerenin dışına, duvara çıkıyordu → pencereye kırpıldı. SILMA parça birleşimlerinde tam
  sessizlik bırakıyor (j5'te "outweigh ... them" 0.42 sn) → `SHRINK` ile kısaltılıyor, kelime zamanları kaydırılıyor.
- "outweigh them" arası hâlâ kopuk duyuldu: sessizliği kısaltmak yetmedi, çünkü SILMA cümleyi tam orada parçaya bölüp
  "outweigh"i cümle sonu tonuyla bitiriyordu. Çözüm: satırı başka yerden bölerek iki parça okutmak (`PARTS`: "…since morning" +
  "these would outweigh them and these words are:", araya 0.12 sn). Bir boşluk şikâyetinde önce SILMA'nın parça sınırına bak.
- Kefedeki yığın: boncuklar sıra sıra (her sıra daha dar), en alt sıra kefenin içinde, kefe boncukların önüne çizilir.

## KONTROL LİSTESİ: Arapça ses (önce bunu oku) — 7 Ara

Ayrıntılar ve nedenleri aşağıda (Seyyidü'l-İstiğfar v1-v5, A to Z, Rabbana). Sırayla:

**A. Dua/zikir/isim TTS ile Arapça okunacaksa (SILMA, tts-work):**
1. Metin yalnızca find.py'den, programla kesilir; ekranda kaynak aynen kalır. Değişiklik yalnızca TTS girdisinde.
2. TTS girdisinde yazımı düzelt: `لاَ`→`لَا`, `إِلاَّ`→`إِلَّا` (hareke elif'ten önce), `عَلَىَّ`→`عَلَيَّ`, `إِلَهَ`→`إِلَاهَ`, sessiz
   bağlayıcı elif `ٱ` (`فَٱغْفِرْ`), şedde harekeden önce. Örnek: `samples/story_video/sayyid_istighfar_bukhari6306/build_script.py`.
3. **Her cümleyi tek başına okut. Arkasına kelime ekleyip KESME** (son ünlü o kelimeye kayar, "v", "k", "sub" duyulur).
   Tek nefes de okutma (SILMA uzun metni bölüp arada duruyor). Son kısa ünlüyü TTS girdisinde uzun yaz: أَنْتَا, عَبْدُكَا,
   ٱسْتَطَعْتُو. Virgüllü cümleyi bütün okut, virgüle sessizlik ekle (kesme yok).
4. Hız: SILMA 0.62 + make.py'de 0.92 tempo (dua okuması). İki tohum üret.
5. Seçim: faster-whisper (asr-work, `lang ar`) ile kelime kelime karşılaştır + **enerji eğrisiyle sondaki fazla ses taraması**.
   İsim tek başına bozulursa (Bilal → "Bilili") İngilizce okunuş yazımı dene ("Bilaal").
6. İngilizce anlatım: Chatterbox echo. Kısa vurgulu cümle (kapak, "There is a dua.") tek başına, duygu 0.6 cfg 0.5 Kokoro
   ref hızı 1.0 tohum 1. "dua" İngilizce seste düz "dua" ya da "du'aas" yaz; "Ay", "Nooh" gibi yazımlar ters tepebiliyor.

**B. Kur'an tilavetinden parça kesilecekse (audio-fetch):**
1. Kelime zamanı için quran-align'a güvenme (2:250'de 2,3 sn kaymış): **CTC** (asr-work, `words_<k>.json` = ayetin kelimeleri).
2. Kâri önceki kelimeyi bağlıyorsa ("kâlû rabbenâ") kesim: CTC'nin kelimeyi duyduğu andan önceki 0,18 sn içindeki en sessiz
   10 ms + 50 ms fade-in.
3. Kâri tekrar ediyorsa (Afasy 18:10: "…rahmah" sonra "fekâlû rabbenâ…" baştan) CTC kelime listesine tekrarı ekle; tekrar
   tespiti: CTC'de bir kelimeye 3 sn gibi anormal süre düşer. Parlatma kârinin okuduğu kelimeyi izler, başa dönüşte öncekiler soluklaşır.
4. Kâri hızı: Afasy orta (9 Rabbena duası 124 sn), Husarî en yavaş (161 sn), Minşâvî bu kayıtta daha hızlı. Reels ≤ 180 sn.

**C. Her video bitince:**
1. Bitmiş videonun kendi sesini dök (Arapça ve İngilizce ayrı); whisper sessizlikte uydurabilir ("16.", "the the"), şüpheliyi tek başına tekrar dök.
2. Kareleri gözle kontrol et.
3. `python3 scripts/manual_post.py add --id … --video … --cover … --caption …` ile `manual/<id>/` repoya, sonra panel dokümanı.
   Yeni versiyonda `--replace`.

## Format: hikâye + müzik (sinematik ses), An-Naba 78:8 "two stories" (4 Ara) — `samples/story_video/two_stories_78_8/`

Sahibi v2'den sonra: "Videodaki her şey gerçekten iyi. Bu şekilde belki başka şeyler üretebiliriz ... sisteme ayrı olarak kaydet".
Bu bölüm o videonun yapılışı. Referans: Instagram DfNs4xXM60O (Türkçe, ~45 sn, "Allah iki kişiyi birleştirmeden önce...").
Bu deneme Reels'te sahibi kaynak kontrolünü istisna olarak kaldırmıştı ("sahih/hasen vs bakmana gerek yok, istisna");
**bu istisna kaydedilmedi**: bu tarzda yeni videoda ayet/hadis kuralları aynen geçerli (metin yalnızca find.py, sahih/hasen).
Kaydedilen şey yöntem: görsel akış, ses, müzik, miks.

**Akış (53,9 sn):** iki figür yan yana (kadın koyu abaya, erkek beyaz; yüzsüz) → ekran ikiye bölünür: PATIENCE | TAWAKKUL,
sonra SILENT PAIN (şehir ışıkları) | TRIALS (yağmur, filiz) → tekrar birlikte: ay, aralarında altın iplik → "Why is it taking
so long?" üstte büyük yazı → kapı belirir ve ışır ("preparing"), kalpler yanar ("two"), ışınlar ("hearts") → "Allah says in the
Quran:" → 78:8 Alafasy (Arapça kartta kelime kelime, İngilizce meal kartta görünür) → **meal aynı sesle TTS ile okunur, okunan
kelime altın yanar** (sahibi istedi; tilavetle p11 arasına eklendi, başka hiçbir yer değişmedi) →
"Which one is being written in your story right now?" + Patience / Tawakkul çipleri → logo. Alt altyazı karaoke (4-7 kelime).

**Referans sesin analizi** (sahibi mp4'ü gönderdi; ffmpeg ebur128 + perde analizi; ses/müzik ayrımı tts-work'te Demucs,
`tts/separate.txt` + `tts/sep_in.flac` → tts-out `out/sep`; yerelde ağırlıklar inmiyor):
- Ses: -14,3 LUFS, LRA 3, F0 medyan 120 Hz, perde aralığı geniş (~18 yarım ton; SILMA ~12), ~122 kelime/dk (Türkçe),
  1,5-2 kHz'de belirgin "presence", hafif oda yankısı, sıkıştırılmış.
- Müzik: La minör ambient pad (A C E D G), spektral merkez ~850 Hz, -23 LUFS (sesin ~9 dB altında); 0:29-0:31 arası
  yükselen (riser), ~30,5 ve 32,5 sn'de iki alçak "boom" (kapı/kalpler anı).
- Bizim v1: -19,5 LUFS, kuru ses, neredeyse boş arka plan, SILMA tonlaması düz → sahibi "ses doğal değil bi garip" dedi.

**Ses (TTS): Chatterbox English** (MIT, `ChatterboxTTS`, `exaggeration` = duygu, `cfg_weight` = tempo/kararlılık; Kokoro
referansıyla ses klonu). tts-work dalında `tts/cb_lines.py` (kopya: `samples/tts/cb_lines.py`) + `tts/cb_lines.json`
(`lines` [{id, text}], `configs` [{name, ref_voice, ref_speed, exaggeration, cfg, seed}]); `tts/cb.txt` varken `chatterbox`
işi 4 paralel çalışır (config k = 0..3), çıktı `tts-out-cb-<k>` dalına `<config>/<id>.wav`. ~10 dk. İş bitince `tts/cb.txt`'yi sil.
  Tek satır eklemek için aynı config + aynı seed ile yalnız o satırı üret (seed her satırdan önce sıfırlanır; ses aynı kalır).
- Denenen: am_onyx, am_echo (ref_speed 0.88), referanssız, am_fenrir; hepsi exaggeration 0.7, cfg 0.35. Sahibi **echo** ve
  **onyx**'i beğendi, ama onyx ile yapılan v3'ü "daha kötü" buldu → **son video echo** (`cb_echo_e7`: am_echo, ref_speed 0.88,
  exag 0.7, cfg 0.35, seed 1). Sahibi bir versiyonu beğendiyse, istenen ekleme dışında hiçbir şeyi değiştirme.
- **Hız referans sesin hızından gelir:** onyx ref_speed 0.9 ile ~193 kelime/dk (sahibi "biraz hızlı"); **ref_speed 0.72** ile
  ~179 (echo ~187, sahibi echo hızını istedi).
- Her take'i dinle (faster-whisper, asr-work, `asr/lang_<k>.txt` = en; `make.py --wt-prepare <dir>` tüm satırları 1 sn arayla
  tek dosyaya koyar) ve **bütün metni kelime dizisi olarak karşılaştır** (difflib). Satır sınırına bakma: whisper sessizlikteki
  bir sonraki satırın ilk kelimesini önceki satırın sonuna yazıyor (hata değil). Görülen hatalar: onyx seed 1 p8 sonunda
  uydurma kelime ("Rustin!"), cümle sonlarına ekstra kelime ("wide?", "don't"), "marriage" → "merit", fenrir "They cannot"u
  yanlış okudu. Seed/ref_speed değiştirip 4 take birden üret, temiz olanı seç.
- Meal satırı (`m78_8`) TTS'e `reels.verse_meanings` metniyle gider (cb_lines.json da programla yazıldı; elle yazma).

**Vokal zinciri (ffmpeg):** `highpass=f=70, equalizer 140 Hz +2.5, 350 Hz -2, 2400 Hz +3.5, high shelf 9 kHz +2,
acompressor threshold -22 dB ratio 3.5 attack 8 release 120 makeup 4, aecho=0.85:0.5:38|61:0.18|0.12` (kısa oda).
Tilavet bu zincire girmez (ayrı iz, işlenmeden), sonra anlatımla toplanır.

**Müzik: `music.py`, kendimiz sentezliyoruz** (örnek/lisans derdi yok): detune edilmiş testere dalgaları (≤3 kHz, ≤30 harmonik),
zamanla açılan alçak geçiren filtre, sub bas, pentatonik çan "glint"leri (2,3 sn'de bir), sentetik IR ile uzun reverb,
bant süpürmeli riser, 52 Hz chirp "boom". `bed(total, sections, bright, glint_times, hits)`:
- Akorlar hikâyeye göre: Am → C (p2, iki yol ayrılıyor) → Dsus (p4, acı/sınav) → Am (p6) → Am9 ("preparing"dan itibaren).
- Parlaklık: 650 Hz + kapı anında +1300, ay çıkınca +250 (sahne aydınlandıkça müzik açılıyor).
- Vurgular: "Why is it taking so long?" öncesi 1,4 sn riser; "preparing" öncesi 2,4 sn riser + boom; "two"da boom.
  Kazançlar riser 0.3, hit 1.6.

**Miks:** anlatım+tilavet loudnorm I=-14.5 LRA 4 TP -1.5; müzik loudnorm I=-23.5 (≈9 dB altta); alimiter 0.95; stereo.
Sonuç -14,4 LUFS (referans -14,3). **ffmpeg tuzağı:** iki `loudnorm` çıkışını doğrudan `amix`'e verince filtre grafiği
kilitleniyor (çıktı yok, sonsuza kadar bekliyor); her loudnorm'dan sonra `aresample=44100` koy.

**Zamanlama:** satır arası boşluklar `GAP` (p7 sonrası 1,4 sn, ayetten sonra 0,6, mealden sonra 1,0), p9 içindeki uzun
sessizlik `SHRINK` 0.3 ile kısaltılır. Render ~2 dk.

**Daha da yakın ses istenirse:** ElevenLabs referansa en yakın sonucu verir ama ücretli; sahibi onaylamadan kullanma.

### Aynı formatla ikinci video: Seyyidü'l-İstiğfar (Buhârî 6306), 5 Ara — `samples/story_video/sayyid_istighfar_bukhari6306/`
Örnek: Instagram DfaDeZGsYPz (safideenn). Normal kurallarla (sahih kaynak, metin yalnızca find.py; `build_script.py` duayı
kaynaktan programla 8 parçaya böler ve parçaların birleşiminin kaynağı birebir verdiğini assert eder).
- Örnekte Peygamber ﷺ figürle çizilmiş; biz çizmiyoruz (isim dönen yıldız + taç ile).
- Kaynakta duanın cümle cümle İngilizce anlamı yok; ekranda Arapça + kaynağın İngilizcesindeki okunuş (transliterasyon). Anlam
  yazmak hadis metni yazmak olur.
- Arapça dua: SILMA (hız 0.72, + make.py'de 0.88 tempo) kelimesi kelimesine doğru; Chatterbox Multilingual Arapça (`cb_lines.json`
  config'inde `"lang": "ar"`, `"lines": "lines_ar"`) uydurma kelimeler üretti, kullanılmadı. İngilizce: echo seed 2 (seed 1'de
  n8 sonuna "King K" eklenmiş).
- Başlıklar örnekteki gibi kalın dar yazı (Oswald, OFL, klasörde), anlatılan kelime kelime belirir; anahtar kelimeler altın.
- v2 (sahibi): "there is a dua" garip → TTS'e "du'aa" yazıldı. "Sayyid al-Istighfar" İngilizce TTS'te yanlış → Arapçası SILMA ile.
  Arapça duada son harekeler düşüyordu ("ent", "mastatat", "illai ent", "binimetike ala"): **duayı tek nefeste (virgülsüz)
  okut, sonuna fazladan bir kelime ekle, cümlelere kelime başlarından böl, fazlalığı at**; TTS girdisinde harekeleri standart
  yazıma taşı (`لاَ`→`لَا`, `إِلاَّ`→`إِلَّا`, `عَلَىَّ`→`عَلَيَّ`), ekranda kaynak aynen kalır. Kapanışta "Follow The Halal Algorithm"
  yalnızca sesli; Follow düğmesi o sırada hafifçe parlayıp eski haline döner.
- v3 (sahibi: cümle sonlarında sonraki kelimenin sesi, "faağfirli", cümle içinde durmalar): tek nefes SILMA'da bozuldu, çünkü
  SILMA uzun metni parçalara bölüp aralarında duruyor. **Her cümleyi ayrı, sonuna bir sonraki cümlenin ilk kelimesini ekleyerek
  okut; o kelimeyi CTC'nin onu duyduğu andan önceki 0,12 sn içindeki en sessiz noktadan kes** (daha erken arama "an|ta"daki
  t kapanışına düşüp son heceyi siliyor). Sessiz bağlayıcı elif ٱ ile işaretlendi (فَٱغْفِرْ). Edge Hamed "ebûk" okudu, elendi.
  "There is a" ve kapanış için duygu 0.5 (0.7 fazla dramatik); seçenek dosyaları sahibine gönderildi.
- v4 (sahibi: "abduke-v", "aleyye-v", "ente-sub", "ilâhe" kısa, "bizenbî," ve "lî" uzasın): cümlenin arkasına sonraki kelime
  yerine hep **كَذَلِكَ** okut: "k"nin kapanışı gerçek sessizlik, kesim temiz (و ve س ile başlayan kelimeler cümleye akıyordu).
  Virgüllü cümleyi iki parça okut, arada 0,22 sn; son ünlüyü (sessizlikten önceki son 0,13 sn) atempo ile ×1,3-1,45 uzat.
  TTS'e "إِلَاهَ" (elifle). Girişte "a" ile "du'aa" arasındaki 0,15 sn sessizlik 35 ms'ye indirildi (`SHRINK`). Kapanış:
  "And follow The Halal Algorithm for more reminders." (sahibinin seçimi, duygu 0.5).
- **v5, doğru yol (sahibi: "illa bi şey okutmak zorunda mıyız, neden normal yapamıyoruz?"):** arkaya ne okutup kesersek
  kesilim, son ünlü o kelimeye doğru şekil alıyor ve duyuluyor (v, k, sub). Doğrusu: **her cümleyi tek başına okut, hiçbir şey
  ekleme, hiçbir şey kesme; son kısa ünlüyü TTS girdisinde uzun yaz** (أَنْتَا, عَبْدُكَا, ٱسْتَطَعْتُو), dua okumasındaki gibi
  hafif uzatılarak biter. Virgüllü cümleyi bütün okut, virgüle 0,2 sn sessizlik ekle (kesme yok). SILMA hız 0.62 + 0.92 tempo.
  "There is a dua." tek başına, normal hızda ayrı okutuldu (duraksama gitti). Göndermeden önce bitmiş videonun kendi sesini
  faster-whisper ile dök (Arapça ve İngilizce ayrı) ve kontrol et.
- **Panele koyarken repoyu unutma:** panel dokümanı tek başına yetmiyor; `python3 scripts/manual_post.py add --id <id> ...` ile
  `manual/<id>/` (video.mp4, cover.jpg, post.json) repoya da eklenmeli, her yeni versiyonda `--replace`. Seyyidü'l-İstiğfar'da
  bu atlandı, sahibi Paylaş'a basınca "REJECT: no manual post" aldı (5 Ara).
- Arapça için başka ses: Microsoft Edge'in ücretsiz çevrimiçi Arapça sesleri (`edge_voice`, tts-work'te), Chatterbox VC ile bizim
  sesin tınısına çevrilebiliyor. Resmî bir API değil; sahibi seçmeden yayında kullanma.

## A to Z quiz, ses v2 (5 Ara) — `samples/story_video/az_quiz2/` (`build_v2.py`, `tts_v2/`)
Sahibi: "A" kısa, Arapça isimler yanlış (Musa, al-Fatihah, Safa, Hajar, Ismail, al-Kawthar…), yeni ses yöntemlerini uygula.
- Anlatım Chatterbox (am_echo, duygu 0.7, iki tohum); sorulardaki isimler İngilizce sese göre yazıldı (Moosa, Zaboor, Safaa,
  Marwa, soorah, Qur'an). Arapça isim olan cevaplar SILMA ile, isimler Arapça harflerle cümlenin içinde (هَاجَر, the mother of
  إِسْمَاعِيل). SILMA'da bozulanlar başka yazımla düzeldi: بِلَال→"Bilaal", يُونُس→"Yoonus", Uhud→"Mount أُحُدٍ".
- "Ay" yazımı "I" diye okundu; düz "Letter A." / "A to Z" en iyisi. "Nuh" İngilizce seste "Nu" gibi kalabiliyor.
- Seçim: her satır iki tohumla okutuldu, faster-whisper ile kontrol, ayrıca **enerji eğrisiyle sondaki fazla ses taraması**
  (L_R'nin bir tohumu "Letter R. R." diyordu; satır sınırlı döküm bunu kaçırdı). "Letter X" içindeki uzun boşluklar 80 ms'ye.
- Ses: vokal zinciri + -14,5 LUFS, `sayyid_istighfar_bukhari6306/music.py` ile her soruda akor değişen ambient yatak, tik ve damga.

## Tesbih tırmanışı (7 Ara, trial) — samples/story_video/tasbih_climb
- Sahibin örneği: 100 zıplamalı SubhanAllah tırmanışı. Bizde Buhari 6405 zikri, 100'de ada + hadis karaoke, müzik yok, efektler sentez.
- Canvas sahnesi: kamera figüre kilitlenirse zıplama görünmüyor, gecikmeli kamera kullan; figüre kontur ver (beyaz bulutta kayboluyor);
  arka bulutları soluk/küçük yap ki platformla karışmasın; logo üstte.
- Whisper bir cümleyi iki klibe bölebilir ("100" önceki klibin sonuna düştü): kelime sayısını satır metninden al, sınırda kalan kelimeyi elle ata.
- Whisper tekrar eden Arapça klipleri tek okuyor; ilk klip doğrulandıysa diğerlerine enerji eğrisiyle bak.
- Panel videosu 32 MiB'den büyükse crf 24 ile yeniden kodla (repodaki de aynı dosya olsun).
- GitHub Actions kesintisinde push'lar run başlatmaz ve sonradan da başlamaz: kesinti bitince yeni bir commit push et.

## Tesbih koşusu v2 (8 Ara, trial) — samples/story_video/tasbih_run
- İlk sürüm (tasbih_climb, 2D tırmanış + hadis okuma) reddedildi: "örnekle alakası yok". DERS: örnek videoyu kare kare
  incele (Chrome'da video'yu canvas'a çizip kontak sayfası çıkar), ses için WebAudio analiz (MediaElementSource,
  analyser'ı hoparlöre bağlama, Instagram muted'ı her karede geri açıyor). Örnek ne gösteriyorsa onu yap, kendi kurguyu ekleme.
- Örnek: birinci şahıs koşu, alt kenarda bacak + spor ayakkabı, buluttan buluta zıplama, her inişte sayaç (1 sn aralık),
  ekranda yalnız سُبْحَانَ اللَّهِ / SubhanAllah / Glory be to Allah, seslendirme yok; 100'de çiçekli çayır + nehir.
- Yapım: three.js (npm three@0.170.0, vendor/ commit edilmez), Playwright + SwiftShader WebGL. WebGL 720x1280, yazılar 1080x1920.
  2 çekirdekte ~1.3 sn/kare, 108 sn video ≈ 70 dk. 300 karelik parçalar, yeniden başlatılabilir.
- GLSL'de `#include` satır başında olmalı. IcosahedronGeometry zaten non-indexed. Bulutlar: küre normali kullan (pürüzsüz),
  bulutların arası boşluk olmalı yoksa "yol" gibi görünüyor. Yakın çimen tutamı küçük olsun (büyük koni = diken).
- Panel 32 MiB sınırı: detaylı 3D video crf ile küçülmüyor, 2 geçişli 2050k kullan.

## Recep duası (10 Ara) — SILMA notları
- "Allahümme bârik lenâ": bârik'ten sonra duraksama oldu. TTS girdisinde بَارِكْلَنَا tek kelime yazınca düzeldi (ekranda kaynak metin aynı).
- Sahibin isteği: sondaki "Ramazan" cezmli (رَمَضَانْ) okunsun, uzatılmasın. Hız 0.66, whisper + boşluk taraması (80 ms üstü boşluklar) ile seçildi.
- Dua ekranı sessiz kalınca boş duruyor: alçak drone (A2/E3/A3, yavaş dalga) + hafif hava sesi, sesin ~24 dB altında.

## Ses: kadın sesi (sahibi, 22 Ara)
- Kokoro **af_heart**, hız 1.0, yerelde `kokoro-onnx` ile (samples/story_video/camel_built/tts.py). Deve videosu için seçildi. **Varsayılan ses değişmedi**
  (am_echo tabanlı); sahibi başka bir videoda kadın sesi isterse bu kullanılır.
- "Allah" okunuşu af_heart için `ɐlˈɑː`; `ʌlˈɑːh` whisper'da "Well, I" diye duyuldu.

## 3D deve filmi (88:17, 22 Ara, samples/story_video/camel_built)
- Sahibi metni caption sandı, videoda beğenmedi. **Anlatım metnini gönderirken "videoda okunacak metin" diye açıkça yaz.** İstediği dil: çok basit İngilizce,
  kısa cümle, günlük benzetmeler (snowshoes, lunch, thick coat, door, car wiper, balloons).
- Meal okuması yavaş olsun (af_heart hız 0.80). Meal soru cümlesiyse sonunda soru işareti olsun (kaynakta yoktu, sahibi istedi). Sonda logolu kapanış.
- Yemek yiyen hayvanda ağız gerçekten açılmalı (dudak hattını kes, çeneyi menteşeden döndür: parts.py `jaww`, `jawopen`, `lipcut`).
- Hız: metin değişince her şeyi yeniden render etme. `timing.py` biten kareleri yeni sürelere eşler, yalnızca eksik kareleri jobs.json'a yazar (2176 kareden 779).
- render-work: kare başı 60-90 s (720x1280). Parça küçük olsun (5-20 kare); apt-get adımı bazen takılıyor, takılan parçayı yeniden başlat. `render-out-fix*` dallarında
  eski projelerin kareleri kalabilir, iş bitmeden çekme.

## 3D arı filmi (16:68, 25 Ara, samples/story_video/bee_built)
**Yeni 3D hayvan videosu için önce `animal_videos/README.md`'yi oku; oradaki rehber günceldir.**
Sahibi açılışı, taslağı ve son hâli beğenerek ilerletti; tek kurgu notu: ataş daha geniş kadrajda görünsün. Normal Reels olarak hazırlandı.
- **Model:** Sketchfab'dan CC BY model (sahibi GLB "original format" indirip release model-bee olarak yükledi). Parçaları ayrı modeller bu iş için ideal: eklemler, uçarak birleşme, şeffaf gövde koddan geliyor. İç organlar, tüy, nesneler bizim.
- **Görünüm:** hayvan fildişi kabukla başlar, gerçek renk ve tüy en sonda gelir. Aydınlık bahçe, doygun nesneler. Deveden farkı ölçüldü: hareket 7,1 (deve 1,6), duran kare %2, parlaklık 136.
- **Metin:** her çözüm bir sonraki sorunu doğurur; her benzetme sahnede nesne (ataş, pipet, alışveriş çantası, pusula, çay kaşığı, vantilatör).
- **Sıra:** ilk 6 saniyenin taslağı + 3 tam kalite kare -> onay -> tüm videonun 360x640 taslağı -> onay -> son render. Sahibi render süresine duyarlı; süreyi ölçüp söyle.
- **Render dersi:** Cycles "fast GI" sıcak yansıma ışığını öldürüyor (petek, kabuk grileşti), 20 dakika boşa gitti; sonra düzenlemede kalan ";;" yüzünden 20 dakika daha. Ayar değişince önce burada 2 gerçek kare al, taslakla ortalama rengi karşılaştır, `py_compile` çalıştır, sonra gönder; başladıktan 2-3 dk sonra gerçekten çizdiğini kontrol et.
- Son render: 720x1280, 8 örnek, 40 dengeli parça, 65 dakika sürdü.
- @thehalalalgorithm video boyunca (40 px) ve kapanışta dursun (sahibi sordu).

