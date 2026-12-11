"""Data shapes shared by the API, the pipeline and the scripts (Pydantic models).

Times of day are written as "HH:MM" strings in JSON (easy to read and edit) and
converted to seconds after midnight inside the pipeline with `hhmm_to_s`.
Locations are [lat, lon] pairs.
"""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

CAMPUS_LATLON = [33.7838, -118.1141]  # CSULB

Algorithm = Literal["greedy", "flow", "stable"]
UnmatchedReason = Literal["no_compatible_driver", "seats_taken", "no_feasible_route"]


def hhmm_to_s(t: str) -> int:
    """'07:45' -> 27900 seconds after midnight."""
    h, m = t.split(":")
    return int(h) * 3600 + int(m) * 60


def s_to_hhmm(s: float) -> str:
    """27900 -> '07:45' (rounded down to the minute)."""
    s = int(s)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}"


def _check_hhmm(v: str) -> str:
    try:
        h, m = v.split(":")
        assert 0 <= int(h) < 24 and 0 <= int(m) < 60
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"time must be 'HH:MM', got {v!r}") from exc
    return v


class Driver(BaseModel):
    id: str
    name: str
    home: list[float] = Field(min_length=2, max_length=2)  # [lat, lon]
    seats: int = Field(ge=1, le=4)  # at most 4, so routing can try every pickup order
    departAfter: str
    arriveBy: str
    maxDetourMin: float = Field(default=10, ge=0)

    _v1 = field_validator("departAfter", "arriveBy")(_check_hhmm)


class Rider(BaseModel):
    id: str
    name: str
    pickup: list[float] = Field(min_length=2, max_length=2)  # [lat, lon]
    arriveBy: str

    _v1 = field_validator("arriveBy")(_check_hhmm)


class Scenario(BaseModel):
    name: str
    destination: list[float] = Field(default_factory=lambda: list(CAMPUS_LATLON))
    drivers: list[Driver]
    riders: list[Rider]
    closedRoads: list[list[int]] = Field(default_factory=list)  # [[u, v], ...] OSM node ids


class GenerateParams(BaseModel):
    """Body for POST /scenarios when asking the server to generate a scenario."""

    nDrivers: int = Field(ge=1, le=200)
    nRiders: int = Field(ge=1, le=400)
    seed: int = 0
    layout: Literal["spread", "clustered"] = "spread"
    name: Optional[str] = None


class MatchRequest(BaseModel):
    """Body for POST /match and POST /compare. Give either a scenario or a scenarioName."""

    scenario: Optional[Scenario] = None
    scenarioName: Optional[str] = None
    algorithm: Algorithm = "flow"
    maxDetourOverride: Optional[float] = Field(default=None, ge=0, le=60)
    rushHour: bool = False
    closedRoads: list[list[int]] = Field(default_factory=list)


class UnmatchedRider(BaseModel):
    riderId: str
    reason: UnmatchedReason


class Route(BaseModel):
    driverId: str
    riderOrder: list[str]  # pickup order
    polyline: list[list[float]]  # [[lat, lon], ...] home -> pickups -> campus
    travelTimeMin: float
    soloTimeMin: float  # driver alone, home -> campus
    detourMin: float  # travelTimeMin - soloTimeMin
    miles: float
    departAt: str
    arriveAt: str


class CostShareRow(BaseModel):
    driverId: str
    personId: str
    role: Literal["driver", "rider"]
    soloMiles: float
    paysUsd: float
    soloCostUsd: float  # what this person would pay driving alone
    savesMoney: bool


class MatchResult(BaseModel):
    scenario: str
    algorithm: Algorithm
    assignments: dict[str, list[str]]  # driverId -> riderIds (final, after route repair)
    routes: list[Route]
    unmatched: list[UnmatchedRider]
    metrics: dict
    costSharing: list[CostShareRow]
    blockingPairs: list[list[str]]  # [[driverId, riderId], ...] on the final matching
    removedEdges: list[list[str]] = Field(default_factory=list)  # B edges deleted by route repair
    closedRoadCoords: list[list[list[float]]] = Field(default_factory=list)  # for drawing closures
