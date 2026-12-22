# Camel video (88:17) - brief, 22 Dec 2026
Reference: instagram.com/p/DhNgm6mumX7 (53.5 s, 3D skinless camel gets built one problem at a time, then "Allah did" + 88:17).
Own script wording, own shots, own model. Status: research done, waiting for the owner's choices; nothing rendered.

## Reference beats (s)
0 skinless camel walks | 2.5 feet sink in sand -> wide pads grow | 7 no food for days -> fat packs on (kg counter) | 12 fat all over traps heat -> slides into one hump |
16 sandstorm -> nostrils shut, third eyelid wipes | 22 breath carries water away -> nose folds catch it (cutaway) | 30 thorns -> tough lips/mouth |
34 drinks (litre and minute counters) | 38 round blood cells would burst -> oval ones stretch | 44 skin sweeps on, "You just built a camel" | 46 "No. Allah did" | 48.5 real camel walks, 88:17 and meaning.
Captions: big bold white, black outline, 2-3 words, key word yellow, about 70 % height.
Ours: recitation of 88:17 at the end, then the meaning read. Verse text only from content.get('quran:88:17').

## Facts and sources
- Hump up to 80 lb (36 kg) of fat; nostrils close; two rows of lashes; 30 gallons in 13 min: National Geographic (arabian-camel).
- 100 L in 10 min: a-z-animals; 102 L in about 10 min elsewhere. National Geographic / Live Science say 113 L in 13 min, so prefer that pair on screen.
- Third eyelid sweeps like a wiper, nostrils close fully, nose takes water back from the breath: Natural History Museum (how-do-camels-survive-in-deserts).
- Up to 60 % water saving vs saturated air at body temperature: Schmidt-Nielsen, Schroter, Shkolnik 1981, Proc R Soc B 211:305-319.
- Oval red cells expand 2.4-fold without bursting: EBSCO research starter (camels).
- Supple lips, long papillae in the mouth, eats camel thorn: FAO X6528E.
- Still to source: wide foot pads, "fat all over traps heat".

## Tools
- bpy 5.3.0 installs from pip and runs in the workspace (stills); full render on branch render-work.
- Camel: grab3d.com/models/animals/dromedary-camel (CC0, rigged GLB, clips walk/run/idle/alert/idle-chew). Site says its High Detail models start as AI base meshes (Meshy), then reworked in Blender. Host is blocked from the workspace: the owner uploads it as release model-camel.
- Anatomy option: "Camel Anatomy" by SA Anatomy on Sketchfab (paid, about 60 USD, static muscles, no bones/rig).
- Read: blender-procedural-animation-skill, claude-animation-skill, make-blender-education-video-skill (method only; installs nothing). zack-d-films skill = paid AI video (Veo), not used.
- Video Creation Skills plugin voice = Kokoro, the source of our am_echo reference voice.

## Decisions (owner, 22 Dec)
Free own muscle layer; voice: samples A-E sent, waiting; reciter Alafasy (drafts-audio audio/088017.mp3, 6.03 s); trial Reel.
Camel uploaded as release model-camel (dromedary-camel-rigged.glb).

## Model pipeline (run in order, bpy 5.3.0)
insp.py (glb -> camel.blend) -> weld.py (weld.blend, geo.npz) -> remesh.py (body without hair/hump, ecb.npz) -> ecorche.py paints muscles, tendons, ribs and bones
as strips in side view (y,z) and leg view (z, angle) -> world.py (desert, sky, numpy skinning) -> still2.py (test_stills.jpg, about 90 s a still at 720x1280, 2 cores).
Walk clip: 16 frames; play one cycle in about 1.5 s, forward speed about 2.03 m a cycle. Camel looks to -Y.
Pads/snowshoe feet, fat kept in the hump so heat escapes, tough mouth with papillae: Natural History Museum page.

## Script draft (sent to the owner, not approved yet)
Say you had to build an animal for the desert. Where would you start?
First step, and its hooves sink into the sand. So you swap them for wide, soft pads.
Now it can walk, but there's no food for days. So you pack on thirty-six kilos of fat.
Except fat traps heat. So you take it off the body, and stack it in one place: on top.
Then a sandstorm hits. So you build nostrils that shut tight, and a third eyelid that wipes the eye clean.
But every breath leaks water. So you fold the inside of the nose, to catch it on the way out.
The only plant left is all thorns. So you give it tough lips, and a mouth lined with hard bumps.
Finally, water. It drinks over a hundred litres in thirteen minutes.
That could burst ordinary blood cells. So you make them oval, and they can swell to more than twice their size.
Cover it all in skin, and there it is. A camel.
Except you didn't build it. Allah did.
[88:17 recitation, Alafasy] [meaning from content.get]

## State, 22 Dec 11:00
- Owner approved look and script; voice E (Kokoro af_heart) for this video only. Draft (360x640 plates) sent as deve_taslak.mp4; waiting for his notes.
- Full plates (720x1280, 24 samples, frames 0-2039) rendering on render-work commit 78c6d6f -> render-out-0..18.
- After it: re-render the last shot with the new camera (RANGES=1674-2039, CHUNKS e.g. 12; branches render-out-fix<i>) plus whatever the owner changes, then
  make.py OUT PLATES --final, check the mix with asr-work (commit 5c04e82 queued), manual/ folder, panel doc (trial Reel).

## Final, 22 Dec 15:05
Narration v2 (tts.py), thorn and mouth scenes with an opening jaw, logo ending. manual/2026-12-22-camel-88-17 and the panel hold the finished video. Build: make.py OUT PLATES (old/ = render-out-0..18, new/ = jobs.json frames), then two-pass 2900k.
