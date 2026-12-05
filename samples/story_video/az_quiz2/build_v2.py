"""A to Z quiz, voice v2 (owner, 5 Dec: "A" too short, Arabic names wrong, use our newer sound).
English narration: Chatterbox (am_echo, emotion 0.7), letters spelled the way they are said ("Letter Ay"),
Arabic names in the questions spelled for an English voice. Answers that are Arabic names: SILMA, with the names in Arabic
script inside the English line, so they are pronounced as in Arabic. The screen text (questions.json) is unchanged.
Writes tts_v2/cb_lines.json and tts_v2/silma_lines.json (for branch tts-work)."""
import json, re
from pathlib import Path
HERE = Path(__file__).parent
Q = {q["l"]: q for q in json.load(open(HERE / "questions.json"))}

SAY_LETTER = {"A": "Ay", "B": "Bee", "C": "See", "D": "Dee", "E": "Ee", "F": "Eff", "G": "Jee", "H": "Aitch", "I": "Eye",
              "J": "Jay", "K": "Kay", "L": "Ell", "M": "Em", "N": "En", "O": "Oh", "P": "Pee", "Q": "Kyoo", "R": "Ar",
              "S": "Ess", "T": "Tee", "U": "You", "V": "Vee", "W": "Double-you", "Y": "Why", "Z": "Zee"}
PBUH = "peace be upon him"
SAY_Q = {
 "A": f"Who was with the Prophet, {PBUH}, in the cave during the Hijra?",
 "B": f"Whose footsteps did the Prophet, {PBUH}, hear ahead of him in Paradise?",
 "C": "What did the people of Moosa worship while he was away?",
 "D": "Which prophet was given the Zaboor, the Psalms?",
 "E": "Which celebration comes right after Ramadan?",
 "F": "What is the name of the first soorah of the Qur'an?",
 "G": f"Which angel brought the revelation to the Prophet, {PBUH}?",
 "H": "Who ran between Safaa and Marwa, looking for water for her baby?",
 "I": "Which prophet was thrown into a fire that Allah made cool?",
 "J": "On which mountain did the ark of Nooh come to rest?",
 "K": f"What is the river in Paradise given to the Prophet, {PBUH}, called?",
 "L": "Which wise man gives advice to his son in the Qur'an?",
 "M": "Who is the only woman named in the Qur'an?",
 "N": "Which prophet built the ark?",
 "O": f"What does Allah say the Prophet, {PBUH}, was, when He found him and gave him shelter?",
 "P": "What did Maryam shake to make fresh dates fall?",
 "Q": "What is the direction Muslims face in prayer called?",
 "R": "In which month was the Qur'an revealed?",
 "S": "Which hill, with Marwa, is among the symbols of Allah?",
 "T": "Which soorah is the only one that does not begin with Bismillah?",
 "U": f"Which mountain did the Prophet, {PBUH}, say loves us, and we love it?",
 "V": "What does the name of Soorah al-Fath mean?",
 "W": "What is the washing before prayer called?",
 "Y": "Which prophet was swallowed by a big fish?",
 "Z": "Which companion is the only one named in the Qur'an?",
}
# answers: English ones with Chatterbox, Arabic names with SILMA (Arabic script for the names)
SAY_A_EN = {"C": "A calf.", "O": "An orphan.", "P": "The trunk of a palm tree.", "V": "The Victory."}
SAY_A_AR = {
 "A": "أَبُو بَكْر, may Allah be pleased with him.", "B": "بِلَال, may Allah be pleased with him.",
 "D": f"دَاوُد, {PBUH}.", "E": "عِيدُ الْفِطْر.", "F": "الْفَاتِحَة.", "G": f"Gabriel, جِبْرِيل, {PBUH}.",
 "H": "هَاجَر, the mother of إِسْمَاعِيل.", "I": f"إِبْرَاهِيم, {PBUH}.", "J": "Mount الْجُودِيّ.", "K": "الْكَوْثَر.",
 "L": "لُقْمَان.", "M": "مَرْيَم, the mother of عِيسَى.", "N": f"نُوح, {PBUH}.", "Q": "الْقِبْلَة.", "R": "رَمَضَان.",
 "S": "الصَّفَا.", "T": "سُورَةُ التَّوْبَة.", "U": "Mount أُحُد.", "W": "الْوُضُوء.", "Y": f"يُونُس, {PBUH}.",
 "Z": "زَيْدُ بْنُ حَارِثَة.",
}
assert set(SAY_A_EN) | set(SAY_A_AR) == set(Q) and set(SAY_Q) == set(Q)
def fix(x):   # shadda first, then the vowel (the standard order; typed text can have it the other way)
    return re.sub("([ً-ِْ])(ّ)", "\\2\\1", x)
SAY_A_AR = {k: fix(v) for k, v in SAY_A_AR.items()}
INTRO = {p: f"Ay to Zee Islamic quiz, part {w}! Let's see how many you can get. Ready? Let's begin." for p, w in ((1, "one"), (2, "two"))}
OUTRO = {p: f"How many did you get out of {w}? Tell us in the comments, and send this to a friend." for p, w in ((1, "thirteen"), (2, "twelve"))}

eng = [{"id": f"intro_{p}", "text": t} for p, t in INTRO.items()] + [{"id": f"outro_{p}", "text": t} for p, t in OUTRO.items()]
eng += [{"id": f"L_{l}", "text": f"Letter {SAY_LETTER[l]}."} for l in Q]
eng += [{"id": f"q_{l}", "text": SAY_Q[l]} for l in Q] + [{"id": f"a_{l}", "text": t} for l, t in SAY_A_EN.items()]
cb = {"lines": eng, "configs": [{"name": f"cb_echo_e7_s{s}", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.7, "cfg": 0.35, "seed": s} for s in (1, 2)]}
silma = [{"id": f"a_{l}_s{s}", "text": t, "speed": 0.8, "seed": s} for s in (1, 2) for l, t in SAY_A_AR.items()]
json.dump(cb, open(HERE / "tts_v2/cb_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump(silma, open(HERE / "tts_v2/silma_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump({"say_q": SAY_Q, "say_a_en": SAY_A_EN, "say_a_ar": SAY_A_AR, "letters": SAY_LETTER, "intro": INTRO, "outro": OUTRO},
          open(HERE / "tts_v2/say.json", "w"), ensure_ascii=False, indent=1)
print(len(eng), "English lines,", len(silma), "SILMA lines")
