"""악보 규칙 테스트: python3 -m unittest discover -s HedwigsTheme/source -v"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen  # noqa: E402

A_MINOR = {9, 11, 0, 2, 4, 5, 7}          # 콘서트 A단조 (A B C D E F G)
B_MINOR = {11, 1, 2, 4, 6, 7, 9}          # 클라리넷 기보 B단조 (B C# D E F# G A)


def notes(music):
    for i, m in enumerate(music, start=1):
        for p, d, tie in m:
            yield i, p, d, tie


class Score(unittest.TestCase):
    def setUp(self):
        self.fl = gen.flute()
        self.cl = gen.clarinet()
        self.clw = gen.written(self.cl)

    def test_shape(self):
        for music in (self.fl, self.cl, self.clw):
            self.assertEqual(len(music), gen.NBARS)
            for i, m in enumerate(music, start=1):
                self.assertEqual(sum(d for _, d, _ in m), gen.bar_len(i), i)

    def test_meter(self):
        self.assertEqual(gen.METER[1], (3, 8))
        self.assertEqual([m for m in gen.METER if gen.METER[m] == (2, 2)], list(range(34, 42)))

    def test_ranges(self):
        fl = [gen.midi(p) for _, p, _, _ in notes(self.fl) if p != "r"]
        cl = [gen.midi(p) for _, p, _, _ in notes(self.clw) if p != "r"]
        self.assertGreaterEqual(min(fl), gen.midi("D4"))
        self.assertLessEqual(max(fl), gen.midi("G5"))
        self.assertGreaterEqual(min(cl), gen.midi("E3"))       # 클라리넷 최저음
        self.assertLessEqual(max(cl), gen.midi("A4"))          # 브레이크 아래

    def test_flute_above_clarinet(self):
        # 같은 순간 플루트가 항상 클라리넷(실음)보다 위
        for i, (a, b) in enumerate(zip(self.fl, self.cl), start=1):
            def at(m, t):
                pos = 0
                for p, d, _ in m:
                    if pos <= t < pos + d:
                        return p
                    pos += d
            for t in range(gen.bar_len(i)):
                pa, pb = at(a, t), at(b, t)
                if "r" not in (pa, pb):
                    self.assertGreater(gen.midi(pa), gen.midi(pb), (i, t, pa, pb))

    def test_accompaniment_diatonic(self):
        # 반주(주선율이 아닌 마디)는 임시표 없음
        for start, lead, last in ((gen.PASS1, gen.LEAD1, 32), (gen.PASS2, gen.LEAD2, 34)):
            for t in range(1, last + 1):
                for who, music, pcs in (("fl", self.fl, A_MINOR), ("cl", self.clw, B_MINOR)):
                    if lead[t] in (who, "both"):
                        continue
                    m = music[start + t - 2]
                    body = m[:-1] if t in gen.PICKUP_BARS else m   # 마지막 8분음표는 다음 악구 픽업
                    for p, _, _ in body:
                        if p != "r":
                            self.assertIn(gen.midi(p) % 12, pcs, (who, start + t - 1, p))

    def test_call_and_response(self):
        for lead in (gen.LEAD1, gen.LEAD2):
            fl = sum(1 for v in lead.values() if v in ("fl", "both"))
            cl = sum(1 for v in lead.values() if v in ("cl", "both"))
            self.assertGreaterEqual(min(fl, cl), 12)
        # 주선율은 원곡 그대로 (1st pass: 픽업 넘김 마디 제외)
        for t in range(1, 33):
            who = gen.LEAD1[t]
            music, ref = (self.fl, gen.TH_FL) if who == "fl" else (self.cl, gen.TH_CL)
            got = music[gen.PASS1 + t - 2]
            want = ref[t - 1]
            if t in gen.PICKUP_BARS and gen.LEAD1.get(t + 1) != who:
                got, want = got[:-1], want[:-1]
            self.assertEqual([(p, d) for p, d, _ in got], [(p, d) for p, d, _ in want], t)

    def test_rhythms(self):
        allowed = {1, 2, 3, 4, 6, 8}
        for music in (self.fl, self.clw):
            for i, p, d, _ in notes(music):
                self.assertIn(d, allowed, (i, p, d))
                if d in (1, 3):   # 16분음표는 원곡 선율의 부점 리듬(점8분+16분)에만
                    self.assertTrue(gen.PASS1 <= i < gen.BRIGHT or i >= gen.PASS2, i)

    def test_musicxml(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.check_call([sys.executable, os.path.join(HERE, "gen.py"), d], stdout=subprocess.DEVNULL)
            names = sorted(os.listdir(d))
            self.assertEqual(names, ["hedwig_clarinet.musicxml", "hedwig_flute.musicxml",
                                     "hedwig_full_score.musicxml"])
            import xml.dom.minidom
            for n in names:
                xml.dom.minidom.parse(os.path.join(d, n))


if __name__ == "__main__":
    unittest.main()
