"""FastAPI app: the JSON API plus the pre-built React front end.

Run:   uvicorn app.main:app      then open http://localhost:8000

The API is STATELESS: every request carries its scenario (or a scenario name) and
settings, so the same input always gives the same output. The road graph is loaded
once at startup and shared read-only; closures and rush hour are applied to a copy
for each request (graph_loader.apply_conditions).

Endpoints
  GET  /scenarios                 names of the saved scenarios
  GET  /scenarios/{name}          one scenario
  POST /scenarios                 generate one ({nDrivers, nRiders, seed, layout}) or validate a full one
  POST /match                     run one algorithm -> MatchResult
  POST /compare                   run all three algorithms on the same input
  GET  /graph/stats?scenario=     B's stats, nodes and edges (for the force graph) and a constricted set
  POST /graph/stats               same, for a scenario sent in the body
  GET  /closures                  3 preset road closures
  GET  /edge/nearest?lat=&lon=    nearest road segment (click-to-close on the map)
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Body, FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from .closures import preset_closures
from .constricted import find_constricted_set
from .graph_loader import get_road_graph, nearest_edge, node_latlon
from .models import GenerateParams, MatchRequest, MatchResult, Scenario
from .pipeline import list_scenarios, load_scenario, prepare, run_algorithm
from .scenario_gen import generate

FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Load the road graph once when the server starts."""
    G = get_road_graph()  # cached for the life of the process
    preset_closures()  # also cached
    print(f"RideLink: road graph loaded ({G.number_of_nodes()} nodes, {G.number_of_edges()} edges)")
    yield


app = FastAPI(title="RideLink API", version="1.0", lifespan=lifespan)


# ---------------------------------------------------------------- helpers
def _scenario_from(req: MatchRequest) -> Scenario:
    if req.scenario is not None:
        return req.scenario
    if req.scenarioName:
        try:
            return load_scenario(req.scenarioName)
        except FileNotFoundError:
            raise HTTPException(404, f"unknown scenario '{req.scenarioName}'")
    raise HTTPException(422, "give either 'scenario' or 'scenarioName'")


def _overrides(req: MatchRequest) -> dict:
    return {"rushHour": req.rushHour, "closedRoads": req.closedRoads, "maxDetourOverride": req.maxDetourOverride}


def _closed_coords(closed: list[list[int]]) -> list:
    G = get_road_graph()
    return [[node_latlon(G, u), node_latlon(G, v)] for u, v in closed if G.has_edge(u, v)]


def _with_closures(result: MatchResult, prep_settings: dict) -> MatchResult:
    result.closedRoadCoords = _closed_coords(prep_settings["closedRoads"])
    return result


# ---------------------------------------------------------------- scenarios
@app.get("/scenarios")
def get_scenarios() -> list[str]:
    return list_scenarios()


@app.get("/scenarios/{name}")
def get_scenario(name: str) -> Scenario:
    try:
        return load_scenario(name)
    except FileNotFoundError:
        raise HTTPException(404, f"unknown scenario '{name}'")


@app.post("/scenarios")
def post_scenario(body: dict = Body(...)) -> Scenario:
    """Either generator parameters or a full scenario. Nothing is saved."""
    try:
        if "drivers" in body:
            return Scenario.model_validate(body)
        params = GenerateParams.model_validate(body)
    except ValidationError as exc:
        raise RequestValidationError(exc.errors())  # -> 422 like any other bad request
    return Scenario.model_validate(
        generate(get_road_graph(), params.nDrivers, params.nRiders, params.seed, params.layout, params.name)
    )


# ---------------------------------------------------------------- matching
@app.post("/match")
def post_match(req: MatchRequest) -> MatchResult:
    sc = _scenario_from(req)
    try:
        prep = prepare(sc, req.rushHour, req.closedRoads, req.maxDetourOverride)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    return _with_closures(run_algorithm(prep, req.algorithm), prep.settings)


@app.post("/compare")
def post_compare(req: MatchRequest) -> dict[str, MatchResult]:
    sc = _scenario_from(req)
    try:
        prep = prepare(sc, req.rushHour, req.closedRoads, req.maxDetourOverride)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    return {alg: _with_closures(run_algorithm(prep, alg), prep.settings) for alg in ("greedy", "flow", "stable")}


# ---------------------------------------------------------------- compatibility graph
def _graph_payload(req: MatchRequest) -> dict:
    sc = _scenario_from(req)
    prep = prepare(sc, req.rushHour, req.closedRoads, req.maxDetourOverride)
    B = prep.B
    names = {d.id: d.name for d in sc.drivers} | {r.id: r.name for r in sc.riders}
    nodes = [
        {"id": n, "kind": data["kind"], "name": names[n], "seats": data.get("seats"), "degree": B.degree(n)}
        for n, data in B.nodes(data=True)
    ]
    edges = []
    for u, v, data in B.edges(data=True):
        d, r = (u, v) if B.nodes[u]["kind"] == "driver" else (v, u)
        edges.append({"source": d, "target": r, "detourMin": round(data["detour_s"] / 60, 2)})
    stats = dict(prep.bstats)
    return {
        "scenario": sc.name,
        "stats": stats,
        "nodes": nodes,
        "edges": edges,
        "constricted": find_constricted_set(B, sc.drivers),
    }


@app.get("/graph/stats")
def get_graph_stats(
    scenario: str = Query(..., description="scenario name"),
    rushHour: bool = False,
    maxDetourOverride: float | None = Query(None, ge=0, le=60),
) -> dict:
    return _graph_payload(MatchRequest(scenarioName=scenario, rushHour=rushHour, maxDetourOverride=maxDetourOverride))


@app.post("/graph/stats")
def post_graph_stats(req: MatchRequest) -> dict:
    return _graph_payload(req)


# ---------------------------------------------------------------- roads
@app.get("/closures")
def get_closures() -> list[dict]:
    return preset_closures()


@app.get("/edge/nearest")
def get_nearest_edge(lat: float, lon: float) -> dict:
    return nearest_edge(get_road_graph(), lat, lon)


@app.get("/health")
def health() -> dict:
    G = get_road_graph()
    return {"ok": True, "nodes": G.number_of_nodes(), "edges": G.number_of_edges()}


# ---------------------------------------------------------------- front end
# Mounted LAST so it never shadows the API routes above.
if FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
