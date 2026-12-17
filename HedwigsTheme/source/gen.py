#!/usr/bin/env python3
"""Hedwig's Theme (John Williams, Harry Potter, 2001) -- flute + B-flat clarinet call-and-response duet -> MusicXML.

Copyrighted film music; published here by the user's decision, like the other pop/film pieces in this repo.
Melody: the user's piano-songbook PDF (E minor, 3/8 Misterioso + 2/2 Bright; source/*.pdf, not committed),
arranged in concert A minor (clarinet written B minor) so the flute (concert D#4-G5) and the clarinet
(written F3-A4, below the break, one octave under the flute) trade the theme phrase by phrase.

  bar   1        intro (Cl. low A pedal, Fl. pickup)                                3/8  Misterioso  ♩.=58
  bars  2-33  A  theme 1st pass: 4-bar trade Fl. -> Cl. -> Fl. -> Cl. ... (A mp, B mf)
  bars 34-41  C  Bright section (Fl. upper line + Cl. lower line together, staccato, f)  2/2  𝅗𝅥=80
  bar  42        pickup bar (Tempo I)                                               3/8  ♩.=58
  bars 43-76  D  theme 2nd pass: roles swapped (Cl. -> Fl. -> ...), E (T25-) both in octaves, rit., fermata

Durations are in 16ths (16th = 1, eighth = 2, quarter = 4; 3/8 bar = 6, 2/2 bar = 16).
"""
import sys
from xml.sax.saxutils import escape

Q = 4                      # divisions per quarter
BAR38, BAR22 = 6, 16
LETTERS = "CDEFGAB"
SEMI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


# ---------------------------------------------------------------- pitch helpers
def split(p):
    step, rest = p[0], p[1:]
    alt = 0
    while rest and rest[0] in "#b":
        alt += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    return step, alt, int(rest)


def midi(p):
    step, alt, octave = split(p)
    return 12 * (octave + 1) + SEMI[step] + alt


def transpose(p, letters, semis):
    """Diatonic transposition: move the letter by `letters` steps and the pitch by `semis` semitones."""
    if p == "r":
        return p
    step, _, octave = split(p)
    li = LETTERS.index(step) + letters
    nstep, octave = LETTERS[li % 7], octave + li // 7
    alt = midi(p) + semis - (12 * (octave + 1) + SEMI[nstep])
    return nstep + ("#" * alt if alt > 0 else "b" * -alt) + str(octave)


EASY = {"E#": "F", "B#": "C", "Fb": "E", "Cb": "B"}


def easy(p):
    """Respell E#/B#/Fb/Cb as the plain white key (easier to read for students)."""
    if p == "r":
        return p
    step, alt, octave = split(p)
    key = step + ("#" if alt == 1 else "b" if alt == -1 else "")
    if key in EASY:
        n = EASY[key]
        return n + str(octave + (1 if key == "B#" else -1 if key == "Cb" else 0))
    return p


def parse(line):
    """'E5:3 G5:1 F#5:2~' -> [('E5',3,False), ('G5',1,False), ('F#5',2,True)]   ('~' = tie to next note)"""
    out = []
    for t in line.split():
        p, d = t.split(":")
        out.append((p, int(d.rstrip("~")), d.endswith("~")))
    return out


def mv(m, letters, semis):
    return [(transpose(p, letters, semis), d, t) for p, d, t in m]


# ---------------------------------------------------------------- melody (songbook key E minor)
# Misterioso theme, 34 bars of 3/8 (the pickup B4 is written into the bar before T1).
THEME = [parse(x) for x in [
    "E5:3 G5:1 F#5:2",      # T1
    "E5:4 B5:2",
    "A5:6",
    "F#5:6",
    "E5:3 G5:1 F#5:2",      # T5
    "D#5:4 F5:2",
    "B4:6~",
    "B4:4 B4:2",            # last eighth = pickup to T9
    "E5:3 G5:1 F#5:2",      # T9
    "E5:4 B5:2",
    "D6:4 C#6:2",
    "C6:4 G#5:2",
    "C6:3 B5:1 A#5:2",      # T13
    "A#4:4 G5:2",
    "E5:6~",
    "E5:4 G5:2",            # last eighth = pickup to T17
    "B5:4 G5:2",            # T17
    "B5:4 G5:2",
    "C6:4 B5:2",
    "A#5:4 F#5:2",
    "G5:3 B5:1 A#5:2",      # T21
    "A#4:4 B4:2",
    "B5:6~",
    "B5:4 G5:2",            # last eighth = pickup to T25
    "B5:4 G5:2",            # T25
    "B5:4 G5:2",
    "D6:4 C#6:2",
    "C6:4 G#5:2",
    "C6:3 B5:1 A#5:2",      # T29
    "A#4:4 G5:2",
    "E5:6~",
    "E5:6~",
    "E5:6~",
    "E5:6",                 # T34
]]
PICKUP = "B4"
assert len(THEME) == 34 and all(sum(d for _, d, _ in m) == BAR38 for m in THEME)

# Bright section, 8 bars of 2/2: upper line (right hand top) and lower line (left hand), songbook key.
BRIGHT_TOP = [parse(x) for x in [
    "B4:2 B4:2 B4:2 B4:2 B4:2 B4:2 A#4:2 B4:2",
    "C5:4 B4:2 A#4:2 B4:4 G4:4",
    "A4:4 A4:2 G#4:2 A4:4 E4:4~",
    "E4:2 r:2 E4:2 G4:2 A#4:8",
    "B4:2 B4:2 B4:2 B4:2 B4:2 B4:2 A#4:2 B4:2",
    "D5:4 C5:2 B4:2 C5:4 F4:4",
    "C5:4 B4:2 A#4:2 B4:4 E4:4",
    "G4:8 F#4:8",
]]
BRIGHT_LOW = [parse(x) for x in [
    "E4:2 E4:2 E4:2 E4:2 E4:2 E4:2 D#4:2 E4:2",
    "F4:4 E4:2 D#4:2 E4:4 B3:4",
    "C4:4 C4:2 B3:2 C4:4 E4:4~",    # songbook E3 -> E4 (clarinet range)
    "E4:2 r:2 E4:2 G4:2 A#4:8",     # songbook octave lower
    "E4:2 E4:2 E4:2 E4:2 E4:2 E4:2 D#4:2 E4:2",
    "G4:4 F4:2 E4:2 F4:4 G#4:4",    # songbook G#3 -> G#4
    "F4:4 E4:2 D#4:2 E4:4 E4:4",    # songbook E3 -> E4
    "B3:8 A3:8",
]]
assert all(sum(d for _, d, _ in m) == BAR22 for m in BRIGHT_TOP + BRIGHT_LOW)

# Concert A minor (down a perfect 5th). Flute = that octave, clarinet = one octave lower.
TH_FL = [mv(m, -4, -7) for m in THEME]          # D#4-G5
TH_CL = [mv(m, -11, -19) for m in THEME]        # D#3-G4  (written F3-A4)
PU_FL, PU_CL = transpose(PICKUP, -4, -7), transpose(PICKUP, -11, -19)   # E4 / E3
BR_FL = [mv(m, 3, 5) for m in BRIGHT_TOP]       # up a 4th: A4-G5
BR_CL = [mv(m, -4, -7) for m in BRIGHT_LOW]     # down a 5th: D3-C4

# Harmony per theme bar (concert): one accompaniment chord, chosen so the accompaniment needs no accidentals.
HARM = "A A A A A E A E A A A F F A A E A E A E A C A E A E A F F A A E A A".split()
assert len(HARM) == 34
ACC_CL = {"A": ("A3", "C4"), "E": ("E3", "B3"), "F": ("F3", "C4"), "C": ("G3", "C4")}   # under the flute lead
ACC_FL = {"A": ("C5", "E5"), "E": ("B4", "E5"), "F": ("C5", "F5"), "C": ("C5", "E5")}   # above the clarinet lead

# ---------------------------------------------------------------- form
# Score bar numbers: 1 intro | 2-33 = T1-T32 (1st pass) | 34-41 Bright | 42 pickup | 43-76 = T1-T34 (2nd pass)
PASS1, BRIGHT, PASS2 = 2, 34, 43
NBARS = 76
METER = {m: (3, 8) for m in range(1, NBARS + 1)}
METER.update({m: (2, 2) for m in range(BRIGHT, BRIGHT + 8)})


def bar_len(m):
    b, t = METER[m]
    return b * 16 // t


# Who leads each theme bar (by T number) in each pass.  "both" = flute and clarinet in octaves.
LEAD1 = {}
for t0, who in [(1, "fl"), (5, "cl"), (9, "fl"), (13, "cl"), (17, "fl"), (21, "cl"), (25, "fl"), (29, "cl")]:
    for t in range(t0, t0 + 4):
        LEAD1[t] = who
LEAD2 = {}
for t0, who in [(1, "cl"), (5, "fl"), (9, "cl"), (13, "fl"), (17, "cl"), (21, "fl")]:
    for t in range(t0, t0 + 4):
        LEAD2[t] = who
for t in range(25, 35):
    LEAD2[t] = "both"
# Phrases that end with the pickup of the next phrase: the eighth goes to the next leader.
PICKUP_BARS = {8, 16, 24}


def acc(who, t, moving):
    """Accompaniment bar for `who` under/over the other's lead at theme bar t."""
    lo, hi = (ACC_CL if who == "cl" else ACC_FL)[HARM[t - 1]]
    return [(lo, 4, False), (hi, 2, False)] if moving else [(lo, 6, False)]


def theme_bar(who, t, lead, moving_from):
    mel = (TH_FL if who == "fl" else TH_CL)[t - 1]
    me = lead[t]
    moving = t >= moving_from
    if me in (who, "both"):
        if t in PICKUP_BARS and lead.get(t + 1) not in (who, "both"):
            return mel[:-1] + [("r", 2, False)]            # hand the pickup to the other player
        return list(mel)
    bar = acc(who, t, moving)
    if t in PICKUP_BARS and lead.get(t + 1) in (who, "both"):
        bar = [(bar[0][0], 4, False), mel[-1]]             # accompaniment, then take the pickup
    return bar


def part(who):
    pu = PU_FL if who == "fl" else PU_CL
    out = []
    # bar 1: intro -- clarinet low A pedal, flute plays the pickup
    out.append([("r", 4, False), (pu, 2, False)] if who == "fl" else [("A3", 6, False)])
    for t in range(1, 33):                                           # 1st pass T1-T32
        out.append(theme_bar(who, t, LEAD1, moving_from=17))
    out[-1] = [(p, d, False) for p, d, _ in out[-1]]                 # no tie out of T32 into Bright
    out += [list(m) for m in (BR_FL if who == "fl" else BR_CL)]      # Bright
    # bar 42: pickup bar back to the theme -- the clarinet starts the 2nd pass
    out.append([("r", 4, False), (pu, 2, False)] if who == "cl" else [("r", 6, False)])
    for t in range(1, 35):                                           # 2nd pass T1-T34
        out.append(theme_bar(who, t, LEAD2, moving_from=1))
    assert len(out) == NBARS
    for i, m in enumerate(out, 1):
        assert sum(d for _, d, _ in m) == bar_len(i), (who, i, m)
    return out


def flute():
    return part("fl")


def clarinet():
    """Clarinet in CONCERT pitch (D#3-G4)."""
    return part("cl")


def written(music):
    """Concert -> B-flat clarinet (major 2nd up, written B minor), E#/B# respelled as F/C."""
    return [[(easy(transpose(p, 1, 2)), d, t) for p, d, t in m] for m in music]


# ---------------------------------------------------------------- dynamics, marks, articulation
def dyn(who):
    d = {1: "p" if who == "fl" else "pp"}

    def lead_dyn(lead, start, t0, t1, lead_d, acc_d):
        prev = None
        for t in range(t0, t1 + 1):
            m = start + t - 1
            x = lead_d if lead[t] in (who, "both") else acc_d
            if x != prev:
                d[m] = x
            prev = x

    lead_dyn(LEAD1, PASS1, 1, 16, "mp", "p")
    lead_dyn(LEAD1, PASS1, 17, 32, "mf", "mp")
    d[BRIGHT] = "f"
    d[42] = "mf" if who == "cl" else "mp"
    lead_dyn(LEAD2, PASS2, 1, 16, "mf", "mp")
    lead_dyn(LEAD2, PASS2, 17, 34, "f", "mf")
    out, prev = {}, None
    for m in sorted(d):            # drop marks that repeat the current dynamic
        if d[m] != prev:
            out[m] = d[m]
        prev = d[m]
    return out


REHEARSAL = {PASS1: "A", PASS1 + 16: "B", BRIGHT: "C", PASS2: "D", PASS2 + 16: "E"}
TEMPO_MARKS = {   # bar: (words, beat-unit, dotted, per-minute, quarter-bpm)
    1: ("Misterioso", "quarter", True, 58, 87),
    BRIGHT: ("Bright", "half", False, 80, 160),
    42: ("Tempo I", "quarter", True, 58, 87),
}
WORDS = {PASS2 + 31: "rit."}
RIT = {(PASS2 + 31, 0): 80, (PASS2 + 32, 0): 72, (PASS2 + 33, 0): 62}
ACCENT_BARS = {BRIGHT, BRIGHT + 1, BRIGHT + 4, BRIGHT + 5, BRIGHT + 6}

TYPES = {16: ("whole", 0), 12: ("half", 1), 8: ("half", 0), 6: ("quarter", 1), 4: ("quarter", 0),
         3: ("eighth", 1), 2: ("eighth", 0), 1: ("16th", 0)}


def beams(m, bar):
    """Beam eighths/16ths: per dotted-quarter in 3/8, per half note in 2/2."""
    group = 6 if bar == 6 else 8
    res = [None] * len(m)
    pos, groups = 0, {}
    for j, (p, d, _) in enumerate(m):
        if d <= 3 and p != "r":
            groups.setdefault(pos // group, []).append(j)
        else:
            groups.setdefault(("x", j), [])
        pos += d
    for g in groups.values():
        if len(g) >= 2:
            for k, j in enumerate(g):
                res[j] = "begin" if k == 0 else "end" if k == len(g) - 1 else "continue"
    return res


def note_xml(p, d, beam=None, tie_start=False, tie_stop=False, fermata=False, staccato=False, accent=False,
             bar=6):
    t, dots = TYPES[d]
    if p == "r":
        if d == bar:
            return f'<note><rest measure="yes"/><duration>{d}</duration><voice>1</voice></note>'
        return f"<note><rest/><duration>{d}</duration><voice>1</voice><type>{t}</type>" + "<dot/>" * dots + \
            "</note>"
    step, alter, octave = split(p)
    x = f"<note><pitch><step>{step}</step>" + (f"<alter>{alter}</alter>" if alter else "") + \
        f"<octave>{octave}</octave></pitch><duration>{d}</duration>"
    x += '<tie type="stop"/>' * tie_stop + '<tie type="start"/>' * tie_start
    x += f"<voice>1</voice><type>{t}</type>" + "<dot/>" * dots
    if beam:
        x += f'<beam number="1">{beam}</beam>'
        if d == 1:
            x += '<beam number="2">backward hook</beam>' if beam == "end" else ""
    nots = '<tied type="stop"/>' * tie_stop + '<tied type="start"/>' * tie_start
    arts = ("<staccato/>" if staccato else "") + ("<accent/>" if accent else "")
    if arts:
        nots += f"<articulations>{arts}</articulations>"
    if fermata:
        nots += '<fermata type="upright"/>'
    if nots:
        x += f"<notations>{nots}</notations>"
    return x + "</note>"


def direction(inner, placement="above", sound=""):
    return f'<direction placement="{placement}"><direction-type>{inner}</direction-type>{sound}</direction>'


PARTS = {
    "flute": dict(name="Flute", abbr="Fl.", music=flute, fifths=0, sound="wind.flutes.flute", dyn=dyn("fl")),
    "clarinet": dict(name="Clarinet in B♭", abbr="Cl.", music=lambda: written(clarinet()), fifths=2,
                     transpose=(-1, -2), sound="wind.reed.clarinet.bflat", dyn=dyn("cl")),
}


def part_xml(pid, key, top):
    P = PARTS[key]
    music = P["music"]()
    out = [f'<part id="{pid}">']
    tie_open = False
    for i, m in enumerate(music, start=1):
        bar = bar_len(i)
        out.append(f'<measure number="{i}">')
        a = ""
        if i == 1:
            a += f"<divisions>{Q}</divisions><key><fifths>{P['fifths']}</fifths><mode>minor</mode></key>"
        if i == 1 or METER[i] != METER[i - 1]:
            b, tt = METER[i]
            sym = ' symbol="cut"' if (b, tt) == (2, 2) else ""
            a += f"<time{sym}><beats>{b}</beats><beat-type>{tt}</beat-type></time>"
        if i == 1:
            a += "<clef><sign>G</sign><line>2</line></clef>"
            if "transpose" in P:
                dia, chro = P["transpose"]
                a += f"<transpose><diatonic>{dia}</diatonic><chromatic>{chro}</chromatic></transpose>"
        if a:
            out.append(f"<attributes>{a}</attributes>")
        if top and i in TEMPO_MARKS:
            words, unit, dotted, pm, qbpm = TEMPO_MARKS[i]
            out.append(direction(f'<words font-weight="bold">{words}</words>'))
            out.append(direction(f'<metronome parentheses="no"><beat-unit>{unit}</beat-unit>'
                                 + ("<beat-unit-dot/>" if dotted else "") + f'<per-minute>{pm}</per-minute></metronome>',
                                 sound=f'<sound tempo="{qbpm}"/>'))
        if top and i in REHEARSAL:
            out.append(direction(f'<rehearsal enclosure="square">{REHEARSAL[i]}</rehearsal>'))
        if top and i in WORDS:
            out.append(direction(f"<words>{WORDS[i]}</words>"))
        if i in P["dyn"]:
            out.append(direction(f'<dynamics><{P["dyn"][i]}/></dynamics>', "below"))
        bm = beams(m, bar)
        pos = 0
        bright = BRIGHT <= i < BRIGHT + 8
        for j, (p, d, tie) in enumerate(m):
            if top and (i, pos) in RIT:
                out.append(f'<direction><direction-type><words print-object="no"> </words></direction-type>'
                           f'<offset>0</offset><sound tempo="{RIT[(i, pos)]}"/></direction>')
            last = i == len(music) and j == len(m) - 1
            out.append(note_xml(p, d, bm[j], tie_start=tie, tie_stop=tie_open, fermata=last,
                                staccato=bright and d == 2 and p != "r",
                                accent=(bright and ((pos == 0 and i in ACCENT_BARS) or d == 8 and i == BRIGHT + 3)),
                                bar=bar))
            tie_open = tie
            pos += d
        if i in (BRIGHT - 1, 41):
            out.append('<barline location="right"><bar-style>light-light</bar-style></barline>')
        if i == len(music):
            out.append('<barline location="right"><bar-style>light-heavy</bar-style></barline>')
        out.append("</measure>")
    out.append("</part>")
    return "\n".join(out)


TITLE, COMPOSER = "Hedwig's Theme", "John Williams"


def score_xml(keys):
    head = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" '
            '"http://www.musicxml.org/dtds/partwise.dtd">',
            '<score-partwise version="4.0">',
            f"<work><work-title>{escape(TITLE)}</work-title></work>",
            f"<movement-title>{escape(TITLE)}</movement-title>",
            f'<identification><creator type="composer">{escape(COMPOSER)}</creator>'
            f'<creator type="lyricist">arr. 남연하 · flute &amp; clarinet duet</creator></identification>',
            "<part-list>"]
    for n, k in enumerate(keys, 1):
        P = PARTS[k]
        head.append(f'<score-part id="P{n}"><part-name>{escape(P["name"])}</part-name>'
                    f'<part-abbreviation>{escape(P["abbr"])}</part-abbreviation>'
                    f'<score-instrument id="P{n}-I1"><instrument-name>{escape(P["name"])}</instrument-name>'
                    f'<instrument-sound>{P["sound"]}</instrument-sound></score-instrument></score-part>')
    head.append("</part-list>")
    body = [part_xml(f"P{n}", k, top=(n == 1)) for n, k in enumerate(keys, 1)]
    return "\n".join(head + body + ["</score-partwise>"])


if __name__ == "__main__":
    outdir = sys.argv[1]
    duet = ["flute", "clarinet"]
    jobs = {"hedwig_full_score": duet}
    for k in duet:
        jobs[f"hedwig_{k}"] = [k]
    for name, keys in jobs.items():
        with open(f"{outdir}/{name}.musicxml", "w") as f:
            f.write(score_xml(keys))
        print("wrote", name)
