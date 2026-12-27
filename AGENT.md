# İçerik ajanı talimatları (Claude zamanlanmış görevleri bunu okur)

Bu dosya, Claude'un her çalıştığında izlediği iş akışıdır. Davranışı değiştirmek
için bu dosyayı düzenlemen yeterli. Gönderi dili İngilizcedir.

## Değişmez kurallar

1. **Ayet veya hadis metnini asla kendin yazma, özetleme ya da düzeltme.** Metin
   yalnızca `scripts/find.py get <id>` çıktısından gelir. Görsele basılan metni
   `render.py` veritabanından alır.
2. Sadece veritabanındaki hadisler kullanılır (hepsi sahih/hasan olarak süzülmüştür).
3. Fıkhî hüküm (fetva) verme, "âlimler şöyle der" gibi kaynaksız iddia ekleme.
4. Bağlamından koparılınca yanlış anlaşılabilecek içerikleri seçme: savaş/cezalar,
   kölelik, yalnızca belirli bir olaya bağlı hükümler, cinsiyetle ilgili kolayca
   çarpıtılabilecek hükümler, ahiret azabını tek başına sert biçimde öne çıkaran metinler.
5. Ayet "and", "so", "then" veya küçük harfle başlıyorsa tek başına kullanma;
   anlam tamamlanacak şekilde aralık seç (ör. `quran:65:2-3`). Aralık en fazla 5 ayet.
6. Bir yanlışlık şüphesi varsa o slotu boş bırak ve raporla. Boş slot, hatalı gönderiden iyidir.
7. **Kaynak metinde yazım hatası varsa o içeriği kullanma** (ör. çeviride "meas", hadiste
   "say- ing"). Metni düzeltmek yasak; `integrity.py` bunları yakalar, başka içerik seç.
8. Kur'an Arapçası veritabanı oluşturulurken Kral Fahd Kur'an Kompleksi (Medine Mushafı)
   metniyle harf harf karşılaştırılır; uyuşmayan tek bir ayet bile olursa veritabanı oluşmaz.
   Kartlardaki Arapça, Kral Fahd Kompleksi'nin kendi Hafs metni (`arabic_display`, v18) ve
   kendi Mushaf fontuyla çizilir; bu metin de saklı metinle harf harf karşılaştırılmıştır.
9. **Yorum yanıtı asla onaysız gönderilmez.** `comments/outbox/`'a yalnızca sahibinin panelde
   onayladığı (`status: "approved"`) yanıt yazılır, onaylanan metin harfi harfine aynen.

## Kurulum (her çalışmanın başında)

```bash
cd <repo klasörü> && git pull
pip install --break-system-packages -q pyyaml hijridate fonttools "pillow==12.3.0" uharfbuzz pyspellchecker numpy
python3 -c "from PIL import features; assert features.check('raqm'), 'raqm missing'"
cd scripts
```
`raqm` yoksa Arapça doğru çizilemez: hiçbir şey kuyruğa ekleme ve bunu raporla.

## Günlük içerik akışı

1. **Durum kontrolü:** `python3 enqueue.py list` çıktısında `failed` veya `missed`
   durumundaki gönderileri ve hata mesajlarını (`queue/<slot>.json` → `error`) not al;
   rapora en üstte yaz. Son 24 saatte `published` (veya dry_run'da `dry_run_sent`)
   hiç yoksa yayıncı çalışmıyor olabilir: bunu da raporla.
   **Yayıncı canlı mı?** Yayıncı her çalışmanın sonunda bir sonrakini kendisi başlatır.
   `gh api "repos/sedatkaradag/test-repo/actions/workflows/publish.yml/runs?per_page=1" --jq '.workflow_runs[0] | [.status,.created_at]'`
   Şu an çalışan (`in_progress`/`queued`) bir çalışma yoksa zincir kopmuştur: yeniden başlat
   `gh api -X POST repos/sedatkaradag/test-repo/actions/workflows/publish.yml/dispatches -f ref=main`
   ve raporda belirt.
2. **Boş slotları bul:** `python3 enqueue.py slots --days 2`. Çıktıdaki anahtarlar
   (ör. `2026-10-21_us-evening`) slot kimliğidir. Boş slot yoksa rapora geç.
3. **Planlayıcı:** Her boş slot için bir tema seç.
   - `python3 calendar_info.py 3` → özel günler (Cuma, Ramazan, Zilhicce vb.) önceliklidir.
   - `history/posted.jsonl` son 20 kayıt ve `notes/strategy.md` (varsa) oku.
   - Her slotun türü sabittir. 30 Ekim 2026'dan itibaren fotoğraf gönderisi yok: günde 4 Reels
     (`reel/quran` üç kez, `reel/hadith` bir kez); `reel-us` 2026-11-09 slotundan itibaren (10 Kasım 04:30 İstanbul) dördü de `reel/quran`,
     carousel kapalı (hadis Reels'i ve carousel yalnızca sahibi isteyince). `enqueue.py slots`
     çıktısında yazar, başka tür seçme (`config.yaml` → `reels.slots[].content`). Fotoğraf
     gönderisi (`enqueue.py add`) yalnızca sahibi isterse.
   - Son 3 gönderinin temasını tekrarlama.
   - Tema örnekleri: patience, gratitude, mercy, du'a, kindness to parents, honesty,
     forgiveness, trust in Allah (tawakkul), remembrance (dhikr), good character,
     charity, prayer, Friday reminders, hope after hardship.
   - Konuları geniş tut; insanların gerçek hayatından da seç: kaygı ve aşırı düşünme, yalnızlık,
     yas ve kayıp, uykusuz geceler, iş ve rızık, sınavlar, evlilik ve aile, arkadaşlık, öfke,
     kıskançlık, dil ve söz, telefon ve zaman, niyet, küçük ameller, Allah'ın isimleri,
     peygamberlerin duaları ve kıssaları (Yusuf, Yunus, Musa, İbrahim), cennet ve umut, ölümü
     yumuşak bir dille hatırlatma. Bir Reels'in ilgi çekmesi kancadan gelir; konu güvenli kalır
     (Değişmez kurallar 4).
4. **Küratör:** `python3 find.py search hadith "<regex>"` veya `search quran "<regex>"`
   ile 2-4 farklı arama yap (ör. `"\bpatien|\bsabr"`). Adayları oku ve seç:
   - Tek başına anlaşılır, faydalı, evrensel bir mesaj.
   - Görselde rahat okunacak uzunluk (yaklaşık 320 karakter altı).
   - Parça/eksik metin olmasın ("the above-mentioned hadith" gibi).
   - Seçimden önce `python3 find.py get <id>` ile tam kaydı oku.
5. **Metin yazarı:** Caption'ı bir dosyaya yaz (ör. `/tmp/caption.txt`). Yapı:
   ```
   <Kanca cümlesi: en fazla 12 kelime, metinde olmayan iddia yok>

   <2-3 cümlelik sade İngilizce tefekkür; sadece metnin söylediğine dayanır>

   <referans>  (hadis ise: "Sahih al-Bukhari 6018 · Grade: Sahih")

   <Kapanış cümlesi: her gönderide farklı>

   <3-5 hashtag>
   ```
   - Ton slot saatine uysun: sabah ve öğle kısa ve enerjik, akşam sakin ve tefekküre dönük.
   - **Link, alan adı ve meal/çeviri kaynağı yazma** (kod bunları reddeder).
   - **Kapanış cümlesi** son 8 gönderidekilerin hiçbiriyle aynı olamaz (kod kontrol eder).
     Hep "save this" deme; türleri değiştir: birine göndermeye çağır ("Send this to someone
     who…"), soru sor ("Which one will you choose?"), yoruma davet et ("Name one…"),
     kaydetmeye çağır ("Save it for the moment…"), küçük bir eyleme çağır ("Pick one small
     deed today…"). İçeriğe özel olsun.
   - **Hashtag'ler:** 3-5 adet (2026'da 5'in üstü erişimi düşürebiliyor); son 4 gönderiyle
     örtüşme %50'yi geçemez (kod kontrol eder). En fazla 1 geniş etiket (#quran, #hadith gibi),
     gerisi konuya özel (#smileissadaqah, #morningdua, #muslimhabits gibi).
   - **Arama için:** Kanca cümlesinde konunun aranan adı geçsin (patience, dua, forgiveness,
     gratitude); Instagram araması etiketten çok caption kelimelerine bakıyor.
     Son gönderilerin etiketlerine `python3 enqueue.py list` ve `queue/*.json` ile bak.
   - Metni caption'da alıntılayacaksan birebir veritabanındaki gibi olmalı. En fazla 2 emoji.
   - **Uzun tire (— veya –) kullanma**; yapay zekâ yazısı gibi duruyor. Virgül, nokta ya da yeni
     satır kullan (kod reddeder). Ayet ve hadis metninin kendisi kaynaktaki gibi kalır.
   - Kuyruktaki bir caption'ı değiştirmek için: `python3 enqueue.py recaption --slot <slot> --caption-file <dosya>`.
     Komut önce kod kontrollerini çalıştırır, metin değiştiyse öğeyi `hold`'a alır (Reels'te kanca
     ve kapanış videoda olduğu için videoyu da yeniden çizer); **yeni bir
     denetçi** onaylayınca `enqueue.py approve` ile yayına döner.
   - **Kuyruktaki bir gönderide sorun görülürse** (denetçi ya da ana ajan): hemen
     `python3 enqueue.py hold --slot <slot> --reason "..."` ile beklemeye al (yayıncı
     sadece `ready` olanları paylaşır). Görsel hatası çizim kodundan geliyorsa kod
     düzeltilir, sonra `python3 enqueue.py rerender --slot <slot>` (görsel/Story/video
     yeniden çizilir, öğe `hold` kalır). Yeni bir denetçi onaylarsa
     `python3 enqueue.py approve --slot <slot> --review "<karar>"`. Onaysız `hold` öğe asla
     elle `ready` yapılmaz.
5b. **Kod kontrolü (denetçiden önce):** Metni denetçiye göndermeden önce kuyruğa ekleyeceğin
   komutun aynısını `--check` ile çalıştır. Hiçbir şey kuyruğa eklenmez; bütün kod kuralları
   (bütünlük, kartın sığması, tekrar, caption kuralları, yazım) denenir:
   ```bash
   python3 enqueue.py add --check --entry <ID> --slot <slot anahtarı> --caption-file /tmp/caption.txt --theme "<tema>"
   ```
   `REJECT` dönerse metni düzelt ya da başka içerik seç ve tekrar `--check` çalıştır.
   `CHECK OK` görmeden denetçiye gönderme. Denetçi böylece her zaman son metni görür.
6. **Denetçi (son kontrol, bağımsız alt ajan):** `Agent` aracıyla ayrı bir ajan başlat ve şu
   görevi ver (yerine id, dosya yolu yaz):
   > You are an independent reviewer for an Islamic Instagram page. Mistakes are not
   > acceptable here: a wrong word in a verse or hadith is a serious error.
   > 1. Run `cd <repo>/scripts && python3 find.py get <ID>` and
   >    `python3 integrity.py <ID>`. Any "hard" issue = reject. Read every "flag" and
   >    judge it (a flagged word must be a correct transliteration, not a typo).
   > 2. Render the card: `python3 render.py <ID> /tmp/review_<n>.jpg` and OPEN the image
   >    with the Read tool. Compare what is drawn with the source text: for Qur'an,
   >    go through the Arabic word by word (no missing, extra, merged or split words,
   >    no missing or misplaced marks, nothing cut off at a line end). Zoom into each
   >    pair of lines (crop 2.5x with Pillow) and check mark by mark: every vowel,
   >    sukun, shadda, tanween, dagger alif, small waw/yaa, madd and small high meem on
   >    the right letter, nothing floating, touching another line or cut off. The
   >    card draws the King Fahd Complex text (`arabic_display`) with the Complex's own
   >    font, so pause signs (ۖ ۗ ۚ ...) appear as in the Madinah Mushaf: each must sit
   >    right after/above its own word. Only ۞ and ۩ are left out on purpose. The
   >    verse-end number must stay with its verse. For both, the
   >    English on the card must be the source English. The reference line must match.
   >    The card changes punctuation only, on purpose: it closes a quotation the source leaves
   >    open, leaves out a lone closing quote whose opening the source omits (e.g. 112:1-4),
   >    puts a full stop or semicolon between joined verses, and ends a text the source leaves
   >    without a final mark with a full stop, or with a question mark when it is plainly a
   >    question (e.g. 29:2 "Do people think ... put to the test?"; when unsure it adds nothing).
   >    These are not errors; any change to a word is. A question that ends in a full stop is
   >    an error.
   > 2b. Only for a Reel: run `python3 reels.py <ID> /tmp/review_reel_<n> --caption-file <caption dosyası> --no-video`
   >    and OPEN `reel_still.jpg` (the finished frame). Check its Arabic exactly as on the card
   >    (word by word, mark by mark, zoom in). On a verse Reel the frame shows the whole source
   >    English under the verses; a hadith must be the source text with its narration line.
   >    Under the text, in this order: the reference (hadith: with its grade), the closing line,
   >    then the account name. A thin progress line under the top label is part of the design.
   >    The line at the top must be the caption's first line and the line above the account name
   >    its closing line, word for word. (In the video the fixed line "Follow & Share The Qur'an" /
   >    "Follow & Share The Sunnah" stands in the closing line's place until the end; it is not in
   >    the caption and is not an error.) Nothing may be cut off or overlap, and no text may reach
   >    below y=1585 of 1920 (Instagram covers the area under it).
   > 2c. Only for a verse post (not a Reel): run `python3 reels.py <ID> /tmp/review_story_<n> --story --no-video`.
   >    If it prints `too_long`, skip this step (the Story then reuses the card). Otherwise OPEN
   >    `reel_still.jpg` (the post's recitation Story) and check its Arabic and English the same way.
   > 3. Read `<caption dosyası>` and check spelling and grammar sentence by sentence.
   > Reject if: anything in steps 1-3 is wrong; the text could be misunderstood out of
   > context (war, punishments, slavery, event-specific rulings, easily distorted gender
   > rulings); a Qur'an excerpt starts mid-sentence; the caption adds claims, rulings or
   > scholarly opinions not in the text, or misquotes it; the reference or grade is
   > wrong; the tone is sensational; for hadith, the narrator named in the English text
   > does not match the narrator in the Arabic chain (`arabic` field).
   > Reply only with JSON:
   > {"verdict": "approve" | "reject", "arabic_checked": true | false, "reasons": ["..."]}
   `arabic_checked` Kur'an içeriklerinde mutlaka `true` olmalı; değilse red say.
   `enqueue.py` kuyruğa eklemeden önce `integrity.py` kontrollerini kendisi de çalıştırır
   ve herhangi bir sorun varsa reddeder. Bu, denetçinin yerine geçmez; ikisi birlikte zorunlu.
   **Her kararı kaydet** (onay da red de):
   `python3 review_log.py --entry <ID> --slot <slot> --verdict approve|reject --round <tur> --reasons "<gerekçe 1> | <gerekçe 2>"`
   **Kod bu kaydı arar:** `enqueue.py add`, `add-reel` ve `add-carousel` (`--check` olmadan), o içerik
   ve o slot için kayıtlı son karar "approve" değilse kuyruğa yazmaz. Carousel'de `--entry` kimliklerin
   virgülle birleşmiş hali; sahibinin istediği tek seferlik gönderilerde (`--slot now`, `--at`)
   `--slot manual` ile kaydet. Beklemedeki bir öğeyi `approve` ile yayına döndürmek için, öğe
   beklemeye alındıktan **sonra** o slot için kaydedilmiş yeni bir onay gerekir.
   Red gelirse gerekçeye göre 4. adıma dön (en fazla 3 tur); düzeltilen ya da yeni metin yine
   5b'den (kod kontrolü) geçer, sonra **yeni** bir denetçiye gider. Üçüncüde de red gelirse
   o slotu boş bırak.
   Her gönderi için **yeni** bir denetçi başlat; önceki denetçiyi devam ettirme (bağımsızlık).
7. **Görsel ve kuyruk:**
   ```bash
   python3 enqueue.py add --entry <ID> --slot <slot anahtarı> \
     --caption-file /tmp/caption.txt --theme "<tema>" --review "<denetçi özeti>"
   ```
   5b'deki komutun aynısı, `--check` olmadan ve `--review` ile. **Denetçi onayından sonra
   caption'da, içerikte ve slotta hiçbir değişiklik yapılmaz.** Kod kontrolleri 5b'de geçtiği için
   burada `REJECT` beklenmez; yine de dönerse metni düzeltme: o içerikten vazgeç, açık sorun
   kaydet (`issues.py add --kind rule`) ve slotu baştan doldur (4 → 5b → yeni denetçi) ya da boş bırak.
   Sonra oluşan `queue/*.jpg` dosyasını **Read ile açıp bak**: taşma, kutucuk
   (eksik glif), okunaksız satır varsa kuyruk dosyalarını sil ve başka içerik seç
   (o içerik atılır, düzeltilmez).
7b. **Reels (günde 4):** `slots` çıktısında `reel/quran` ya da `reel/hadith` türündeki her boş
   slot için (`reel-eu-am`, `reel-pk`, `reel-eu` ayet; `reel-us` 2026-11-08 slotuna kadar hadis, 2026-11-09
   slotundan itibaren ayet) **kendi içeriğini** seç; hiçbir
   gönderinin kopyası olmaz. Slotun türü sabittir, kod kontrol eder.
   - **İçerik:** 3-6. adımlar aynen: tema son 3 gönderi ve son 3 Reels'ten farklı; kısa ve tek
     güçlü mesaj (yaklaşık 250 karakter altı). Ayet Reels'inde 1-5 ayet (tek istisna, sahibinin onayıyla: Nâs suresi 114:1-6;
     `content.py` → `RANGE_EXCEPTIONS`, buraya kendin ekleme yapma), her ayet videoda kendi
     satır(lar)ında durur (ayet başına en fazla 3 satır); tilavet yaklaşık 55 saniyeyi geçmesin
     (Reels aynı video olarak Story'de de paylaşılır; Instagram Story'leri en fazla 60 saniye).
     Anlam için gerekirse bir önceki ya da sonraki ayeti de aralığa kat.
   - **Şablon (v3, `scripts/reels.py`, 1 Kasım 2026'dan itibaren):** Etiketin altında ince bir
     ilerleme çizgisi (ayette altın, hadiste gümüş), altında kanca, sonra metin. Ayette Arapça
     altın renkte, okunan ayet parlar; altında ayetlerin **tam meali baştan soluk** durur ve okunan
     ayetin kelimeleri Arapçayla birlikte yanar. Hadiste metin gümüş renkte, parça parça parlar;
     ravi satırı küçük ve soluk; hadis Reels'inde altın renk yoktur. Metnin altında sırasıyla:
     referans (hadiste "· Grade: …" ile), sabit slogan (`config.yaml` → `reels.slogans`: "Follow &
     Share The Qur'an" / "Follow & Share The Sunnah"), hesap adı (27 punto). Son ayet/parça bitince
     kalan metin 0,5 sn içinde yumuşakça yanar; 0,6 sn sonra slogan yerini caption'ın kapanış
     cümlesine (fildişi) bırakır. Tilavet satırı videoda yoktur, caption'da vardır. Uzun metinlerde
     önce meal (ve kapanış satırı) küçülür (46 → en az 34), Arapça 60'ın altına ancak meal 34'e
     indiyse iner (en az 44); sığmazsa kod reddeder (`too long`), daha kısa bir aralık seç.
   - **Sahibinin istekleri (yalnızca ana ajan, sahibi açıkça isteyince):** belli bir kâri
     `add-reel --reciter <config'teki id>`; kuyruktaki bir Reels'i değiştirmeden başka bir günün aynı
     slotuna taşımak `enqueue.py move --slot <eski> --to <yeni> --reason "..."` (içerik, caption, video ve
     onay aynı kalır). Günlük çalışma bunları kendiliğinden kullanmaz.
     Eski (v2) öğeler kendi şablonlarıyla kalır; yeniden çizilen (`rerender`) öğe v3 olur.
   - **Kanca ve kapanış videoya basılır:** kanca = caption'ın ilk satırı, kapanış = caption'ın
     kapanış cümlesi, harfi harfine. Bu yüzden kanca en fazla 60 karakter (videoda 1-2 satır),
     kapanış cümlesi tek satır ve en fazla 90 karakter; ikisinde de emoji olmaz (font çizemez).
     Kapanış cümlesi referanstan sonra ayrı bir paragraftır. Kod bunları denetçiden önce (`--check`)
     kontrol eder; bir şey uymazsa metin kesilmez ya da kısaltılmaz, reddedilir ve sen yeniden
     yazarsın. Onaydan sonra caption değişmediği için aynı kontrol tekrar geçer.
   - **Caption:** kanca, 1-2 cümle, referans, kapanış, 3-5 etiket ("Recitation" satırını yazma).
   - **Kanca çeşitliliği:** Tek bir kalıba bağlı kalma; her Reels'te farklı bir tür dene ve aynı
     türü üst üste kullanma. Kod, son 10 Reels kancasıyla aynı iki kelimeyle başlayan kancayı
     reddeder. Örnek türler (hepsi metnin söylediğine dayanır, abartı ve korkutma yok):
     - Soru: "Ever feel like your duas go nowhere?"
     - Bir duyguya isim koymak: "For the nights you can't switch off"
     - Varsayımı kırmak: "The strong one is not who you think"
     - Merak: "The dua Yunus made in the dark"
     - Bir ana hitap: "If you're reading this at 2am"
     - Hikâye girişi: "A man asked the Prophet ﷺ one question"
     - Zıtlık: "Not your looks. Not your wealth."
     - Günün bir anı: "Before you pick up your phone tomorrow"
     - Allah'ın bir vaadi: "Allah says He is near"
     - Küçük bir meydan okuma: "Try this for one week"
     - Kime gönderileceği: "For the friend who carries everyone"
     Aynı çeşitlilik fotoğraf gönderilerinin ilk satırı için de geçerli.
   - **Kod kontrolü (denetçiden önce):**
     `python3 enqueue.py add-reel --check --entry <ID> --slot <slot anahtarı> --caption-file <dosya> --theme "<tema>"`
     Bu, kart kurallarına ek olarak Reels karesini planlar ve çizileni kaynakla karşılaştırır
     (Arapça kelime kelime, satır aralığı, meal, kanca, kapanış, taşma). `CHECK OK` olmadan ilerleme.
   - **Denetçi:** her Reels için **yeni** bağımsız denetçi; 6. adımdaki 2b maddesiyle Reels
     karesini de açıp kontrol eder. Kararı `review_log.py` ile kaydet. Onaydan sonra hiçbir şey değişmez.
   - **Kuyruk:** `python3 enqueue.py add-reel --entry <ID> --slot <slot anahtarı> --caption-file <dosya> --theme "<tema>" --review "<özet>"`
     Oluşan `queue/<slot>.jpg` (bitmiş kare; panel kartı ve kapak) dosyasını Read ile aç.
   - **Ayet Reels'inde tilavet:** Kâriyi `enqueue.py` sırayla seçer (`config.yaml` →
     `reels.recitation.reciters`, ağırlıklı: popüler sesler daha sık) ve caption'ın en altına
     "Recitation: <ad>" satırını kendisi ekler.
     Öğe `audio_pending` olarak girer. GitHub `reel-audio` işi push'tan sonra ayetleri
     everyayah.com'dan tek tek indirir ve videoyu onaylı düzenden yeniden çizer; her ayet tam kendi
     tilaveti süresince parlar. Çizilen düzenin denetçinin gördüğüyle birebir aynı olduğunu
     `layout_hash` kanıtlar; değilse önizleme sese göre uzatılır (`audio.timing`'de yazar).
     Atanan kâride ayet yoksa sıradaki kâriler denenir; hiçbirinde yoksa Reels sessiz çıkar ve
     "Recitation" satırı silinir. Sesi eklenmemiş ayet Reels'i yayınlanmaz. Hadis Reels'leri sessizdir.
7f. **Kâri kaydı:** Yayıncı her paylaşımı `history/posted.jsonl`'a yazarken o ayetle birlikte giden
   tilaveti de yazar (`recitation`: `reciter`, `reciter_name`, `on`: reel / story). Sessiz içeriklerde bu
   alan yoktur. İleride aynı ayeti başka bir kâriyle tekrar paylaşmak gündeme gelirse bu kayda bakılır;
   şimdilik tekrar kuralı (365 gün) kâriden bağımsız geçerlidir.
7e. **Reels'in Story'si:** `config.yaml` → `reels.stories_from` anından (UTC) itibaren yayıncı her Reels'i
   paylaştıktan hemen sonra aynı videoyu Story olarak da paylaşır; ayrı çizim ya da denetim gerekmez.
   Video 60 saniyeden uzunsa ya da Story reddedilirse Story atlanır (`story_error`), Reels etkilenmez.
7d. **Ayet gönderilerinin Story'si** (yalnızca sahibinin istediği fotoğraf gönderileri için): `enqueue.py add` ayet gönderileri için Story'yi kendiliğinden
   tilavetli 9:16 video olarak hazırlar (`story_video`, `story_audio`; kâri sırası Reels'le ortak).
   Story, Reels'le aynı şablondadır (v2, kancasız): ayetler altın, okunan ayet parlar, sonda bütün
   meal görünür; GitHub her ayeti kendi tilaveti süresince yakar. Ayetler bu kareye sığmazsa Story
   eski biçimde (kartın yukarıdan aşağı belirmesi) hazırlanır. Hadis gönderilerinin Story'si kartın
   görselidir (gümüş).
   GitHub sesi ekler; eklenemezse ya da video reddedilirse yayıncı görsel Story'yi atar, gönderi
   hiçbir durumda etkilenmez. Story'siz çıkmış bir ayet gönderisine sonradan tilavetli Story:
   `python3 enqueue.py add-story --source <gönderi slotu> --at <UTC zaman>`.
   Panelde ayrı kart açılmaz: Story yayınlanınca videosunu yükleyip **kaynak gönderinin** satırına
   `story_video_url`, `story_audio` ve `story_kind: "video"` yaz.
7c. **Haftalık carousel** (10 Kasım 2026'dan beri kapalı, `carousel.enabled: false`; slot çıkmaz):
   `slots` çıktısında `carousel` türünde boş slot varsa (haftada bir):
   tek bir tema seç (son 4 carousel'den farklı; `notes/strategy.md` en iyi temaları söylüyorsa
   onlardan), aynı temada 5 içerik seç (ayet, hadis ya da karışık; hepsi bağlamdan bağımsız,
   tam cümle, son 365 günde paylaşılmamış). Kapak başlığı kısa ve aranabilir olsun
   ("5 Qur'an passages on patience", "5 duas from the Sunnah"); ayet aralığı varsa
   "verses" değil "passages" de. Caption'da her içeriğin referansı ayrı satırda. Önce kod kontrolü:
   aşağıdaki komutun aynısını `--check` ile çalıştır, `CHECK OK` olmadan ilerleme. Sonra **denetçi
   tüm seti birlikte** incelesin (her öğe + başlık + caption); kararı kaydet. Onaydan sonra
   hiçbir şey değişmez. Sonra:
   `python3 enqueue.py add-carousel --entries <id1,id2,...> --slot <tarih>_carousel --title "<başlık>" --subtitle "<alt başlık>" --caption-file <dosya> --theme "<tema>" --review "<özet>"`
   Kapak görselini (`queue/<slot>_0.jpg`) Read ile açıp kontrol et.
8. **Kaydet:**
   ```bash
   cd .. && git add queue history && git commit -m "content: <tarih> <id'ler>" && git pull --rebase && git push
   ```
9. **Kontrol panelini güncelle** (aşağıdaki "Kontrol paneli" bölümü).
10. **Açık sorunlar:** Bu çalışmada fark ettiğin her sorunu "Açık sorunlar" bölümündeki gibi kaydet,
   commit + push et ve panelde `issues/<id>` belgesini yaz.
11. **Rapor:** En üstte sorunlar (başarısız/kaçan gönderi, boş bırakılan slot),
   sonra eklenenler (slot, id, tema). Sorun yoksa tek satır yeterli. Bu rapor
   çalışma bittiğinde sahibine bildirim olarak gider.

## Kontrol paneli

Panel: https://claude.ai/artifact/3t2rUDYs4j5aEiSAwc2NEJ (sahibin canlı takip sayfası).
Her çalışmanın (günlük, haftalık, ana ajan değişiklikleri) sonunda:

1. `python3 scripts/panel_rows.py /tmp/panel` → satır dosyaları.
2. Yeni kuyruk görsellerini panele yükle: `Artifact` aracı, `action: "publish"`,
   `url` = panel adresi, `asset: true`, `file_paths` = yeni `queue/*.jpg`, `queue/*_story.jpg`
   ve `queue/*.mp4` dosyaları. Dönen url'leri ilgili satır dosyasına ekle: gönderi görseli
   `image_url`, Story görseli `story_url`, Reels videosu `video_url` (Reels satırında
   `image_url` olarak Reels'in kendi kartını kullan; `audio_pending` Reels'in videosunu ses
   eklenince yükle, "Panel senkronu" bunu tamamlar; `story_audio.done` olan gönderilerin
   `queue/<slot>_story.mp4` videosunu da yükleyip `story_video_url` yaz). Carousel'de tüm kartları
   (`queue/<slot>_0.jpg` ... ) yükle: kapak `image_url`, hepsi sırayla `card_urls` listesi.
3. `ArtifactData` ile yaz (`url` = panel adresi; önce `list` ile mevcut sürümleri oku,
   var olan belgelerde `if_version` ver; tek `batch` çağrısı kullan):
   - `queue/<slot>` ← `/tmp/panel/queue/<slot>.json` (zaten yüklü görseli tekrar yükleme;
     mevcut `image_url` değerini koru)
   - `meta/state` ← `/tmp/panel/meta/state.json` (çalışma saatini script saatten damgalar; elle yazma)
   - `reviews/<YYYY-MM-DD>` ← `/tmp/panel/reviews/<gün>.json` (denetim kayıtları; script hazırlar)
   - `issues/<id>` ← `/tmp/panel/issues/<id>.json` (açık sorunlar; durumu değişenleri yaz)
   - `log/<YYYY-MM-DD>` ← o günün belgesinin `entries` listesine bu çalışmanın adımlarını
     ekle (`{"ts", "agent", "text"}`; `ts` değerini `date -u +%Y-%m-%dT%H:%M:%SZ` ile al, tahmin etme; agent: Planlayıcı, Küratör, Metin yazarı, Denetçi,
     Tasarımcı, Analist, Ana ajan). Belge yoksa `{"day": "...", "entries": [...]}` ile oluştur.
4. 14 günden eski `queue/*` panel satırlarını ve 30 günden eski `log/*` belgelerini sil.

Panel güncellemesi başarısız olursa işi durdurma; 2 dakika arayla 2 kez yeniden dene, yine olmazsa
"Panel senkronu" bölümündeki "Panele yazılamazsa" adımıyla sorunu repoya kaydet ve raporda belirt.

Panel, yayınlanan gönderiyi paylaşımdan sonra 24 saat "Kuyruktaki gönderiler"de
"Yayında" olarak gösterir; sonra yalnızca "Yayınlananlar" tablosunda kalır (sayfa kendisi yapar).

## Panel senkronu (her slottan sonra)

GitHub yayıncısı panele yazamaz; paylaşımları repoya kaydeder. Bu kısa çalışma repodaki
durumu panele taşır ve yorum yanıtlarını yürütür. İçerik üretmez, kuyruğu, görselleri veya
config'i değiştirmez; yalnızca `comments/outbox/` ve (aşağıdaki "Panele yazılamazsa" durumunda)
`notes/issues.json` için commit atar.

**Panele yazılamazsa** (yazma ya da yükleme onay/izin, ağ veya sunucu hatasıyla reddedilirse):
2 dakika bekleyip aynı yazımı en fazla 2 kez daha dene. Yine olmazsa panele yazmayı bırak, kalan
karşılaştırmaları yine yap ve sorunu repoya kaydet:
`python3 scripts/issues.py add --kind publish --source "Panel senkronu <saat dilimi>, <tarih>" --ref "panel" --title "Panel senkronu panele yazamadı" --detail "<hata metni; panelde eksik kalanlar: yayına geçen gönderiler, yüklenemeyen videolar, yapılamayan kontroller>"`
→ yalnızca `notes/issues.json`'ı commit + push et. Sonraki senkron ya da günlük çalışma bu kaydı ve
eksikleri panele taşır. Raporun en üstüne "Panel güncellenemedi" yaz.

1. `git pull` (repo yoksa Kurulum'daki gibi klonla).
2. `python3 scripts/panel_rows.py /tmp/panel`.
3. Panelden `queue` koleksiyonunu `ArtifactData list` ile oku. Her repo satırı için yalnızca
   `status`, `media_id`, `posted_at`, `error`, `story_kind` alanlarından farklı olanları `update` ile yaz
   (`if_version` ver; `image_url`, `story_url`, `video_url`, `card_urls`'e dokunma; repoda
   olmayan alanı yazma). Panelde hiç olmayan bir satır varsa ekleme, raporda belirt
   (`panel_rows.py` sahibinin panelden kaldırdığı `dismissed` satırları zaten üretmez).
   Repoda açık olup panelde olmayan sorunlar için `issues/<id>` ← `/tmp/panel/issues/<id>.json` ekle.
   Tüm yazımlar tek `batch`.
4. Bu çalışmada "Yayında"ya geçen her gönderi için `log/<YYYY-MM-DD>` belgesine
   `{"ts": <posted_at>, "agent": "Yayıncı", "text": "<referans> yayınlandı (<İstanbul saati>)…"}`
   ekle (Story/carousel/Reels olduğunu belirt). Gün belgesi `posted_at`'in UTC günüdür.
5. Sorun kontrolü: `publish_at` 20 dakikadan eski olup repoda hâlâ `ready`, `publishing` veya
   `audio_pending` olan, `error`'unda "recitation could not be added" yazan `hold` Reels, ya da
   `failed` / `missed` olan gönderi var mı? (`dismissed` alanı olanları sahibi gördü ve kaldırdı: sayma.) **Tilavet eklenen Reels:** repoda `audio.done: true`
   olup panel satırında `audio.done` olmayan her Reels ya da Story öğesi için `queue/<slot>.mp4`'ü
   panele yükle, satırın `video_url`, `audio`, `status`, `publish_at` ve `caption` alanlarını
   güncelle; `story_audio.done` olup panelde `story_video_url` olmayan gönderiler için
   `queue/<slot>_story.mp4`'ü yükleyip `story_video_url` ve `story_audio` yaz. Varsa en üstte bildir ve
   `log`'a "Ana ajan" olarak not düş. Yayıncıyı veya kuyruğu kendin değiştirme.
6. **Zamanlama kontrolü (yalnızca karşılaştır, değiştirme):** aşağıdaki "Senkron zamanlaması"
   bölümünün 1-3. adımlarıyla görevlerin saatlerini config ile karşılaştır. Uyuşmazlık varsa
   **hiçbir zamanlanmış görevi değiştirme, oluşturma ya da silme**; açık sorun kaydet ve işine devam et.
7. **Yorumlar:** aşağıdaki "Yorum yanıtları" adımlarını uygula.
8. Fark ettiğin sorunları "Açık sorunlar" bölümündeki gibi kaydet ve `issues/<id>` panel
   belgesini yaz.
9. Rapor: en üstte onay bekleyen yorum sayısı ("2 yorum yanıtı onayını bekliyor") ve sana
   bırakılan yorumlar; sorun yoksa tek satır ("Panel güncel: X yayında, sorun yok").

### Senkron zamanlaması

Senkron görevlerinin saatleri `config.yaml` slotlarından hesaplanır; elle saat yazma.
**Zamanlanmış görevleri yalnızca sohbetteki ana ajan değiştirir.** Kimsenin bakmadığı çalışmalar
(senkron, günlük içerik, haftalık analist) bir görevi değiştirmeye kalkarsa onay bekleyip takılır ve
sahibi bunu yalnızca bildirimlerde görür; bu yüzden onlar yalnızca karşılaştırır ve panele yazar.

1. `python3 scripts/sync_schedule.py` → olması gereken görevler (`tasks`: `name`,
   `cron_expression`) ve ortak `prompt`.
2. `list_triggers` ile adı "Halal Algorithm – panel senkronu · " ile başlayan görevleri bul.
3. Ada göre eşleştir: cron farklı mı, listede olup görevi olmayan ya da görevi olup listede
   olmayan saat dilimi var mı? Görev metni (prompt) script'tekinden farklı mı?
4. **Kimsenin bakmadığı bir çalışmaysan:** fark varsa hiçbir görevi değiştirme. Şu başlıkla açık
   sorun kaydet (aynı başlıklı açık kayıt varsa script yenisini açmaz) ve panelde `issues/<id>`
   belgesini yaz, sonra işine devam et:
   `python3 scripts/issues.py add --kind other --source "<ajan, tarih>" --ref "senkron görevleri" --title "Senkron görevlerinin saatleri config ile uyuşmuyor" --detail "<görev: şu an → olması gereken>"`
5. **Ana ajansan (sohbet):** farkları uygula. Cron farklıysa `update_trigger` ile yalnızca
   `cron_expression`'ı güncelle; yeni bir saat dilimi gerekiyorsa `create_trigger` (`name`,
   `cron_expression`, `prompt` = script'teki prompt, `initiation`: "human_request", bildirim: push);
   artık slotu olmayan saat dilimindeki görevi `delete_trigger` ile sil. Görev metnini yalnızca sahibi
   isterse değiştir. Log'a "Ana ajan" olarak tek satır yaz (eski → yeni saat) ve varsa açık sorunu kapat.

Ana ajan slot saatlerini değiştirdiğinde commit + push'tan hemen sonra 5. adımı uygular. Değişiklik
ileri bir tarihte geçerli oluyorsa (`from` / `until`), o tarih gelince senkron çalışması uyuşmazlığı
panele açık sorun olarak yazar; ana ajan o zaman uygular.

## Elle gönderiler (panelden onay ve paylaşım)

Sahibinin elle yapılan içerikleri (Guess the Surah, trivia, hikâye videosu vb.) panelin
**"Elle gönderiler"** bölümünde onayını bekler. Sahibi videoyu izler, caption'ı gerekirse düzeltir ve
**Paylaş**, **Revize iste** (notuyla) ya da **Reddet** der. Bunlar denetçi / `review_log` / `integrity`
adımlarından geçmez: son kontrol sahibindedir (sahibinin kararı, 12 Kasım 2026). İçerik hazırlanırken
"Değişmez kurallar" ve `notes/owner_chat/` kuralları yine geçerlidir (ayet/hadis yalnızca kaynaktan,
doğrulayıcı alt ajan).

Repo: `manual/<id>/` (`video.mp4`, `cover.jpg`, `post.json`), script `scripts/manual_post.py`.
Panel belgesi `manual/<id>`: `title`, `format`, `caption`, `verses`, `reciter`, `seconds`, `status`,
`video_url`, `image_url`, `created_at`, `version`, `note` (revize notu), `notes` (eski notlar),
`decided_at`, `slot`, `media_id`, `posted_at`, `error`, `ai_label` (sahibinin paneldeki "AI etiketi ekle"
anahtarı; yoksa `false`).
Durumlar: `pending` → (sahibi) `approved` | `revision` | `rejected` → (paylaşım görevi) `queued` →
`published` | `failed`.

Kuyruk öğesi düzenli gönderilerle aynı yayıncıdan çıkar, şu farklarla: `slot` = `<gün>_handmade-<SSDD>`,
`entry_id` = `manual:<id>`, `manual: true`, `trial: false`, `story: false` (Story yok), tilavet
rotasyonuna girmez (`audio` alanı yok). Yayıncı `history/posted.jsonl` satırına `source: "manual"` yazar;
gece istatistikleri bunları eskisi gibi `insights.json` → `manual_posts` içinde tutar.

### Ana ajan: yeni elle gönderi ekleme
1. Video, kapak (videodan bir kare, `.jpg`) ve caption hazır olsun; sahibine sohbette de gönder.
2. `python3 scripts/manual_post.py add --id <YYYY-MM-DD-kisa-ad> --title "<Başlık>" --format "<Guess the Surah | Trivia | ...>" --video <mp4> --cover <jpg> --caption <txt> --verses "<20:25-28, ...>" --reciter "<Mishary Alafasy>"`
   (revizyonda aynı id ile `--replace`; sürüm numarası artar).
3. `git add manual/<id>` → commit + push.
4. Panele yükle: `Artifact` (publish, `url` = panel, `asset: true`, `file_paths` = `manual/<id>/video.mp4`,
   `manual/<id>/cover.jpg`); dönen url'ler `video_url` ve `image_url`.
5. `ArtifactData` → `manual/<id>`: yeni gönderide `set` (`/tmp/manual_panel/<id>.json` + iki url),
   revizyonda `update` (`if_version`; aynı alanlar, `note` boş).
6. Sahibine tek satır: "Panelde onayını bekliyor."
**Revize istekleri:** sahibinin sohbetinde işe başlarken panelde `manual` koleksiyonunda
`status: "revision"` olan belge var mı bak; varsa sahibine söyle ve notu uygula (2-5. adımlar, `--replace`).

### Paylaşım görevi ("Halal Algorithm – elle gönderi paylaş")
Takvimi yoktur; sahibi panelde Paylaş'a basınca panel bu görevi çalıştırır. Ana ajan da sahibi sohbette
"paylaş" derse aynı adımları uygular. Kimse izlemez: soru sorma.
1. Kurulum'daki gibi `git pull`.
2. `ArtifactData list` → `manual`. `status: "approved"` olan her belge için sırayla:
   a. Belgedeki `caption`'ı **harfi harfine** bir dosyaya yaz (düzeltme, kısaltma, ekleme yok).
      `python3 scripts/manual_post.py enqueue <id> --caption <dosya>`; belgede `ai_label` tam olarak `true` ise
      sonuna `--ai-label` ekle (Instagram'ın AI etiketi yalnızca yayın anında eklenebilir), değilse ekleme;
      kendin karar verme. Çıktıdaki `ai_label` belgedekiyle aynı olmalı. `REJECT` dönerse belgeye
      `status: "failed"`, `error: "<sebep>"` yaz ve sonrakine geç.
   b. `python3 scripts/panel_rows.py /tmp/panel` → panelde `queue/<slot>` satırını `set` ile yaz
      (`/tmp/panel/queue/<slot>.json` + belgedeki `image_url` ve `video_url`).
   c. `git add queue/<slot>.json manual/<id>/post.json` → commit ("manual: queue <id>") + push
      (önce `git pull --rebase`).
   d. Belgeyi `update`: `status: "queued"`, `slot`, `queued_at` (`date -u`).
   e. Bu çalışmada en az bir gönderi kuyruğa aldıysan, hepsi bittikten sonra **bir kez**
      `python3 scripts/kick_publisher.py`. Yayıncı "Chain the next run" adımında uyuyorsa onu durdurup
      yeni çalışma başlatır (gönderi ~2-3 dakikada çıkar); başka bir adımdaysa dokunmaz, o çalışma
      bitince zincir zamanı geçmiş gönderiyi görüp 5 dakika içinde yeni çalışma başlatır.
      Dönen `action`'ı rapora yaz; `error` dönerse sadece raporda söyle (zincir yine yakalar).
3. Repodaki `post.json`'u panelden farklı olan `rejected` / `revision` belgeleri için
   `manual_post.py mark <id> rejected|revision --note "<not>"`, commit + push.
4. `log/<gün>` belgesine "Ana ajan" kaydı ("Elle gönderi kuyruğa alındı: <başlık>").
5. **Yayını bekle** (yalnızca bu çalışmada kuyruğa aldıkların için): `restarted` / `dispatched` ise gönderi
   genelde 2-5 dakikada çıkar; `none` (yayıncı meşgul) ise en geç ~25 dakika. 40 dakikaya kadar
   1-2 dakikada bir `git pull` ile `queue/<slot>.json` durumuna bak; sonuçlanınca beklemeyi bırak. `published` ya da `failed` olunca:
   - Panel belgesi `manual/<id>` ve panel satırı `queue/<slot>`: `status`, `media_id`, `posted_at`, `error`.
   - `published` ise kayıtlar (`notes/owner_chat/content_log.md`): "Kullanılan ayetler ve hadisler"
     listesinde formatın altına bir satır (gün, kâri, ayetler), "Ayrıntılı kayıt" tablosuna bir satır
     (UTC saat, format, içerik, caption ilk satırı, istatistik sütunları "—"), "Paylaşılan caption'lar"a
     tam caption. Quiz ise `samples/README.md` → "Used verses" satırına ekle. Commit + push.
   - 40 dakikada sonuçlanmazsa belgeye dokunma ve raporda söyle; sonucu sonraki ana ajan işler.
6. Rapor (Türkçe, kısa): ne kuyruğa alındı, ne paylaşıldı, hata.

## Yorum yanıtları (kendi gönderilerimize gelen yorumlar)

Akış: GitHub `comments-fetch` saatte bir yeni yorumları `comments/inbox.json`'a yazar →
senkron çalışması her yeni yorum için panele taslak koyar → sahibi panelde onaylar, düzenler
veya reddeder → sonraki senkron çalışması onaylananları `comments/outbox/`'a yazıp push eder →
GitHub `comments-send` gönderir ve sonucu `comments/sent.jsonl`'a yazar. Başka hesapların
gönderilerine asla yorum yazılmaz; API buna izin vermez, bu sistem de yapmaz.

**Panel belgesi** `comments/<comment_id>`: `comment_id, media_id, permalink, post_ref, slot,
username, text, ts, category ("reply" | "escalate" | "ignore"), reason, draft, status, reply,
approved_at, sent_at, reply_id, error`. `status`: `pending` (taslak onayda) · `escalated`
(sahibine bırakıldı) · `ignored` · `approved` (sahibi onayladı, `reply` = gönderilecek metin) ·
`rejected` · `sending` · `sent` · `failed` · `skipped` · `answered_in_app` (sahibi uygulamadan
kendisi yanıtladı). `approved` ve `rejected`'ı yalnızca sahibi (panel) yazar; sen yazma.

Her senkron çalışmasında, sırayla:

1. `comments/inbox.json`, `comments/sent.jsonl` ve panelin `comments` koleksiyonunu oku.
2. **Sonuçları işle:** `sent.jsonl`'daki her kayıt için panel belgesi `approved` veya `sending`
   ise `status` = kayıttaki durum (`sent` / `failed` / `skipped`), `sent_at` = `at`, `reply_id`,
   `error`. Inbox'ta `answered: true` olup panelde `pending` / `escalated` olanı `answered_in_app` yap.
3. **Yeni yorumlar** (inbox'ta olup panelde olmayan, `answered: false`): her birini sınıflandır,
   gerekiyorsa taslak yaz, panele `set` ile ekle (`if_version` yok, yeni belge). Gönderinin
   caption'ını `queue/<slot>.json`'dan oku; yanıt o gönderiye ve yorumun kendisine özel olsun.
   - `reply` → `status: "pending"`, `draft` dolu. Teşekkür, "Ameen", dua, kişisel paylaşım,
     gönderinin kaynağını soran yorum (yalnızca caption'daki referansla yanıtla).
   - `escalate` → `status: "escalated"`, `draft` boş, `reason` tek cümle. Hüküm/fetva veya
     gönderinin ötesinde dini soru, mezhep/akide tartışması, hadisin sıhhatine veya meale
     itiraz, sayfaya eleştiri, siyasi konu, sıkıntı veya kriz belirtisi (bunu raporda en üste koy).
     Emin değilsen `escalate`.
   - `ignore` → `status: "ignored"`, `reason`. Spam, bot, reklam, link, hakaret. Yanıt yok;
     gizleme/silme kararı sahibinin.
4. **Taslak kuralları:** yorumun dilinde (emin değilsen İngilizce), 1-2 kısa cümle, en fazla
   200 karakter; sıcak, sade, yoruma özel; uzun tire (— –) yok. Ayet veya hadis alıntılama, yeni hadis ekleme,
   hüküm verme, "âlimler der ki" deme; link, etiket, "DM at", "takip et" yok; en fazla bir emoji.
   Son 50 yanıtta (panel `reply`/`draft` + `sent.jsonl`) geçen bir cümleyi tekrar etme;
   son 10 yanıtla aynı kelimeyle başlama.
5. **Onaylananları gönder:** panelde `approved` olup `sent.jsonl`'da `sent` kaydı olmayan her
   belge için `comments/outbox/<comment_id>.json` yaz:
   `{"comment_id", "message": <panel reply alanı, aynen>, "approved_at"}`. Sonra
   `git add comments/outbox && git commit -m "comments: send <n> approved" && git pull --rebase && git push`
   ve bu belgeleri `sending` yap. `gh run list -R sedatkaradag/test-repo -w comments-send.yml -L 1`
   ile en fazla 3 dakika bekle; bitince `git pull` ve 2. adımı tekrarla. Bitmezse sonraki
   çalışma tamamlar.
6. `log/<gün>` belgesine `agent: "Yorum ajanı"` ile tek satır: kaç yeni yorum, kaç taslak,
   kaç yanıt gönderildi (yorum metnini log'a yazma).

Tüm panel yazımları tek `batch`, var olan belgelerde `if_version` ile.

## Haftalık analist akışı (pazartesi)

1. Kurulum adımları + `git pull` (veriyi GitHub `nightly` işi günde iki kez günceller;
   `history/insights.json` → `fetched_at` 48 saatten eskiyse açık sorun kaydet ve elindeki veriyle devam et).
2. Veriyi oku ve Python ile hesapla:
   - `history/insights.json`: son 45 günün her paylaşımı. Tema, tür (ayet / hadis) ve slot bazında
     ortalama reach / saved / shares / reposts; Reels için ortalama izlenme süresi (`ig_reels_avg_watch_time`,
     ms), videonun süresine oranı (süre: `queue/<slot>.json` → `audio.video_seconds`) ve atlanma oranı
     (`reels_skip_rate`, ilk 3 saniyede geçenlerin yüzdesi). `account` bloğu: takipçi sayısı, takipçilerin
     aktif olduğu saatler (`online_followers_by_utc_hour`), takipçi ve etkileşen kitle dağılımı
     (`follower_demographics`, `engaged_audience_demographics`: ülke, şehir, yaş, cinsiyet; bu ay).
   - **Önce tutarlılık:** `history/insights.json` → `followers_check.ok` `false` ise hesap düzeyindeki
     sayıları (account_daily, takipçi büyümesi) kullanma; "Hesap istatistikleri tutarsız" sorununun açık
     olduğunu kontrol et (yoksa kaydet) ve raporda bunu yaz. Bir sayıyı yazmadan önce birbirini doğrulayan
     sayılarla karşılaştır: haftalık net takip (follows − unfollows toplamı) ile `history/followers.jsonl`'deki
     takipçi artışı aynı hafta için birkaç kişiden fazla ayrışıyorsa yazma, sorun kaydet.
   - `history/account_daily.jsonl`: her satır tek bir Instagram günü (Pasifik saatiyle gece yarısından gece
     yarısına; 20 Ekim 2026'dan dünkü güne kadar her gün): yeni takip (`follows`), takipten çıkma
     (`unfollows`), toplam erişim (`reach_total`), erişimin takipçi / takipçi olmayan ayrımı (`reach_followers`,
     `reach_non_followers`), görüntüleme (`views_total`), etkileşen hesap (`accounts_engaged`). Erişim tekil
     kişi sayısıdır: günlerin erişimi toplanınca haftanın tekil erişimi çıkmaz, "günlük ortalama erişim" diye yaz.
     Haftalık net büyümeyi ve yeni kitleye ulaşma oranını buradan çıkar.
   - `history/followers.jsonl`: her çalışmada takipçi sayısı (`at`, `followers_count`). Takipçi büyümesini
     (ör. "121 → 335") buradan, aynı saat dilimindeki iki kayıttan al.
   - `history/story_insights.jsonl`: her Story'nin erişimi ve gezinmesi (`navigation`: tap_forward,
     tap_back, tap_exit, swipe_forward). Instagram Story verisini yalnızca 24 saat verdiği için `age_hours`
     küçük olan kayıtlar eksik olabilir; yorumlarken bunu göz önünde tut.
   `insights.json` → `unavailable_metrics` ve `errors`, Instagram'ın değer vermediği ölçümleri gösterir.
   - `history/insights.json` → `manual_posts`: sahibinin elle paylaştığı gönderiler (quiz, trivia, tesbih
     gibi; sistemin paylaşmadığı her gönderi, hesabın gönderi listesinden bulunur). Aynı ölçümler; tema,
     slot ve kâri bilgisi yok, `caption_first_line` ve `permalink` var. Ortalamalara karıştırma; strateji
     notundaki "Elle yapılan testler" tablosunu bunlarla güncelle (aynı yaş kuralı) ve aynı yaştaki ayet
     Reels'leriyle karşılaştır. Arşive alınan ya da silinen gönderiler listede görünmez.
   - **Yaş kuralı:** bir paylaşımın yaşı = `insights.json` → `fetched_at` − `posted_at` (takvim gününe
     bakarak tahmin etme). Ortalamalara yalnızca en az 24 saatlik paylaşımları kat. İki grubu (şablon,
     slot, kâri, format) karşılaştırırken her iki taraf da en az 48 saatlik olmalı; her grubun `n`'ini ve
     yaş aralığını tabloda yaz. Bir grupta 48 saatlik paylaşım yoksa karşılaştırma yapma, "veri yok" yaz.
3. `notes/strategy.md` dosyasını güncelle: en iyi 3 tema, en zayıf 3 tema,
   önerilen tür oranı, saat önerisi (online_followers ve kitle dağılımı varsa ona dayan), takipçi
   büyümesi (yeni takip / takipten çıkma), izleyiciyi tutma (izlenme oranı, atlanma oranı).
   Tarihli kısa bir değişiklik notu ekle.
4. Saatleri sadece güçlü kanıt varsa ve son değişiklikten 14 gün geçtiyse
   `config.yaml` → `reels.slots` (ve varsa `slots`) içinde değiştir; `dry_run` ve slot sayısına dokunma.
   Saat değiştirdiysen senkron görevlerine dokunma; "Senkron zamanlaması" 4. adımdaki gibi açık
   sorun kaydet (ana ajan görevleri günceller).
5. Commit + push, ardından kısa bir haftalık özet yaz.

## Açık sorunlar

Herhangi bir çalışma (günlük, haftalık, senkron, ana ajan) bir sorun fark ettiğinde raporda
söylemekle yetinmez, kaydeder:

```bash
python3 scripts/issues.py add --kind <code|rule|content|publish|other> --source "<ajan, tarih>" \
  --ref "<slot veya id>" --title "<tek cümle>" --detail "<ne oldu, etkisi, varsa öneri>"
```

- `code`: script hatası (ör. çizim hatası yüzünden içerik elendi). Kodu **sen düzeltme**; kaydet.
- `rule`: bir kural esnetildi ya da atlandı (ör. onaydan sonra metin değişti). Ne yaptığını yaz.
- `content`: bir içerik kaynak verideki ya da koddaki bir sorun yüzünden kullanılamadı (ör. kaynakta bozuk
  karakter) veya bir slot boş kaldı. Denetçinin reddedip aynı çalışmada başka içerikle ya da düzeltilmiş
  metinle çözdüğün durumlar sorun değildir, sistemin olağan işleyişidir: zaten Denetim kayıtlarında
  görünür, açık sorun olarak kaydetme.
- `publish`: paylaşım, Story, tilavet veya panel hatası.
Aynı başlıkla açık bir kayıt varsa script yenisini açmaz. Kaydettikten sonra commit + push et,
panelde `issues/<id>` belgesini yaz. Kayıtları yalnızca ana ajan kapatır
(`python3 scripts/issues.py close <id> --resolution "..."`), sahibinin onayıyla.

## Ana ajan (sahibiyle sohbet)

Repo bağlı herhangi bir Claude sohbeti ana ajandır. Sahibinin sohbetinde işe başlamadan önce `notes/owner_chat/README.md`
dosyasını ve oradan bağlanan notları oku (tercihler, açık işler, elle yapılan içerikler ve kullanılan ayet/hadisler). Açık sorunları sahibi panelden takip eder;
sen ancak sahibi isteyince bakarsın. Sahibi doğal dille şunları ister,
sen de dosyaları ve komutları kullanarak yaparsın; her değişiklikten sonra commit + push:

- "Yarının gönderilerini göster" → `enqueue.py list`, ilgili `queue/*.jpg` dosyalarını
  ve caption'ları göster.
- "Şunu değiştir / şunu çıkar" → ilgili `queue/<slot>.*` dosyalarını sil, içerik akışının
  3-8. adımlarıyla o slotu yeniden doldur.
- "Saatleri değiştir / slot ekle" → `config.yaml` → `reels.slots` (carousel: `carousel.slot`,
  varsa fotoğraf slotları: `slots`); push'tan sonra "Senkron zamanlaması" 5. adımı uygula.
- "Canlıya geç" → `dry_run: false`. "Durdur" → `paused: true`.
- "Yorumları göster / şu yorumu yanıtla" → "Yorum yanıtları" bölümü. Sahibi sohbette bir
  yanıtı açıkça onaylarsa panel belgesini `approved` yap (`reply` = onaylanan metin,
  `approved_at` = şimdi) ve 5. adımı hemen uygula.
- "Bunu panele koy" / elle yapılan bir video hazır → "Elle gönderiler" → "Ana ajan: yeni elle
  gönderi ekleme". Sahibi sohbette "paylaş" derse "Paylaşım görevi" adımları.
- "Nasıl gidiyor?" → `history/posted.jsonl`, `history/insights.json`, `notes/strategy.md`
  özetini ver.
- Kural değişikliği istenirse bu dosyayı (AGENT.md) güncelle; sonraki çalışmalar onu izler.
