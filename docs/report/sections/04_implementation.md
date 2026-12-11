<!--
REPORT SECTION 4 of 7: Implementation
Owners: Role 1 writes Part A (back end); Role 6 writes Part B (front end).
Word budget: ~120 words in total.
Rewrite in your own words (Turnitin); numbers come from placeholders, never typed by hand.
Edit only your part: the lines between your "part" line and its "end of part" line (keep both;
they stop merge conflicts). When done, change your part line to: status: rewritten by <your name>
Facts and sources: requirements.txt, app/main.py (endpoints, StaticFiles), scripts/build_map.py,
frontend/package.json, frontend/src/App.jsx (tabs), results/metrics.csv runtime_ms.
-->
# Implementation

<!-- part: Role 1 | status: AI draft -->
The back end uses Python 3.11, FastAPI and NetworkX. The API is stateless: each request carries its scenario and settings, and /match, /compare and /graph/stats return JSON. OSMnx saved the map once, offline, as data/roads.json, so the app itself needs only NetworkX.
<!-- end of part -->
<!-- part: Role 6 | status: AI draft -->
The front end uses React 19 and Vite, with React-Leaflet for the map, react-force-graph-2d for graph B, Recharts for charts and Axios for requests; its tabs are Map, Compatibility graph, Compare and Add yourself. FastAPI serves the committed front-end build, so pip install -r requirements.txt and uvicorn app.main:app run everything. One match on the normal scenario takes about {{normal.flow.runtime_ms|s1}} seconds.
<!-- end of part -->
