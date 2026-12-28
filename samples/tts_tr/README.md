# Türkçe ücretsiz TTS denemesi (28 Ara 2026)
Aynı metin (at videosundan, henüz onaylanmadı) sekiz motorla okundu. Kod: `tts-work` dalı, `tts/tr/` + `.github/workflows/tts-tr.yml` (model işleri yazma yetkisiz çalışır; çıktı `tts-out-tr`, `tts-out-tr2`).
| Motor | Lisans | Tanıyıcı hatası (whisper large-v3) | Ses | Not |
|---|---|---|---|---|
| VoxCPM2 (openbmb, 2B) | Apache-2.0 | %0 | erkek, tarifle üretiliyor | her tohum başka ses verir: beğenilen kayıt referans yapılmalı; `torch 2.9.1`, `transformers<5` |
| Yazgı-TTS-1 (erkamk) | Apache-2.0 | %0 (male-01..03) | 8 hazır ses | duygu az |
| Seslen 0.3.16 | kod MIT, ağırlık CC BY-SA 4.0 | %0 (ege, serdar) | 16 ses, otomatik duygu | yapay ses olduğu belirtilmeli; `tokenizers<0.23` |
| Chatterbox Multilingual | MIT | %0 (rakam yazımı dışında) | kanal sesi (am_echo) | İngilizce referans, aksan olabilir |
| EMA Lightning 1.3.0 | Apache-2.0 | ~%0 | tek ses, kadın perdesi (251 Hz) | duygu kontrolü yok |
| Edge/Azure Ahmet, Emel | Azure ücretsiz katman 0,5 Mn karakter/ay, hesap gerekir | ~%0 | hazır sesler | edge-tts yalnız örnek için kullanıldı |
| OmniVoice | Apache-2.0 | "işte bu" -> "iç bu" | klon | elendi |
| Trendyol-TTS | MIT etiketi, kart "araştırma/prototip" diyor | ufak hata | VoxCPM2 tabanlı | elendi |
Elenen lisanslar (ticari kullanım yok): Piper tr, XTTS-v2, MMS-TTS, F5-TTS-Turkish. ElevenLabs ücretsiz plan: ticari lisans yok.
