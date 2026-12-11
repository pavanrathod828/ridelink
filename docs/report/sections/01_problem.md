<!--
REPORT SECTION 1 of 7: Problem Statement
Owner: Role 2 (Road network and data). Word budget: ~120 words.
Rewrite in your own words (Turnitin); numbers come from placeholders, never typed by hand.
When done, change the part line below to: status: rewritten by <your name>
Facts and sources: commuter campus, drivers vs riders (README.md "Overview"); driver and rider
fields (app/models.py); real roads, simulated people (README.md "Overview").
-->
# Problem Statement

<!-- part: Role 2 | status: AI draft -->
California State University, Long Beach (CSULB) is a commuter campus where most students drive alone, and many drivers pass close to other students' homes without knowing it. RideLink treats this as a matching problem. Each driver has a home, a number of seats, an earliest departure, a latest arrival and a maximum detour; each rider has a pickup point and a latest arrival. The goal is to give rides to as many riders as possible and, among those assignments, to add the least extra driving, while every car's full route respects the driver's detour limit and every passenger's deadline. The roads are real; the drivers and riders are simulated.
<!-- end of part -->
