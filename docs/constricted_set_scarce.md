# Constricted set on `scarce` (Role 5)

`scarce` has 10 drivers with 28 seats in total, and 60 riders. Measured with
`constricted.find_constricted_set` on B (default settings: 10-minute detour limit, no rush hour,
no closures); the Compatibility graph tab shows the same result.

## What B looks like

| | Value |
|---|---|
| Drivers | 10 |
| Riders | 60 |
| Seats | 28 |
| Compatible pairs (edges of B) | 533 |
| Riders with no compatible driver (degree 0) | 0 |

## The constricted set

| | Value |
|---|---|
| S (riders) | all 60 riders, R01 to R60 |
| N(S) (their compatible drivers) | all 10 drivers, D01 to D10 |
| \|S\| | 60 |
| seats(N(S)) | 28 |
| Max flow = min cut | 28 |

Hall's condition (many-to-one version) says every rider in S can be served only if the drivers they
can reach have at least |S| seats between them. Here |S| = 60 but seats(N(S)) = 28, so the
condition fails: **at most 28 of the 60 riders can ever get a ride, whatever algorithm we use.**

How the code finds S: it builds a flow network (source → each rider, capacity 1; rider → each
compatible driver, unlimited; driver → sink, capacity = seats) and takes a minimum cut. The riders
still on the source side of the cut are S, and their neighbors in B are N(S). Because max flow =
min cut = 28 < 60 active riders, a constricted set exists.

## Matches the results

From `results/metrics.csv`, row `scarce`: greedy, min-cost flow and stable each serve **28 of 60**
riders and fill **100%** of the seats. They only differ in total detour (flow 22.0 min, greedy
27.9 min, stable 35.3 min). No algorithm can beat 28, which is exactly what the constricted set
predicts: the limit is seats, not the matching method.

Here S is the whole rider side because B is dense (most riders can reach most drivers). On a sparser
B, S can be a smaller group: for example, several riders who can only reach one driver with one
seat.

---
Prepared by Aryan Lakhani (team lead) with Claude Code, for Role 5.
