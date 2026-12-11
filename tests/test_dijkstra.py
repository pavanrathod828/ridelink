"""Stage 1: our Dijkstra, the reversed-graph trick and the detour formula."""

import random

import networkx as nx
import pytest

from app.shortest_path import INF, TravelTimes, dijkstra, path_from_pred
from tests.helpers import road

# Hand-made 6-node directed graph (weights in seconds).
#
#   A --7--> B --10--> D --2--> F
#   |        |  ^      |
#   9       15  |      6 (one-way D->E)
#   v        v  11     v
#   C --2--> E -+---9->F         also A --14--> F (one-way, slow)
#
HAND_EDGES = {
    ("A", "B"): 7, ("A", "C"): 9, ("A", "F"): 14,
    ("B", "D"): 10, ("B", "E"): 15,
    ("C", "E"): 2,
    ("E", "D"): 11, ("E", "F"): 9,
    ("D", "F"): 2, ("D", "E"): 6,
}
# Worked out by hand from A:
#   B = 7 (A-B)          C = 9 (A-C)          E = 11 (A-C-E)
#   D = 17 (A-B-D; A-C-E-D would be 22)       F = 14 (A-F direct beats A-C-E-F = 20, A-B-D-F = 19)
HAND_ANSWER_FROM_A = {"A": 0, "B": 7, "C": 9, "D": 17, "E": 11, "F": 14}


def test_hand_worked_six_node_graph():
    G = road(HAND_EDGES)
    dist, pred = dijkstra(G, "A")
    assert dist == HAND_ANSWER_FROM_A
    assert path_from_pred(pred, "A", "D") == ["A", "B", "D"]
    assert path_from_pred(pred, "A", "E") == ["A", "C", "E"]


def test_one_way_edges_are_respected():
    G = road(HAND_EDGES)
    dist_f, _ = dijkstra(G, "F")
    assert dist_f == {"F": 0}  # F has no outgoing edges: nothing else is reachable
    dist_d, _ = dijkstra(G, "D")
    assert "A" not in dist_d  # nothing leads back to A


@pytest.mark.parametrize("seed", range(100))
def test_matches_networkx_on_random_digraphs(seed):
    rng = random.Random(seed)
    n = rng.randint(5, 40)
    G = nx.gnp_random_graph(n, rng.uniform(0.05, 0.4), seed=seed, directed=True)
    for u, v in G.edges:
        G[u][v]["travel_time"] = rng.uniform(1, 100)
    source = rng.randrange(n)

    ours, _ = dijkstra(G, source)
    theirs = nx.single_source_dijkstra_path_length(G, source, weight="travel_time")
    assert ours.keys() == theirs.keys()
    for node, d in theirs.items():
        assert ours[node] == pytest.approx(d)
        assert ours[node] == pytest.approx(nx.dijkstra_path_length(G, source, node, weight="travel_time"))


def test_reversed_graph_gives_time_to_campus():
    """One run from campus on G.reverse() == a separate run from every node to campus."""
    rng = random.Random(7)
    G = nx.gnp_random_graph(30, 0.2, seed=7, directed=True)
    for u, v in G.edges:
        G[u][v]["travel_time"] = rng.uniform(1, 50)
    campus = 0
    tt = TravelTimes(G, sources=[], campus=campus)
    for x in G.nodes:
        forward, _ = dijkstra(G, x)
        assert tt.to_campus(x) == pytest.approx(forward.get(campus, INF))


def test_path_to_campus_follows_real_edges():
    G = road(HAND_EDGES)
    tt = TravelTimes(G, sources=["A"], campus="F")
    path = tt.path("A", "F")
    assert path[0] == "A" and path[-1] == "F"
    assert all(G.has_edge(u, v) for u, v in zip(path, path[1:]))
    assert sum(G[u][v]["travel_time"] for u, v in zip(path, path[1:])) == pytest.approx(tt.to_campus("A"))


def test_detour_is_zero_for_rider_on_the_drivers_route():
    G = road(HAND_EDGES)
    tt = TravelTimes(G, sources=["A", "C", "B"], campus="D")
    # A's fastest way to D is A-B-D (17), so a rider at B costs nothing extra:
    # detour = t(A,B) + t(B,D) - t(A,D) = 7 + 10 - 17 = 0
    assert tt.detour("A", "B") == pytest.approx(0)
    # C is off the route: t(A,C) + t(C,D) - t(A,D) = 9 + 13 - 17 = 5
    assert tt.detour("A", "C") == pytest.approx(5)


def test_detour_zero_on_real_map():
    """Same property on the real road graph: any node on a driver's fastest path has detour 0."""
    from app.graph_loader import campus_node, get_road_graph, snap
    from app.models import CAMPUS_LATLON

    G = get_road_graph()
    campus = campus_node(G, CAMPUS_LATLON)
    home = snap(G, 33.8030, -118.1320)
    tt = TravelTimes(G, [home], campus)
    path = tt.path(home, campus)
    for mid in path[1:-1:5]:
        tt2 = TravelTimes(G, [home, mid], campus)
        assert tt2.detour(home, mid) == pytest.approx(0, abs=1e-6)
