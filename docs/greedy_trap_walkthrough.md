# Greedy Trap Walkthrough

## Scenario setup

Dana (D1) and Marco (D2) each have one available seat. Both riders need to get to CSULB. The table shows how many minutes each driver would add to their usual trip by picking up each rider.

| Driver | Detour to pick up Rider A | Detour to pick up Rider B |
| --- | ---: | ---: |
| Dana (D1) | 0.00 min | 2.93 min |
| Marco (D2) | 2.24 min | 3.31 min (misses the arrival deadline) |

Rider A is already on Dana's fastest route to campus. Rider B needs to arrive by 8:15 a.m., and Marco cannot leave before 8:40 a.m. That makes Dana the only driver who can pick up Rider B and arrive on time.

## What Greedy does

Greedy matches Dana with Rider A first because that pickup adds zero minutes to Dana's trip. Dana's only seat is now full, so Rider B is left without a ride. Greedy matches one of the two riders, with zero minutes of total detour.

## What Min-Cost Flow does

Min-cost flow assigns Rider B to Dana and Rider A to Marco. Both riders get a ride, with about 5.2 minutes of total detour. The algorithm prioritizes matching as many riders as possible, then minimizes the total detour among assignments that match that many riders.