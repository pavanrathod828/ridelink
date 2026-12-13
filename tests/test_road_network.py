"""Role 2: road graph G, snapping, rush hour, scenario placement and preset closures.

Complements the data + road graph tests in test_routing_and_more.py.
"""

import pytest

from app.closures import preset_closures
from app.graph_loader import apply_conditions, campus_node, get_road_graph, haversine_m, snap
from app.models import CAMPUS_LATLON
from app.scenario_gen import MIN_DIST_FROM_CAMPUS_M, generate
from app.shortest_path import dijkstra, path_from_pred
from tests.helpers import road


# ------------------------------------------------------------- snapping
def test_snap_picks_the_nearest_node_by_brute_force():
    """snap() must agree with checking every node by hand, for a few points around campus."""
    G = get_road_graph()
    points = [CAMPUS_LATLON, [33.7990, -118.1290], [33.7590, -118.1370], [33.8030, -118.0880]]
    for lat, lon in points:
        nearest = min(G.nodes, key=lambda n: haversine_m(lat, lon, G.nodes[n]["lat"], G.nodes[n]["lon"]))
        assert snap(G, lat, lon) == nearest


def test_snap_min_degree_skips_dead_ends():
    """On a tiny graph, the closest node is a dead end; min_degree=2 must skip it."""
    #  A <-> B <-> C, and a dead end D (only B -> D)
    G = road({("A", "B"): 1, ("B", "A"): 1, ("B", "C"): 1, ("C", "B"): 1, ("B", "D"): 1})
    coords = {"A": (0.0, 0.0), "B": (0.0, 0.01), "C": (0.0, 0.02), "D": (0.0, 0.03)}
    for n, (lat, lon) in coords.items():
        G.nodes[n]["lat"], G.nodes[n]["lon"] = lat, lon
    # Only B has 2 roads in (A, C) and 2 out (A, C, D); D is a dead end (1 in, 0 out)
    assert snap(G, 0.0, 0.031) == "D"
    assert snap(G, 0.0, 0.031, min_degree=2) == "B"


def test_campus_snaps_close_to_csulb():
    """Campus is a two-way intersection within 500 m of the CSULB point (Beach Drive)."""
    G = get_road_graph()
    c = campus_node(G, CAMPUS_LATLON)
    assert haversine_m(*CAMPUS_LATLON, G.nodes[c]["lat"], G.nodes[c]["lon"]) < 500


# ------------------------------------------------------------- rush hour
def test_rush_hour_keeps_the_same_fastest_routes():
    """Gotcha 6: x1.5 on every edge scales every path by 1.5, so the fastest route stays fastest."""
    G = get_road_graph()
    H = apply_conditions(G, rush_hour=True)
    campus = campus_node(G, CAMPUS_LATLON)
    sources = sorted(G.nodes)[:: len(G) // 5][:5]
    for s in sources:
        dist_g, pred_g = dijkstra(G, s)
        dist_h, _ = dijkstra(H, s)
        assert dist_h[campus] == pytest.approx(dist_g[campus] * 1.5)
        # the normal-time route costs exactly the rush-hour optimum on H
        path = path_from_pred(pred_g, s, campus)
        cost_h = sum(H[u][v]["travel_time"] for u, v in zip(path, path[1:]))
        assert cost_h == pytest.approx(dist_h[campus])


# ------------------------------------------------------------- scenario placement
@pytest.mark.parametrize("layout", ["spread", "clustered"])
def test_everyone_lives_at_least_1500_m_from_campus(layout):
    G = get_road_graph()
    sc = generate(G, 30, 60, seed=427, layout=layout)
    points = [d["home"] for d in sc["drivers"]] + [r["pickup"] for r in sc["riders"]]
    for lat, lon in points:
        assert haversine_m(lat, lon, *CAMPUS_LATLON) >= MIN_DIST_FROM_CAMPUS_M


def test_people_are_placed_on_intersections():
    """Every generated home / pickup is exactly a node of G, so snapping does not move it."""
    G = get_road_graph()
    sc = generate(G, 10, 20, seed=11, layout="spread")
    for lat, lon in [d["home"] for d in sc["drivers"]] + [r["pickup"] for r in sc["riders"]]:
        n = snap(G, lat, lon)
        assert (G.nodes[n]["lat"], G.nodes[n]["lon"]) == (lat, lon)


def test_generated_drivers_have_valid_seats_and_times():
    G = get_road_graph()
    sc = generate(G, 30, 60, seed=427, layout="spread")
    for d in sc["drivers"]:
        assert 1 <= d["seats"] <= 4
        assert "07:00" <= d["departAfter"] <= "08:30"
        assert "08:00" <= d["arriveBy"] <= "10:00"


# ------------------------------------------------------------- preset closures
def test_every_preset_closure_closes_roads_in_both_directions():
    """Each preset closes at least one edge, and for a two-way street it closes both directions."""
    G = get_road_graph()
    for preset in preset_closures():
        edges = {tuple(e) for e in preset["edges"]}
        assert edges, f"preset {preset['id']} closes nothing"
        for u, v in edges:
            assert G.has_edge(u, v)
            if G.has_edge(v, u):
                assert (v, u) in edges, f"preset {preset['id']} closes {u}->{v} but not {v}->{u}"
