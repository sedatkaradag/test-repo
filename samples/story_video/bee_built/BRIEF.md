# Bee video (An-Nahl 16:68) - brief, 25 Dec 2026. Normal Reel, not a trial (owner).
Targets and lessons: notes/owner_chat/animal_videos/reference_senyapmadin.md. Status 25 Dec 22:25: FINISHED, sent to the owner; manual/2026-12-25-bee-16-68 and the panel hold it (normal Reel, waiting for his approval).

## Model
Sketchfab "Apis Mellifera" by Nobilis the Palaeovespa (48fef512832c4c0185328b536ec96de3), CC Attribution (credit needed in the caption), 322k triangles, 3 materials, 9 textures,
no rig, no hair. 127 loose parts, symmetric, every leg joint separate. Release model-bee/apis-mellifera.zip (source/Apis Mellifera.glb; use the textures inside the glb, the ones in the zip are flipped).
We add: fur, wing/leg/antenna motion, transparent abdomen, honey stomach, compass, wax plates, flowers, comb, mountains/trees/trellis.
Rejected: vinish.dev bee (CC BY, 7k triangles, too coarse for close-ups); nferre53 bee (looks melted, parts fused); rosytoonz (NC licence).

## Script (draft 2, 163 words, about 58 s with am_echo 1.08; owner has not approved it yet)
You're making an animal that turns flowers into food. And it's lighter than a paperclip!
But its wings are tiny. It can't take off. So you make them beat two hundred and thirty times a second.
That burns sugar fast. So you give it a straw.
But if it digests everything, nothing gets home. So you add a second stomach. A shopping bag.
Now it's full, and lost. So you put a compass in its eyes.
But its whole life's work won't fill a teaspoon! It needs thousands of friends. And it can't talk. So you teach it to dance. The dance is a map.
Now there's nectar everywhere, and nowhere to put it. So you make wax come out of its belly, and it builds six-sided rooms.
But nectar is watery. It'll go bad. So those same wings become fans, until it's thick and golden. Honey! It can last for years.
Congratulations. You just made a bee. No. You didn't. ALLAH did.
[16:68 recited by Alafasy (14.8 s file) with its meaning on screen, not read aloud; mountains, trees and trellises appear with their words] [logo about 1.5 s]

## Facts and sources
- About 230 wingbeats a second, short 90 degree strokes: Altshuler et al. 2005, PNAS (PMC1312389), Caltech news.
- Worker about 120 mg, nectar load 25.5 mg on average, crop with a one-way valve before the gut: Michigan State University (bees.msu.edu/honey-bee-nutrition). A paperclip is about 1 g.
- Sun compass and polarised sky light read by the eye: PMC3049011, PMC3234551. Say only "a compass in its eyes".
- About 1/12 teaspoon of honey in a lifetime: UC ANR, NASA HoneyBeeNet, UF/IFAS.
- Waggle dance gives direction (angle to the sun) and distance: PMC3886325, PMC6835826.
- Eight wax glands under the abdomen: Kentucky State University, University of Guelph. Hexagons need the least material: Bee Culture.
- Nectar about 70 % water, honey about 18 %, bees fan it dry with their wings, honey stays stable: Washington State University (askdruniverse, Oct 2022), Smithsonian.

## Build (run in order)
unzip to /tmp/bee, glb as /tmp/bee/bee.glb, its images as /tmp/bee/tex/<n>.png -> insp.py (raw.blend) -> split.py (geo.npz: welded, body length 1 = 13 mm, head to -X) ->
bee.py (47 bones; object property skin 0 = ivory shell, 1 = own colours; world() gives bone matrices with joint rotations and fly-in offsets) -> stage.py (meadow panorama, table, ruler, pencil, clip, daisies) ->
opening.py OUT W H SAMPLES first last -> draft_open.py FRAMES VOICE OUT (captions, label, sound, colour grade).
Look: bee starts as an ivory shell (new bees are pale too), gets its colours and fur only at the end. Opening measured: motion 8.2, still frames 1 %, brightness 145 (targets 4.5 / 3 % / 140-150).
Voice: Chatterbox am_echo, exaggeration .7, cfg .35, ref_speed .88, seed 1 (audio/tts, all 20 lines, about 56 s).
To do in the full version: cut the abdomen rings with a clean plane (jagged edges in close-up), remove the faint lettering in the wing texture, show the paperclip a little longer, first render time about 175 s a frame at 1080x1920/48 samples on 2 cores.

## Full film
timing.py (voice takes + ASR words -> audio/lines.json, narr.flac; lines 17 and 19 from take seed 2) -> shots in opening.py (A), shots1.py (B-H), shots2.py (I-R4); film.py OUT W H SAMPLES first last renders global frames (shot table SH) ->
render-work branch (SCRIPT=bee, prep.py builds the model from release model-bee) -> make.py OUT PLATES (captions, labels, verse, handle, logo from page.html; sound synthesised, no music). Plates: /tmp/bee/get.sh style unpack of render-out-0..19.
Shots: A opening+fall | B wings 230/s | C straw | D x-ray, second stomach (blue shopping bag) | F lost in flowers | G compass | H teaspoon | I crowd | J dance map | K nectar | LA wax plates | LB comb | M watery, goes bad | N fans | O honey jar | P colours and fur | Q sunset, "No. / Allah did" | R1 bee, R2 mountains, R3 tree, R4 trellis with 16:68 | logo.
Draft measured: motion 6.9, still 2 %, brightness 137. Render cost on runners is about the same as here: 360x640/10 samples 6-10 s a frame.
Final setting: 720x1280, 8 samples, full bounce light, adaptive .05, transparent bounces 9 = 13-40 s a frame. Do NOT use fast GI (use_fast_gi): it kills the warm bounce light (comb, ivory shell, petals turn grey); found after 11 of 40 parts on 25 Dec.
To fix in the final: wings more visible in the sunset shots, sun tint less green, bee's face towards the camera when it gets its colours, handle 40 px (done).
Caption must credit the model: "Apis Mellifera" by Nobilis the Palaeovespa (Sketchfab), CC BY.

## Version 2 (26 Dec 2026): new opening, to be posted again once reach is normal (owner asked for it; not in the panel yet)
Why: the first post fell into a low-reach window (notes/owner_chat/insights.md). Skip rate was 34 %, so everything after the opening stays.
New lines (same voice, reference speed 1.0, seed 2; audio/tts2): "One animal spent its whole life making this." "Now try building that animal." then the old film from 2.80 s ("And it's lighter than a paperclip!").
Fact: one worker makes about 1/12 teaspoon of honey in its life (sources above); the puddle is drawn at that volume (0.41 ml: radius 8.6 mm).
Files: honey2.py (amber glass, rope, puddle, ceramic spoon) -> open2.py (frames 0-139, joins old frame 84 exactly) + hshot2.py (shot H again with the same spoonful) -> film2.py OUT W H SAMPLES first last (1000+f = old frame f) -> make2.py OUT NEWPLATES OLDPLATES --audio-only | --part=a-b | --join; cover2.py PLATE OUT.
GitHub: job.env FILM=film2.py FRAMES2="0-139 1733-1809" CHUNKS=24 SAMPLES=16, about 9 min once runners start. Old plates: render-out-* are overwritten, they live only in /tmp/bee/fin (render again with film.py if lost).
Lessons: factory scene has a default cube (read_factory_settings(use_empty=True) before building); recalc normals of generated liquid meshes or refraction looks grey; AgX turns orange honey salmon, so choose the colour more yellow; anything placed from baked frames must not depend on which frames a part renders.
All cb_lines configs share one reference wav: the last ref_speed wins.
Measured: 74.3 s, motion 7.1, still 2 %, brightness 138, -14.6 LUFS; first 3 s calmer than version 1 (2.2 against about 8).
Sound check rule (26 Dec, owner heard it): keep voice and effects as separate stems and compare them in 300-4000 Hz every 0.25 s while someone speaks; effects must stay at least 10 dB under the voice. Total loudness and speech recognition both passed while the honey noise was 4.5 dB louder than the voice, so they prove nothing here. make2.py writes fx_stem.wav and voice_stem.wav; the check is samples/story_video/voice_balance.py DIR START END.
