# Changelog

## 0.3 - 2026-12-26

### Added

- `--holes` moves the closest to the pin and longest drive contests to holes that suit them.
  Closest to the pin is only on par 3s. Longest drive is only on par 5s, and par 4s of 425 yards
  or more.
- Each course gets up to two possible holes for each contest, chosen by the seed. A contest is
  left out of a course that has no suitable hole for it.

With `--pins` alone, the original contests are unchanged.

## 0.2 - 2026-12-24

### Changed

- The title screen shows `TurfMastRand.PY v0.2 0x<seed>`. The watermark uses the same text and is
  now at `0xFFFC0`.
- The version line printed by the program is now `TurfMastRand.py v0.2`.

### Fixed

- After `--holes`, the scorecard's par rows, including OUT and TOTAL, show the pars of the new
  holes.
- After `--holes`, the OUT and TOTAL score colours, the sound cue after hole 9 and the BEST SCORE
  table use the real par of each course instead of 36 and 72.

## 0.1 - 2026-12-24

First release: a Python 3.9+ port of the C program
[StiNKzz/turfmastrand](https://github.com/StiNKzz/turfmastrand).

### Added

- `--holes` shuffles the order of the holes.
- `--pins` generates new pin locations for each hole.
- `--seed` reproduces an earlier result.
