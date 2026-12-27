# Set Cover Blitz: Minimum Subsets in Least CPU

![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg) ![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/zichen1003/set-cover-blitz-solver/rank.svg) ![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/zichen1003/set-cover-blitz-solver/reward.svg)

Exact minimum set cover for batches of instances (universe up to 40
elements, up to 64 subsets), entered in the
[make.fun bounty](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499).
`main.py` reads the single file in `/input` and writes one answer per
instance to `/output` (the fewest subsets covering the universe, or
`-1` when some element is in no subset). With no `/input` directory it
falls back to standard input/output for local testing.

## Algorithm

Subsets are Python integer bitmasks. Per instance:

- duplicate, empty and dominated subsets (contained in another subset)
  are dropped; an uncovered element in the union means `-1`;
- essential subsets — the only subset covering some element — are
  forced, and the reduction repeats on what remains;
- the remaining elements are renumbered rarest-first, so the branching
  element is simply the lowest set bit of the uncovered mask;
- a lower bound comes from the largest subset sizes (prefix sums) and
  from a greedy packing of elements no two of which share a subset;
  a greedy cover gives the upper bound;
- then a depth-first decision search answers "cover in k subsets?"
  for k = lower bound, lower bound + 1, …  It branches on the rarest
  uncovered element, tries that element's subsets by decreasing gain
  while skipping gain-dominated ones, prunes with the size bound and
  two packing bounds (the second, smallest-conflict-first, is checked
  when the first is exactly tight), and memoises failed uncovered
  masks together with the largest k they failed at.

The first feasible k is the exact minimum; if none below the greedy
bound works, the greedy bound itself is the answer.

## Testing

All four public examples from the competition kit match their reference
outputs exactly. Optimality was also checked against brute-force
enumeration on 400 random small instances (no mismatches), and the
62-instance practice batch solves in roughly 0.19 s in-process on a
shared development VM, well inside the 1.7 s per-test cap.
