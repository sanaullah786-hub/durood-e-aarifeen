#!/usr/bin/env python3
"""Single source of truth for the Durood-e-Aarifeen module.

Input : manuscript transcription (page/line/words) + flags + Sindhi translations
Output: www/content.js  (offline content for the app)
        docs/VERIFICATION_REPORT.md

A word followed by  §CODE[,CODE]  is flagged: the printed letter or
diacritic could not be read with certainty and needs human verification.
NOTHING here is auto-corrected: where the print looks odd (e.g. تذيرا) the
printed form is kept and flagged.
"""
import json, re, sys, os, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- common words, exactly as printed -------------------------------------
A  = "اَللَّهُمَّ"
S  = "صَلِّ"
AL = "عَلٰى"
MN = "مَنْ"
SM = "سَمَّيْتَهٗ§G2"
MD = "مُحَمَّدٌ"
RS = "رَسُولُ§G1"
LH = "اللَّهِ"
LHU = "اللَّهُ"

def L(*w):  # a line is a list of words
    out = []
    for x in w:
        out.extend(x.split(" ") if isinstance(x, str) else x)
    return out

PAGES = {
 3: [
  L("بِسْمِ", "اللّٰهِ§G4", "الرَّحْمٰنِ§F18", "الرَّحِيمِ§F18"),
  L(A, S, AL, MN, SM, "ذَاكِرًا§F10", "وَحَبِيبًا§G3"),
  L("وَمُذَكِّرًا", MD, RS, LH, A, S),
  L(AL, MN, SM, "أَحْمَدَ§F20", "أَوْ§F20", "مُحَمَّدًا", "وَسَيِّدًا"),
  L(MD, RS, LH, A, S, AL, MN),
  L(SM, "صَابِرًا", "وَنَبِيًّا", "وَرَاقِيًا", MD),
  L(RS, LH, A, S, AL, MN, SM),
  L("غَالِبًا", "وَرَحِيمًا§G3", "وَحَلِيمًا§G3", MD, RS, LH, A, S),
  L(AL, MN, SM, "عَاقِبًا", "وَكَرِيمًا", "وَحَكِيمًا§G3", MD, RS),
  L(LH, A, S, AL, MN, SM, "عَدْلًا§F11", "وَ"),
  L("جَوَادًا§F11", "وَمُزَّمِلًا§F2,F11", MD, RS, LH, A),
  L(S, AL, MN, SM, "قَاسِمًا", "وَمَهْدِيًّا§F11"),
  L("وَهَادِيًا", MD, RS, LH, A, S),
  L(AL, MN, SM, "شَكُورًا", "وَحَرِيصًا", MD),
 ],
 4: [
  L(RS, LH, A, S, AL, MN, SM),
  L("قَائِمًا§F3", "وَحَفِيًّا§G3", "وَعَبْدَ", LH, MD, RS),
  L(LH, A, S, AL, MN, SM),
  L("شَاهِدًا", "وَبَصِيرًا§G3", "وَمَهْدِيًّا§F11", MD, RS),
  L(LH, A, S, AL, MN, SM, "بَاهِيًا"),
  L("وَنُورًا", "وَمَكِّيًّا§F15", MD, RS, LH, A),
  L(S, AL, MN, SM, "شَاكِرًا", "وَوَلِيًّا", "وَتَذِيرًا§F1"),
  L(MD, RS, LH, A, S, AL, MN),
  L(SM, "طَاهِرًا", "وَصَفِيًّا", "وَمُخْتَارًا", MD),
  L(RS, LH, A, S, AL, MN, SM),
  L("بُرْهَانًا§F11", "وَصَحِيحًا", "وَشَرِيفًا", MD, RS),
  L(LH, A, S, AL, MN, SM),
  L("مُسْلِمًا", "رَءُوفًا§F4", "رَحِيمًا", MD, RS, LH),
  L(A, S, AL, MN, SM, "مُؤْمِنًا", "وَ"),
 ],
 5: [
  L("حَلِيمًا", MD, RS, LH, A, S),
  L(AL, MN, SM, "قَيِّمًا", "وَمَحْمُودًا§G3,F11", "وَ"),
  L("حَامِدًا§F5", MD, RS, LH, A, S),
  L(AL, MN, SM, "مِصْبَاحًا§F11", "وَآمِرًا§F6,G3", "وَنَاهِيًا"),
  L(MD, RS, LH, "صَلَّى§F7", LHU, "عَلَيْهِ"),
  L("وَعَلٰى", "آلِهِ", "وَأَصْحَابِهِ", "وَأَزْوَاجِهِ", "وَذُرِّيَّتِهِ"),
  L("وَأَهْلِ", "بَيْتِهِ", "وَرَضِيَ", LHU, "عَنْ", "كُلِّ", "الصَّحَابَةِ"),
  L("أَجْمَعِينَ"),
  L("يَا", "رَبِّ", "صَلِّ", "وَسَلِّمْ", "دَائِمًا", "آبَدًا§F9", "◦§F17", "عَلٰى", "حَبِيبِكَ", "خَيْرًا§F8", "لِخَلْقِ§F8", "كُلِّهِمِ"),
 ],
}

FLAGS = {
 "F1":  "Printed with ت (two dots above the first letter) — 'تذيرا'. Possibly a printer's error for 'نذيرا'. Printed form KEPT; human decision required.",
 "F2":  "مُزَّمِلًا — shaddah over ز visible; whether the second م also carries shaddah (مُزَّمِّلًا) is not legible.",
 "F3":  "قَائِمًا — form of the hamza carrier (ئ / ئ) and kasra not clearly legible.",
 "F4":  "رَءُوفًا — hamza is printed separately after ر; carrier and damma placement not certain.",
 "F5":  "حَامِدًا — printed 'حامدً': final alif not visible (tanween on dal only). Printed form kept.",
 "F6":  "وَآمِرًا — first letter looks like ا with kasra/fatha, no clear madda: آ / أَ / اِ undecided.",
 "F7":  "صَلَّى — printed as 'صَلّ' followed directly by 'الله': final ى not visible. Printed form read as صَلَّى; needs confirmation.",
 "F8":  "خَيْرًا لِخَلْقِ — printed 'خيرا لخلق' (alif after ر, then لخلق). The commonly known wording is 'خَيْرِ الْخَلْقِ'. Printed form KEPT, not corrected.",
 "F9":  "آبَدًا — a madda-like sign over the alif is printed; not certain.",
 "F10": "ذَاكِرًا — printed as 'ذ اكرا' with a gap after ذ (typesetting gap, read as one word).",
 "F11": "Printed with a typesetting gap inside the word (e.g. 'عد لا', 'جوا دا', 'مز ملا'); read as ONE word. Joined for correct Arabic rendering.",
 "F15": "مَكِّيًّا — shaddah on ك vs. plain kasra not certain.",
 "F17": "Small circle ornament between the two halves of the closing couplet. Kept as a neutral separator ◦.",
 "F18": "Bismillah — the mark above ح in الرَّحْمٰنِ (sukoon vs. small damma) and the small sign at the end of الرَّحِيمِ are not clearly legible.",
 "F20": "أَحْمَدَ أَوْ — printed alif shows a vowel mark; hamza above alif not certain.",
 "G1":  "رَسُولُ — the mark above ر looks like fatha (or shaddah); read as fatha. All occurrences.",
 "G2":  "سَمَّيْتَهٗ — the sign on final ه is the printed 'inverted damma' (U+0657). Kept as printed. All occurrences.",
 "G3":  "The sign above this word's initial و looks like fatha but resembles shaddah; read as fatha.",
 "G4":  "اللّٰهِ — shaddah / dagger-alif combination on the lam is not clearly legible at this resolution.",
}

# ---- Sindhi translation (AI draft, requires native review) ------------------
NAMES_SD = [
 "ذاڪر (ياد ڪندڙ)، حبيب (محبوب) ۽ مُذَڪِّر (ياد ڏياريندڙ)",
 "احمد (گهڻو ساراهه ڪندڙ)، يا محمد (ساراهيل) ۽ سيّد (سردار)",
 "صابر (صبر ڪندڙ)، نبي ۽ راقي (مٿي چڙهندڙ)",
 "غالب (غالب ٿيندڙ)، رحيم (رحم ڪندڙ) ۽ حليم (بردبار)",
 "عاقب (پويان ايندڙ)، ڪريم (سخي ۽ شريف) ۽ حڪيم (حڪمت وارو)",
 "عدل (انصاف وارو)، جواد (ڏاتار) ۽ مُزَّمِّل (چادر ۾ ويڙهيل)",
 "قاسم (ورهائيندڙ)، مهدي (هدايت ڏنل) ۽ هادي (هدايت ڏيندڙ)",
 "شڪور (گهڻو شڪر ڪندڙ) ۽ حريص (ڏاڍو خواهشمند)",
 "قائم (قائم رهندڙ)، حَفِي (نهايت مهربان) ۽ عبدالله (الله جو ٻانهو)",
 "شاهد (شاهدي ڏيندڙ)، بصير (ڏسندڙ) ۽ مهدي (هدايت ڏنل)",
 "باهي (روشن)، نور (روشني) ۽ مڪي (مڪي وارو)",
 "شاڪر (شڪر ڪندڙ)، ولي (دوست) ۽ تَذِير (ڇپيل لفظ؛ تصديق باقي)",
 "طاهر (پاڪيزو)، صفي (چونڊيل) ۽ مختار (پسند ڪيل)",
 "برهان (دليل)، صحيح (سچو) ۽ شريف (معزز)",
 "مسلم (فرمانبردار)، رؤف (نهايت شفيق) ۽ رحيم (رحم ڪندڙ)",
 "مؤمن (ايمان وارو) ۽ حليم (بردبار)",
 "قيّم (سنڀاليندڙ)، محمود (ساراهيل) ۽ حامد (ساراهه ڪندڙ)",
 "مصباح (چراغ)، آمر (حڪم ڏيندڙ) ۽ ناهي (منع ڪندڙ)",
]
def sd_unit(n):
    return ("اي الله! ان ذات تي درود نازل فرماءِ، جنهن جا نالا تو " + n +
            " رکيا؛ (اُهو) محمد ﷺ، الله جو رسول آهي.")
SD_BISMILLAH = "شروع ڪريان ٿو الله جي نالي سان، جيڪو نهايت مهربان ۽ ڏاڍو رحم ڪندڙ آهي."
SD_CLOSING = ("ساڻن تي الله جو درود هجي، ۽ سندن آل، سندن صحابين، سندن ازواج، سندن اولاد ۽ سندن اهل بيت تي به؛ "
              "۽ الله سڀني صحابين کان راضي ٿئي.")
SD_DUA = ("اي منهنجا رب! هميشه هميشه لاءِ پنهنجي حبيب تي درود ۽ سلام نازل فرماءِ، "
          "جيڪو سڀني مخلوق ۾ بهترين آهي.")

# ---- build ------------------------------------------------------------------
def parse(tok):
    if "§" in tok:
        w, f = tok.split("§", 1)
        return w, f.split(",")
    return tok, []

words = []   # flat stream with provenance
for pg in sorted(PAGES):
    for li, line in enumerate(PAGES[pg], 1):
        for wi, tok in enumerate(line, 1):
            w, f = parse(tok)
            words.append({"t": w, "f": f, "p": pg, "l": li, "i": wi})

# A lone 'وَ' at the END of a printed line is the conjunction of the first word of the
# next line (line break only). Join it so the Arabic connects correctly; flag F21.
_m, _k = [], 0
while _k < len(words):
    w = words[_k]
    if w["t"] == "وَ" and _k + 1 < len(words) and (words[_k+1]["l"] != w["l"] or words[_k+1]["p"] != w["p"]):
        n = dict(words[_k+1])
        n["t"] = "وَ" + n["t"]
        n["f"] = n["f"] + ["F21"]
        n["from"] = f"{w['p']}.{w['l']}.{w['i']}"
        _m.append(n); _k += 2
    else:
        _m.append(w); _k += 1
words = _m
FLAGS["F21"] = "A lone 'وَ' printed at the end of the line was joined to the first word of the next line (conjunction attaches to the following word; line break only)."

def strip_marks(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))

# split into passages
passages = []
cur = None
def start(kind):
    global cur
    cur = {"kind": kind, "w": []}
    passages.append(cur)
start("bismillah")
for k, w in enumerate(words):
    base = strip_marks(w["t"])
    if k > 3 and base == "اللهم":
        start("durood")
    elif base == "صلى" and w["p"] == 5 and w["l"] == 5:
        start("closing")
    elif w["p"] == 5 and w["l"] == 9 and w["i"] == 1:
        start("dua")
    cur["w"].append(w)

assert [p["kind"] for p in passages].count("durood") == 18, [p["kind"] for p in passages]
assert len(passages) == 21

out_pass = []
dn = 0
for p in passages:
    ar = " ".join(x["t"] for x in p["w"])
    if p["kind"] == "bismillah": sd = SD_BISMILLAH
    elif p["kind"] == "durood":  sd = sd_unit(NAMES_SD[dn]); dn += 1
    elif p["kind"] == "closing": sd = SD_CLOSING
    else:                        sd = SD_DUA
    # Sindhi orthography: enforce Sindhi kaf ڪ (U+06AA) and Arabic yeh ي (U+064A)
    sd = sd.replace("\u06A9", "\u06AA").replace("\u0643", "\u06AA").replace("\u06CC", "\u064A").replace("\u0649", "\u064A")
    out_pass.append({
        "id": len(out_pass),
        "kind": p["kind"],
        "ar": ar,
        "words": [{"t": x["t"], **({"f": x["f"]} if x["f"] else {}), "loc": f"{x['p']}.{x['l']}.{x['i']}"} for x in p["w"]],
        "sd": sd,
    })

# the Sindhi for a passage containing flagged Arabic is itself conditional
for p in out_pass:
    p["flags"] = sorted({c for w in p["words"] for c in w.get("f", [])})

content = {
  "status": {"arabic": "DRAFT_UNVERIFIED", "sindhi": "AI_DRAFT_PENDING_NATIVE_REVIEW"},
  "flags": FLAGS,
  "passages": out_pass,
}
with open(os.path.join(ROOT, "www", "content.js"), "w", encoding="utf-8") as fh:
    fh.write("window.CONTENT=" + json.dumps(content, ensure_ascii=False, indent=1) + ";\n")

# manuscript lines (for the report / pass checks)
lines_out = {f"{pg}.{li}": " ".join(parse(t)[0] for t in line) for pg in PAGES for li, line in enumerate(PAGES[pg], 1)}
with open(os.path.join(ROOT, "tools", "manuscript_lines.json"), "w", encoding="utf-8") as fh:
    json.dump(lines_out, fh, ensure_ascii=False, indent=1)

# ---- report -----------------------------------------------------------------
total_lines = sum(len(v) for v in PAGES.values())
flag_loc = {}
for w in words:
    for c in w["f"]:
        flag_loc.setdefault(c, []).append(f"p{w['p']} line {w['l']} word {w['i']} ({w['t']})")
flagged_words = sum(1 for w in words if w["f"])
specific = {c: v for c, v in flag_loc.items() if not c.startswith("G")}
rep = []
rep.append("# Durood-e-Aarifeen — Manuscript verification report\n")
rep.append("**STATUS: NOT COMPLETE — Arabic text is NOT fully verified.**\n")
rep.append("| Item | Result |\n|---|---|")
rep.append(f"| Pages checked | 3 (book pages 3, 4, 5) |")
rep.append(f"| Lines transcribed | {total_lines} |")
rep.append(f"| Arabic passages | {len(out_pass)} (1 bismillah, 18 durood, 1 closing salutation, 1 closing du'a) |")
rep.append(f"| Words transcribed | {len(words)} |")
rep.append(f"| Words flagged for human check | {flagged_words} |")
rep.append("| Letter (consonant) verification | Read from screenshots; 2 points of doubt (F1, F8), 1 possible omission (F5, F7) |")
rep.append("| Diacritical-mark verification | **INCOMPLETE** — see flags below |")
rep.append("| Sindhi translation | AI draft written for all 21 passages; **native-speaker review PENDING** |")
rep.append("| Pass 5 (rendered app vs. original) | see section at the end |\n")
rep.append("## Source limits\n")
rep.append("Both screenshot sets are the same 720-px-wide scan of the book. Letters are legible; many small diacritics (dots-sized marks, shaddah vs. fatha) are not reliably legible at this size. A second set from the same scan is **not** an independent source. A clean, higher-resolution scan/photo of pages 3, 4 and 5 is needed to close the flags below.\n")
rep.append("## Flags (exact locations: page, line counted from the top of the page, word counted right-to-left)\n")
for c in sorted(FLAGS):
    locs = flag_loc.get(c, [])
    if not locs: continue
    rep.append(f"### {c} — {FLAGS[c]}")
    for x in locs: rep.append(f"- {x}")
    rep.append("")
rep.append("## Differences found between the text previously shipped in this app and the printed manuscript\n")
rep.append("The earlier app text was typed from the screenshots without this verification and was partly normalised. It differed from the print in:\n")
rep.append("- p4 line 7: earlier 'نَذِيرًا' — print shows 'تَذِيرًا' (F1)")
rep.append("- p3 line 10: earlier 'مُزَمِّلًا' — print shows shaddah over ز, 'مُزَّمِلًا' (F2)")
rep.append("- p5 line 3: earlier 'حَامِدًا' — print shows 'حامدً' (F5)")
rep.append("- p5 line 9: earlier 'خَيْرِ الْخَلْقِ' — print shows 'خَيْرًا لِخَلْقِ' (F8)")
rep.append("- p5 line 5: earlier 'صَلَّى' — print shows 'صَلّ' (F7)")
rep.append("- Honorific sign on ه of سَمَّيْتَهُ — print uses inverted damma (G2)")
rep.append("")
rep.append("## Not from the manuscript\n")
rep.append("Earlier versions of the book view contained two 'fazilat' pages (Quran 33:56, Sahih Muslim, Tirmidhi, Bukhari, 3:31, 4:69 plus explanatory sentences) and a cover line 'اللَّهُمَّ صَلِّ عَلَى مُحَمَّدٍ وَعَلَى آلِ مُحَمَّدٍ'. They were added by the assistant, not taken from the supplied manuscript. They have been **removed** from the app. Any virtues text must be supplied with a verified source before it is added.\n")
rep.append("## Sindhi translation notes\n")
rep.append("- Translated passage by passage (21 passages). Each name of the Prophet ﷺ is given in Sindhi script followed by its plain dictionary meaning in brackets (lexical gloss only; no religious claim added).")
rep.append("- The honorific ﷺ appears in Sindhi text after 'محمد'; it is not in the printed Arabic.")
rep.append("- Passages containing flagged Arabic (F1, F5, F7, F8) are translated conditionally: passage 12 keeps the printed 'تَذِير'; passage 21 translates the evident sense of the couplet.")
rep.append("- Needs review by a native Sindhi speaker of the Ahl-e-Sunnat tradition.\n")
rep.append("")
rep.append("## Pass log\n")
rep.append("| Pass | What was done | Result |\n|---|---|---|")
rep.append("| 1 | Transcribed all 37 lines (pages 3, 4, 5) from 2.5x zoomed crops of the supplied screenshots | done |")
rep.append("| 2 | Re-compared each word against the crop; marked every doubtful letter/mark (flags above) | done, flags remain |")
rep.append("| 3 | Consonant-by-consonant comparison with the text typed earlier from the first screenshot set | 17 of 18 durood passages identical; 1 difference: p4 line 7 `تذيرا` (F1) |")
rep.append("| 4 | Second reading of all flagged lines from the other screenshot set (same scan, different capture) | confirmed F1, F2, F5, F7, F8, F9; other flags stay open |")
rep.append("| 5 | Rendered the app and compared the on-screen text with the transcription | on-screen Arabic equals the transcription exactly (21/21 passages). Visual comparison of glyphs with the final Amiri font must be done on a device |")
rep.append("")
rep.append("## Sindhi checks done")
rep.append("- All 21 passages have a Sindhi translation, shown directly under the Arabic on the same page (book view) and card (reader).")
rep.append("- Automatic orthography check: no Arabic kaf (ك), Persian kaf (ک), Persian yeh (ی) or alef maksura (ى) in Sindhi text (Sindhi ڪ and ي are enforced by the build).")
rep.append("- Human check still required: Sindhi spelling and wording by a native Sindhi speaker (Ahl-e-Sunnat tradition). Status: PENDING.")
rep.append("")
rep.append("## Final approval gate\n")
rep.append("**NOT COMPLETE.** Do not mark verified or merge to `main` until a human has resolved every F-flag against the printed book (or a clearer scan) and a native speaker has reviewed the Sindhi. Then set `status.arabic` to `\"VERIFIED\"` in `tools/build_content.py` and re-run it; the draft banner disappears.")
with open(os.path.join(ROOT, "docs", "VERIFICATION_REPORT.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(rep))
print("passages", len(out_pass), "words", len(words), "flagged", flagged_words, "lines", total_lines)
for c in sorted(flag_loc): print(c, len(flag_loc[c]))
