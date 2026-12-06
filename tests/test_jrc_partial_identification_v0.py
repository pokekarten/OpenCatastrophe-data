# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Exact-rational regression on aggregate research evidence; no original JRC knots."""
import itertools
import unittest
from fractions import Fraction as F

ROWS = {
    "forecast": ((0,172,5689,80311),(1,11,2776,2724),(2,14,3533,3467),
                 (3,24,6302,5698),(4,35,6424,28576)),
    "corrected": ((0,147,20973,52527),(1,27,3700,9800),(2,9,2311,2189),
                  (3,16,3955,4045),(4,57,28035,28965)),
}
WIDTHS = (500,500,500,500,1000,1000,1000,1000)
CONSTRAINTS = (((-1,0,0),F(-2,5)),((1,-1,0),F(0)),
               ((0,1,0),F(27,40)),((0,-1,-1),F(-27,20)),
               ((0,0,1),F(9,10)),((0,0,-1),F(-4,5)))

def dot(a,b):
    return sum((x*y for x,y in zip(a,b)), F(0))

def solve(equalities):
    m = [[F(x) for x in a]+[b] for a,b in equalities]
    for i in range(3):
        pivot = next((j for j in range(i,3) if m[j][i]), None)
        if pivot is None:
            return None
        m[i],m[pivot] = m[pivot],m[i]
        d = m[i][i]
        m[i] = [x/d for x in m[i]]
        for j in range(3):
            if i != j:
                d = m[j][i]
                m[j] = [x-d*y for x,y in zip(m[j],m[i])]
    return tuple(row[-1] for row in m)

def vertices():
    out = set()
    for c in itertools.combinations(CONSTRAINTS,3):
        v = solve(c)
        if v is not None and all(dot(a,v)<=b for a,b in CONSTRAINTS):
            out.add(v)
    return out

def knots(v):
    x,y,z = v
    k = (F(0),F(1,4),F(2,5),x,y,F(27,20)-y,z,F(9,5)-z,F(1))
    if not all(a<=b for a,b in zip(k,k[1:])):
        raise ValueError("candidate damage curve is not monotone")
    if tuple((k[i]+k[i+1])/2 for i in (0,1,4,6)) != (
            F(1,8),F(13,40),F(27,40),F(9,10)):
        raise ValueError("candidate curve violates stored JRC evaluations")
    return k

def weights(rows):
    w = [F(0)]*9
    if sum(row[1] for row in rows)!=256:
        raise ValueError("unexpected number of original tile cells")
    seen = set()
    for i,n,right,left in rows:
        if (type(i) is not int or i not in range(len(WIDTHS)) or i in seen
                or any(type(x) is not int for x in (n,right,left))
                or n <= 0 or right < 0 or left < 0
                or right+left != n*WIDTHS[i]):
            raise ValueError("invalid or duplicate depth-bin aggregate")
        seen.add(i)
        w[i] += F(left,WIDTHS[i]*256)
        w[i+1] += F(right,WIDTHS[i]*256)
    if sum(w)!=1 or any(x<0 for x in w):
        raise ValueError("invalid interpolation weights")
    return w

class PartialIdentificationTests(unittest.TestCase):
    def test_invalid_curve_rejected_even_with_optimized_python(self):
        # A caller may use knots() independently of vertices(); no assert-only gate.
        for candidate in ((F(1,10),F(1,2),F(4,5)),
                          (F(1,2),F(2,5),F(4,5)),
                          (F(1,2),F(3,5),F(1,2))):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                knots(candidate)


    def test_reject_corrupt_or_duplicate_aggregates(self):
        valid = ROWS["forecast"]
        invalid = (
            valid + (valid[0],),
            ((8,172,5689,80311),) + valid[1:],
            ((0,172,-1,86001),) + valid[1:],
            ((0,172,86001,-1),) + valid[1:],
            ((0,172,5689,80310),) + valid[1:],
            ((0,172,5689,80311),) + valid[1:-1] + (valid[0],),
        )
        for rows in invalid:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                weights(rows)


    def test_exact_bounds_and_previous_replay_containment(self):
        vs = vertices()
        self.assertEqual(len(vs),8)
        wf,wc = (weights(ROWS[name]) for name in ("forecast","corrected"))
        wd = [c-f for f,c in zip(wf,wc)]
        for w,lower,upper,reported in (
            (wf,"0.159758984375","0.2101384765625","0.187335546875"),
            (wc,"0.2617490234375","0.2831740234375","0.2718943359375"),
            (wd,"0.073035546875","0.1019900390625","0.0845587890625"),
        ):
            with self.subTest(lower=lower):
                values = [dot(w,knots(v)) for v in vs]
                self.assertEqual(min(values),F(lower))
                self.assertEqual(max(values),F(upper))
                self.assertLessEqual(min(values),F(reported))
                self.assertLessEqual(F(reported),max(values))

if __name__ == "__main__":
    unittest.main()
