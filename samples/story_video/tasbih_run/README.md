# Tasbih run (trial Reel, owner's reference Instagram DgiJ_FKvLXW)

First-person run: you see your own legs and white sneakers, you run on a cloud and jump to the next one, 100 times,
over a valley with a river, fields, villages and wooded mountains at sunset. Each cloud has a little waterfall under it.
Every landing is one count (1 to 100, bar under the number). At 100 you land on a meadow with flowers, blossom trees
and the river, the sky turns to day, the legs leave the frame and the view rests on the garden. Only SubhanAllah on
screen, no voice, no music.

- Text: `build_script.py` cuts سُبْحَانَ اللَّهِ from Sahih al-Bukhari 6405 and "Glory is to Allah" from Jami` at-Tirmidhi 3466;
  the caption's hadith (100 tasbih = 1000 good deeds) is Jami at-Tirmidhi 3463, as in the source. Hook lines are ours.
- Scene: `page.html`, three.js 0.170 (npm; `vendor/three.module.min.js` is not committed: `npm i three@0.170.0` and copy
  `build/three.module.min.js` there). WebGL draws at 720x1280, the text overlay at 1080x1920. Comic Neue (OFL) in fonts/.
- Timing: landing k at 3.85 + (k-1) s, cloud spacing 17 m, jump 0.62 s; the hook runs on a long first cloud. END ≈ 107.75 s.
- `python3 stills.py OUT t1 t2 …` for stills; `python3 make.py OUT` renders (about 1.3 s a frame on 2 cores, ~70 min),
  `audio.py` synthesizes the sound: wind, cloud steps, whoosh, landing poof + soft bell (brighter every 10,
  arpeggio at 25/50/75), swell + birds + stream at 100.
