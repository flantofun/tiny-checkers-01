# Tiny checkers engine

A deterministic English draughts (checkers) engine in at most 4,096 bytes of
Python 3, standard library only. It plays through the env at MAKEFUN_ENV_URL:
iterative-deepening alpha-beta with a transposition table, capture
quiescence, killer ordering and a fixed node budget (never a clock), so a
replay makes the same moves.

Entry for make.fun's "The strongest checkers engine in 4 KB of Python,
1 December 2026" bounty.
