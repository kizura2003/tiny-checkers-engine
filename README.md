# Tiny Checkers Engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/kizura2003/tiny-checkers-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/kizura2003/tiny-checkers-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An English draughts (8x8 checkers) engine in at most 4,096 bytes of
Python 3.13 standard library, built for the make.fun competition
"The strongest checkers engine in 4 KB of Python".

`main.py` is the whole engine. It talks to the competition env at
`MAKEFUN_ENV_URL` (`POST /game`, then `POST /move` with moves like
`c3d4` or `a3c5e7`) until the env answers `done`.

Search: iterative deepening alpha-beta with principal-variation
search, a transposition table, capture
quiescence (captures are compulsory and multi-jumps must continue),
and PST-ordered quiet moves. Evaluation covers material, advancement,
centre control, mobility, defended pieces and endgame amplification.
The budget is a fixed node count scaled by piece count, never a
clock, and there is no randomness, so replays play the same moves.

MIT licensed; see `LICENSE`.
