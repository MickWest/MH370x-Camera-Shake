| Check | Expected | This run | Result |
|---|---|---|---|
| 1 the rebuilt wiggle(), self-test | selftest passed | selftest passed | **PASS** |
| 1 the rebuilt wiggle() against After Effects itself (2026 noise) | 78 of 78 lines of After Effects 26.5's own values match, largest difference 5e-10 | 78 lines match, 0 do not, largest difference 5.0e-10 | **PASS** |
| 2 the measured shake | up-down SD 0.942 px, odd-even +0.583 px; left-right SD 0.664 px; the same as data/ to 0.02 px | up-down SD 0.942 px, odd-even +0.583 px; left-right SD 0.664 px; the same as data/ | **PASS** |
| 3 fit, 2014 noise (r with both wiggles) | up-down 0.989, left-right 0.940 | up-down 0.989, left-right 0.940 | **PASS** |
| 3 start frame 36 among all start frames | rank 1 of 8183 and 1 of 7554; largest other 0.331 and 0.289 | rank 1 of 8183 and 1 of 7554; largest other 0.331 and 0.289 | **PASS** |
| 3 both halves of the clip | rank 1 in each half, both directions | ranks 1, 1, 1, 1 | **PASS** |
| 3 odd-even step, up-down | measured +0.58 px, the 2014 wiggles +0.61 px, the 2026 wiggles +0.01 px | measured +0.58 px, the 2014 wiggles +0.61 px, the 2026 wiggles +0.01 px | **PASS** |
| 3 fit, 2026 noise | up-down 0.569, left-right 0.702 | up-down 0.569, left-right 0.702 | **PASS** |
| 3 left-right without the bad rows | 0.974 without frames 34-38; 0.973 with the robust measure | 0.974 without frames 34-38; 0.973 with the robust measure | **PASS** |
| 4 quick search (7,500 candidates), 2014 noise | up-down: x-rotation seed 1 12 Hz 23.976 fps start 36, r 0.976; left-right: y-rotation seed 2 13 Hz 23.976 fps start 36, r 0.912; all other candidates at most 0.55 | up-down: x-rotation seed 1 12 Hz 23.976 fps start 36, r 0.976; left-right: y-rotation seed 2 13 Hz 23.976 fps start 36, r 0.912; others at most 0.45 | **PASS** |
| 4 hold-out: the search on frames 0-119 only | up-down: x-rotation seed 1 12 Hz 23.976 fps start 36, r 0.981; left-right: y-rotation seed 2 13 Hz 23.976 fps start 36, r 0.846; all other candidates at most 0.70 | up-down: x-rotation seed 1 12 Hz 23.976 fps start 36, r 0.981; left-right: y-rotation seed 2 13 Hz 23.976 fps start 36, r 0.846; others at most 0.65 | **PASS** |
| 4 planted control (half of the power unrelated) | the planted wiggle (Position, seed 7, 12 Hz, 24 fps, start frame 4153) is the best candidate in both directions | up-down: position seed 7 12 Hz 24 fps start 4153; left-right: position seed 7 12 Hz 24 fps start 4153 | **PASS** |
| 4 seed 0, all 8 properties, 2014 noise | seed 0 (the top layer) gives only a relative of the up-down setting, r 0.719 (below 0.976), and at most 0.435 left-right | largest r 0.719 (up-down: x-rotation, 12 Hz, start frame 37) and 0.435 (left-right) | **PASS** |
| 5 full search (150,000 candidates), 2014 noise | up-down: x-rotation seed 1 12 Hz 23.976 fps start 36, r 0.976; left-right: y-rotation seed 2 13 Hz 23.976 fps start 36, r 0.912; all other candidates at most 0.55 | up-down: x-rotation seed 1 12 Hz 23.976 fps start 36, r 0.976; left-right: y-rotation seed 2 13 Hz 23.976 fps start 36, r 0.912; others at most 0.50 | **PASS** |
| 5 full search, 2026 noise | up-down: x-rotation seed 1 12 Hz 23.976 fps start 36, r 0.558; left-right: y-rotation seed 2 13 Hz 23.976 fps start 36, r 0.672; all other candidates at most 0.55 | up-down: x-rotation seed 1 12 Hz 23.976 fps start 36, r 0.558; left-right: y-rotation seed 2 13 Hz 23.976 fps start 36, r 0.672; others at most 0.48 | **PASS** |
| 5 Position and Anchor Point, seeds 1-300, 2014 noise | nothing fits: largest r 0.547 (up-down) and 0.472 (left-right) | largest r 0.547 (up-down) and 0.472 (left-right) | **PASS** |

16 pass, 0 fail, 0 not run
