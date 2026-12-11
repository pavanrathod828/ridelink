"""Shortest travel times on the road graph G: our own Dijkstra, plus the detour formula.

Idea
----
Dijkstra's algorithm finds the shortest travel time from one source to EVERY node
of a graph whose edge weights are never negative (travel times never are).
It repeatedly settles the closest unsettled node, then "relaxes" its outgoing
edges: if going through that node is faster, we update the neighbor.

We use a binary heap (Python's heapq) as the priority queue with LAZY DELETION:
instead of decreasing a key inside the heap, we push a new (distance, node) entry
and skip stale entries when they are popped.

Inputs : a DiGraph G with a numeric edge attribute (default "travel_time", seconds)
         and a source node.
Outputs: dist[node] = shortest time from source (only reachable nodes appear)
         pred[node] = previous node on that shortest path (to rebuild routes)
Complexity: O(E log V) per run with a binary heap.

How RideLink uses it (`TravelTimes`)
-----------------------------------
* One run from every driver home and every rider pickup: gives t(x, y) for any
  person x and any node y.
* One run from campus C on the REVERSED graph: an edge u->v becomes v->u, so the
  distance from C to x in the reversed graph equals t(x, C) in G. One run gives
  every person's travel time TO campus. Total: |D| + |R| + 1 runs.

Detour of driver d picking up rider r on the way to campus C:
    detour(d, r) = t(d, r) + t(r, C) - t(d, C)
"""

from __future__ import annotations

import heapq
import math

import networkx as nx

INF = math.inf


def dijkstra(G: nx.DiGraph, source, weight: str = "travel_time") -> tuple[dict, dict]:
    """Shortest distances and predecessors from `source` to every reachable node."""
    dist = {source: 0.0}
    pred = {source: None}
    settled = set()
    heap = [(0.0, source)]  # (distance so far, node)

    while heap:
        d, u = heapq.heappop(heap)
        if u in settled:
            continue  # stale entry: u was already settled with a smaller distance
        settled.add(u)

        for v, data in G[u].items():  # outgoing edges u -> v
            nd = d + data[weight]
            if nd < dist.get(v, INF):  # found a faster way to reach v
                dist[v] = nd
                pred[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, pred


def path_from_pred(pred: dict, source, target) -> list:
    """Rebuild source -> ... -> target by walking predecessors backwards."""
    if target not in pred:
        return []  # unreachable
    path = [target]
    while path[-1] != source:
        path.append(pred[path[-1]])
    return path[::-1]


def path_to_campus(pred_rev: dict, x, campus) -> list:
    """Path x -> ... -> campus from the REVERSED-graph run.

    In the reversed run, pred_rev[x] = y means the reversed edge y->x was used,
    i.e. the real edge x->y. So following pred_rev from x walks forward to campus.
    """
    if x not in pred_rev:
        return []
    path = [x]
    while path[-1] != campus:
        path.append(pred_rev[path[-1]])
    return path


class TravelTimes:
    """All the shortest-path information one request needs, computed once.

    t(a, b)        travel time a -> b in seconds (a must be a person node or campus)
    to_campus(x)   travel time x -> campus, from the reversed-graph run
    path(a, b)     list of nodes on the fastest a -> b path
    """

    def __init__(self, G: nx.DiGraph, sources, campus, weight: str = "travel_time"):
        self.G = G
        self.campus = campus
        self.weight = weight
        self._dist: dict = {}
        self._pred: dict = {}
        for s in set(sources):  # each distinct node only once (cache per request)
            self._dist[s], self._pred[s] = dijkstra(G, s, weight)
        # One run from campus on the reversed graph gives t(x, campus) for every x.
        self._dist_rev, self._pred_rev = dijkstra(G.reverse(copy=False), campus, weight)

    @property
    def runs(self) -> int:
        return len(self._dist) + 1

    def t(self, a, b) -> float:
        if b == self.campus:
            return self.to_campus(a)
        return self._dist[a].get(b, INF)

    def to_campus(self, x) -> float:
        return self._dist_rev.get(x, INF)

    def path(self, a, b) -> list:
        if b == self.campus:
            return path_to_campus(self._pred_rev, a, self.campus)
        return path_from_pred(self._pred[a], a, b)

    def detour(self, d_home, r_pickup) -> float:
        """Extra seconds driver d spends to pick up r: t(d,r) + t(r,C) - t(d,C)."""
        return self.t(d_home, r_pickup) + self.to_campus(r_pickup) - self.to_campus(d_home)

    def path_length_m(self, path: list) -> float:
        return sum(self.G[u][v]["length"] for u, v in zip(path, path[1:]))
