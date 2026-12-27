"""The contest holes written by --holes."""

import struct
import unittest
from unittest import mock

import turfmastrand as t
from tests.common import EDGE_SEEDS, load_rom, randomized, rom_available


class EligibleHolesTest(unittest.TestCase):
    def test_par_and_yardage_rules(self):
        pars = [3, 4, 4, 4, 5, 5, 3]
        yards = [500, 424, 425, 426, 300, 600, 95]
        self.assertEqual(t.contest_holes(pars, yards), ([3, 4, 5, 6], [1, 7]))

    def test_no_eligible_holes(self):
        self.assertEqual(t.contest_holes([4, 4], [424, 300]), ([], []))


class CandidatesTest(unittest.TestCase):
    def setUp(self):
        self.rng = t.Pcg32()
        self.rng.srandom(1, t.DEFAULT_INC)

    def test_no_holes(self):
        self.assertEqual(t.contest_candidates(self.rng, []), (0, 0))

    def test_one_hole_is_used_twice(self):
        self.assertEqual(t.contest_candidates(self.rng, [7]), (7, 7))

    def test_two_holes_are_both_used(self):
        seen = {t.contest_candidates(self.rng, [3, 8]) for _ in range(100)}
        self.assertEqual(seen, {(3, 8), (8, 3)})

    def test_every_ordered_pair_of_different_holes_is_possible(self):
        seen = {t.contest_candidates(self.rng, [3, 8, 12]) for _ in range(500)}
        self.assertEqual(seen, {(3, 8), (3, 12), (8, 3), (8, 12), (12, 3), (12, 8)})


def rows(data):
    return [struct.unpack_from(">4b", data, t.CONTEST_HOLES_OFFSET + 4 * course) for course in range(4)]


def rounds(data, course):
    """The contests the game can pick for a round on this course, one list per mask."""
    result = []
    for i in range(4):
        mask = data[t.CONTEST_MASKS_OFFSET + 8 * i:][:8]
        # Bytes 4-7 can add a third contest.
        result.append([hole for hole, use in zip(rows(data)[course] * 2, mask) if use and hole])
    return result


class YardsTest(unittest.TestCase):
    def test_leading_space(self):
        self.assertEqual(t.course_yards(bytearray(b"??" + b" 95450" * 9), 2), [95, 450] * 9)


@unittest.skipUnless(rom_available(), "200-p1.p1 not found (set TURFMASTRAND_ROM)")
class RomTest(unittest.TestCase):
    def swapped(self, rom):
        data = bytearray(rom)
        t.byteswap(data)
        return data

    def test_original_tables(self):
        original = self.swapped(load_rom())
        self.assertEqual(
            original[t.CONTEST_MASKS_OFFSET:t.CONTEST_HOLES_OFFSET + 16].hex(),
            "ff0000ff00ff0000" "00ffff00ff000000" "ff0000ff0000ff00" "00ffff00000000ff"
            "04f70bf1" "07fd0af2" "05fd0cf2" "04f80ff4")

    def test_known_seed(self):
        data = self.swapped(randomized(0x1234, ["--holes"]))
        self.assertEqual(rows(data), [(13, -7, 14, -4), (11, -12, 4, -16), (14, -3, 17, -18), (18, -17, 15, -4)])

    def test_every_round_follows_the_rules(self):
        for seed in [int(text, 16) for text in EDGE_SEEDS] + list(range(100)):
            data = self.swapped(randomized(seed, ["--holes"]))
            for course, (info, yards_offset) in enumerate(zip(t.HOLE_INFO_OFFSETS, t.HOLE_YARDS_OFFSETS)):
                pars = t.course_pars(data, info)
                yards = [int(data[yards_offset + 3 * hole:][:3]) for hole in range(18)]
                can_drive = any(p == 5 or p == 4 and y >= 425 for p, y in zip(pars, yards))
                for contests in rounds(data, course):
                    with self.subTest(seed=seed, course=course, contests=contests):
                        drives = [hole for hole in contests if hole > 0]
                        pins = [-hole for hole in contests if hole < 0]
                        self.assertEqual(len(drives), int(can_drive))
                        self.assertEqual(len(pins), int(3 in pars))
                        for hole in drives:
                            par, yard = pars[hole - 1], yards[hole - 1]
                            self.assertTrue(par == 5 or par == 4 and yard >= 425, (par, yard))
                        for hole in pins:
                            self.assertEqual(pars[hole - 1], 3)

    def test_rounds_use_every_combination_of_candidates(self):
        data = self.swapped(randomized(0x1234, ["--holes"]))
        self.assertEqual({frozenset(contests) for contests in rounds(data, 0)},
                         {frozenset(pair) for pair in ((13, -7), (13, -4), (14, -7), (14, -4))})

    def test_courses_with_few_eligible_holes(self):
        for seed, course, row in ((0x12, 1, (17, 0, 18, 0)),     # no par 3
                                  (0x670F1, 1, (0, -3, 0, -6)),  # no longest drive hole
                                  (6, 0, (13, -7, 14, -7)),      # one par 3
                                  (0x288F, 3, (14, -10, 14, -18))):  # one longest drive hole
            with self.subTest(seed=seed):
                self.assertEqual(rows(self.swapped(randomized(seed, ["--holes"])))[course], row)

    def test_only_the_contest_tables_change(self):
        flags = ["--holes", "--pins"]
        with_patch = self.swapped(randomized(5, flags))
        with mock.patch.object(t, "patch_contests", lambda rng, data: None):
            without = self.swapped(randomized(5, flags))
        changed = {i for i, (a, b) in enumerate(zip(with_patch, without)) if a != b}
        self.assertTrue(changed)
        self.assertLessEqual(changed, set(range(0x15AB1E, 0x15AB4E)))

    def test_pins_only_keeps_the_original_contests(self):
        tables = slice(0x15AB1E, 0x15AB4E)
        self.assertEqual(self.swapped(randomized(5, ["--pins"]))[tables], self.swapped(load_rom())[tables])


if __name__ == "__main__":
    unittest.main()
