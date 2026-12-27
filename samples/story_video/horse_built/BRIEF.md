# Horse video (Al-'Adiyat 100:1-2) - brief, 27 Dec 2026
Owner: "atla baslayalim, her seyi dikkate alarak". Rules: notes/owner_chat/animal_videos/README.md. Status 27 Dec 13:05: full film rendered (54.2 s, 720x1280 plates, 16 samples) and sent to the owner in chat; panel only after his OK. Loudness -11 LUFS because he found -14.5 too quiet. Measured: motion 6.6 (first 3 s 8.2), still 2 %, brightness 135; calmest part 25-35 s (2.2-3.0). Render: 1367 frames in 40 parts took about 65 min (20 machines at a time), scenes C-N were built in about 35 min.

## Why these choices
- Horse: its skeleton alone reads as a horse; big in frame, white bones on plain blue sky (what the camel and giraffe references do in the first 3 s). Bones in the air at frame 0, body complete by 2-2.5 s, real skin saved for the end.
- Verse 100:1-2 instead of 16:8: recitation 6.5 s (Alafasy) against 12.7 s, and both verses are pictures: galloping and panting, sparks from the hooves. Tail after "Allah did" about 8.5 s (bee: 17 s). Both verses unused. Most commentators read them as horses (the translation in our data says horses).

## Script (read in the video; waiting for approval)
1 You're making an animal that runs on *four toes.* 2 At *seventy* kilometers an hour!
3 But it's as heavy as *six people.* Those toes will *break.* 4 So you wrap each one in a giant *toenail.* That's a *hoof.*
5 Now every step lands like a *hammer.* 6 So you put *springs* in its legs.
7 Now it's fast. But its muscles are running out of *air.* 8 So you hide a spare tank of *blood* inside. It opens when it runs.
9 Now it's too *hot.* You make it sweat. But the sweat gets stuck in its *fur.* 10 So you mix in something like *soap!*
11 But something is coming from *behind.* 12 So you move its eyes to the *sides.* Now it sees almost all *around.*
13 And lying down to sleep is *risky.* 14 So you *lock* its knees. Now it can sleep *standing up.*
15 *Congratulations.* You just made a *horse.* 16 *No.* You didn't. 17 *Allah* did.
[100:1-2, Alafasy, meaning on screen] [logo 1.4 s]

## Shots, objects, labels
A bones fly in, skeleton breaks into a gallop on open grass, blue sky; 70 KM/H counts up at 3-4.5 s | B six people on a scale against the horse, 500 KG; toe bone cracks | C hoof closes over the toe, a human hand and fingernail beside it |
D 1.2 TONS ON ONE TOE, tendons stretch and recoil next to a pogo stick | E muscles on, gallop | F see-through side, spleen as a red tank, +40% RED CELLS | G sweat beads under the coat, soap bar, white foam |
H shadow in the grass behind, eyes slide to the sides, 350 degrees ring | I night, padlock on the knee, eyes close | J real skin and mane sweep on in one gallop stride | K sunset, herd with a foal, "No." | L dawn gallop, breath, sparks from the hooves with 100:1-2 | logo.
Cover: finished horse, clean sky, no text.

## Facts and sources
- One toe on each foot, up to 70 km/h: Science News on McHorse et al. 2017 (Proc R Soc B 284:20171174, Harvard). Guinness: 70.35 km/h over two furlongs.
- The hoof is the equivalent of a toenail: New York Institute of Technology (Solounias et al. 2018).
- Peak force on one foreleg at 17 m/s is 24.7 N per kg, about 2.5 times body weight: Witte et al. 2006, J Exp Biol 209:4389. For 500 kg that is about 1.2 tons.
- Spring-like tendons halve the muscle work, "pogo stick": Wilson et al. 2001, Nature 414:895. No muscle below the knee and hock: Self Davies et al. (RVC).
- The spleen stores red cells and releases them in exercise, haematocrit about 40 % above baseline on average: MSD/Merck Veterinary Manual.
- Latherin, a detergent-like sweat protein that wets the waterproof coat: McDonald et al. 2009, PLoS ONE 4:e5726.
- View up to 350 degrees, blind spots in front and behind: UC Davis Center for Equine Health.
- Stay apparatus, kneecap locks, light sleep standing (REM only lying down): Oregon State University, University of Illinois. Say "can sleep standing up", never "never lies down".
- 500 kg against six people of about 80 kg.

## Models
- Skeleton: "Horse Skeleton" by Diego Lujan Garcia, Sketchfab eaca504567604e879b8ab2cf2763025e, CC BY (credit in the caption), 135.5k triangles, modelled from a real skeleton. The owner downloads it and uploads it as release model-horse.
- Body: "Arabian Horse" by Grab3D, CC0, rigged GLB, 300k triangles, 53 bones, clips canter/idle/jump/run/walk, 14.7 MB (grab3d.com/models/animals/arabian-horse; copy in github.com/ghylansy3-crypto/media release models-v1).
- Not used: salmasalma1/vetomy (91 separate bones, but no source or licence given for the skeleton).

## How it is built (files in this folder)
- bones.py: 201 loose bones bound to the body's rig (pose(M)), gait interpolation; body.py: real horse skinned in numpy (Body, Attached, glass_mat); muscle.py + strips.py + ecmat.py + flesh.py: muscle horse; horse.py: Skeleton, ground contact, Clods; field.py: grass, sky; people.py: six toy figures; kit.py: helpers (NOBLUR=1 for sharp stills).
- Scenes: shot_a bones, _b six people, _c toe nail to hoof, _d hammer, _s springs, _e muscles, _f blood tank, _g heat and sweat, _h coat and soap, _i cat behind, _j eyes and 350 view, _k night and padlocks, _l real coat, _m mare and foal, _n dawn with 100:1-2. grade.py lifts the dark scenes, ZOOM in cues.py adds slow push-ins. parts.py (hooves, springs, eyes, padlock, hammer, sprites) and beast.py (black cat) can be reused.
- cues.py holds every time of the film (word times in audio/words.json come from forced alignment on asr-work, English model). film.py renders frames, stills.py single pictures, make.py captions + sound, sound.py effects.
- Data for the render machines: branch horse-data (horse_work.zip: skel.npz, clips.npz, body.npz, textures). render-work: SCRIPT=horse.
- Measured: 720x1280, 16 samples 20-27 s a frame on 2 cores. Opening: motion 7.3 (first 3 s 8.2), still 2 %, brightness 147, voice 8-20 dB above effects.

## New last part: Al-'Adiyat 100:1-6 (27 Dec, owner's request, draft)
A different scene for every verse; the horse turns into a war horse with a Muslim horseman. Film grows from 54 s to about 71 s.
Files: film6.py (frames 1338-2104), v1.py ... v6.py, tack.py, rider.py, land.py; verse texts from content.get, words lit from quran-align.
| verse | time | scene | basis |
|---|---|---|---|
| "Allah did." + 1 | 44.6 | saddle, girth and bridle sweep onto the running horse, the rider appears, breath in the cold air | galloping, panting (dabh) horses; Ibn Kathir |
| 2 | 49.3 | close on the hooves before sunrise, sparks from the stones | sparks from hooves on rock; Ibn Kathir |
| 3 | 52.6 | riders come over a ridge out of the rising sun | raid at dawn; Ibn Kathir |
| 4 | 55.7 | riders thunder past, a wall of dust swallows the lens | dust raised at the battlefield |
| 5 | 58.8 | wedge rides into dark ranks, they open, camera rises | into the midst of the enemy (Ibn Abbas, Ata, Ikrimah, Qatadah, Dahhak) |
| 6 | 62.1 | a man bent over gold, the loyal horse beside him, camera rises: river, palms, green valley he does not look at | kanud = ungrateful; Al-Hasan: counts calamities, forgets favours |
Limits kept: generic horsemen (no named Companion, never the Prophet), no writing on pennants, no blood, no killing, faceless enemy, no screams in the sound. TDV: most mufassirs read war horses, a minority the camels of Hajj.
Models: "Warrior" (rider) and "Arabic warrior in T-pose" (soldiers), both by MAROUANE, Sketchfab, CC BY; "Horse Skeleton" by Diego Lujan Garcia, CC BY (credits go into the caption). The curved sword of the warrior was removed.
Sound: effects stay about 7-10 dB under the recitation (gain table GN in sound.py).
