"""The README's three algorithm explainers, 1280x720, each a seamless loop.

    manim render scenes.py ShortestPaths GreedyVsFlow StableMatching

They are shown about 290 px wide, so nodes and type are large and every scene has one line of text.
All three end on the frame they start on: the graph at rest.
"""

from __future__ import annotations

from pathlib import Path

import manimpango
from manim import (DOWN, LEFT, ORIGIN, RIGHT, UP, AnimationGroup, ArcBetweenPoints, Circle, Create, Dot, FadeIn,
                   FadeOut, Line, MoveAlongPath, Rectangle, Scene, Text, Uncreate, VGroup, VMobject, config, rate_functions)

FONTS = Path(__file__).resolve().parent.parent / "fonts"
for face in ("Inter-Regular.ttf", "Inter-SemiBold.ttf"):
    manimpango.register_font(str(FONTS / face))

BG, SURFACE, LINE, TEXT, MUTED = "#0A0A0B", "#111113", "#3A3A41", "#EDEDED", "#8B8B93"
AMBER, GREEDY, FLOW, RED = "#F5B83D", "#F97316", "#10B981", "#EF4444"
OUT, MOVE = rate_functions.ease_out_expo, rate_functions.ease_in_out_quart      # expo.out, power3.inOut

config.pixel_width, config.pixel_height, config.frame_rate = 1280, 720, 60
config.frame_height, config.frame_width = 8, 8 * 16 / 9
config.background_color = BG
PX = 8 / 720                                                                    # one pixel, in scene units


def text(s: str, px: float, color=TEXT, bold=False, tracking=-0.01) -> Text:
    """Inter at an exact pixel size. Set large and scaled down, which keeps the letter spacing even."""
    weight = "SEMIBOLD" if bold else "NORMAL"
    kw = dict(font="Inter", weight=weight, font_size=144, disable_ligatures=True)
    cap = Text("H", **kw).height                                                # Inter's capitals are 0.727 em
    t = Text(s, color=color, **kw).scale(px * 0.727 * PX / cap)
    for i, glyph in enumerate(t):
        glyph.shift(RIGHT * i * tracking * px * PX)
    return t.move_to(ORIGIN)


def status(s: str, px=44, color=MUTED, bold=False, y=-3.2) -> Text:
    """The scene's line of text, set on a baseline so it never bobs when the words change."""
    t = text(s, px, color, bold)
    return t.shift(UP * (y - t[0].get_bottom()[1])).set_z_index(5)


def node(label: str, at, r=0.56, px=46) -> VGroup:
    ring = Circle(r, color=LINE, stroke_width=5, fill_color=SURFACE, fill_opacity=1).move_to(at)
    return VGroup(ring, text(label, px, bold=True).move_to(at)).set_z_index(4)


def lit(n: VGroup, color: str, ink=BG):
    """Fill a node: the one way this set says 'done'."""
    a = n.animate(rate_func=OUT, run_time=0.6)
    return AnimationGroup(a.become(VGroup(n[0].copy().set_fill(color, 1).set_stroke(color),
                                          *[x.copy().set_color(ink) for x in n[1:]])))


def edge(a, b, ra: float, rb: float, color=LINE, width=5, z=0) -> Line:
    a, b = a.get_center(), b.get_center()
    u = (b - a) / ((b - a) ** 2).sum() ** 0.5
    return Line(a + u * ra, b - u * rb, color=color, stroke_width=width).set_z_index(z)


def weight(s: str, on: Line, at=0.5, px=34) -> VGroup:
    t = text(s, px, MUTED)
    plate = Circle(max(t.width, t.height) / 2 + 0.16, color=BG, fill_opacity=1, stroke_width=0)
    return VGroup(plate, t).move_to(on.point_from_proportion(at)).set_z_index(3)


class Loop(Scene):
    """A scene that remembers its first frame and returns to it."""

    def setup(self) -> None:
        self.add(Rectangle(width=15, height=9, fill_color=BG, fill_opacity=1, stroke_width=0).set_z_index(-9))

    def hold(self, line: Text, *mobs) -> None:
        self.rest, self.line = VGroup(*mobs), line
        self.first = self.rest.copy()
        self.add(*mobs, line)
        self.wait(0.4)

    def drop_line(self) -> None:
        self.play(FadeOut(self.line), run_time=0.2, rate_func=OUT)

    def loop(self, extra) -> None:
        self.play(*[FadeOut(m) for m in extra], self.rest.animate.become(self.first), run_time=0.45, rate_func=MOVE)
        self.play(FadeIn(self.line), run_time=0.35, rate_func=OUT)
        self.wait(0.1)


class ShortestPaths(Loop):
    """Dijkstra from d, then the detour formula, one term at a time."""

    def construct(self):
        big, small = 0.56, 0.24
        at = dict(d=(-5.3, 1.0), a=(-1.9, 2.9), r=(-1.7, -0.55), b=(1.9, 2.7), e=(2.1, -0.75), C=(5.3, 1.0))
        size = {k: big if k in "drC" else small for k in at}
        N = {k: node(k, (*p, 0)) if size[k] == big else VGroup(
            Circle(small, color=LINE, stroke_width=5, fill_color=SURFACE, fill_opacity=1).move_to((*p, 0))).set_z_index(4)
            for k, p in at.items()}
        W = {"da": 3, "ab": 2, "bC": 2, "dr": 4, "re": 4, "eC": 1, "ar": 2, "be": 3}
        E = {k: edge(N[k[0]], N[k[1]], size[k[0]], size[k[1]]) for k in W}
        labels = VGroup(*[weight(str(w), E[k]) for k, w in W.items()])
        self.hold(status("Dijkstra settles the nearest node first"), *E.values(), labels, *N.values())

        # Settle in order of distance: d 0, a 3, r 4, b 5, C 7. Node e is seen but never needed.
        seen = {"d"}
        for k, via, frontier in (("d", None, "ar"), ("a", "da", "b"), ("r", "dr", "e"), ("b", "ab", "C"), ("C", "bC", "")):
            moves = [lit(N[k], AMBER)]
            if via:
                moves.insert(0, E[via].animate(run_time=0.45, rate_func=OUT).set_color(AMBER).set_stroke(width=7))
            moves += [N[f][0].animate(run_time=0.45, rate_func=OUT).set_stroke(AMBER) for f in frontier if f not in seen]
            seen |= set(frontier)
            self.play(*moves, run_time=0.5)

        # The shortest path stays, the rest of the tree steps back.
        self.play(E["dr"].animate.set_color(LINE).set_stroke(width=5), E["ab"].animate.set_stroke(width=11),
                  E["da"].animate.set_stroke(width=11), E["bC"].animate.set_stroke(width=11),
                  N["e"][0].animate.set_stroke(LINE), run_time=0.6, rate_func=OUT)
        self.wait(0.15)

        # detour = t(d, r) + t(r, C) − t(d, C)
        formula, values = "detour = t(d, r) + t(r, C) − t(d, C)", "4 + 5 − 7 = 2 min"
        top, low = status(formula, 50, TEXT, y=-2.5), status(values, 50, TEXT, bold=True, y=-3.35)
        parts = [top[:8], top[8:17], top[17:27], top[27:]]
        sums = [low[:1], low[1:5], low[5:9], low[9:].set_color(AMBER)]

        def path(keys):
            return [E[k].animate.set_color(AMBER if k in keys else LINE).set_stroke(width=11 if k in keys else 5) for k in W]

        self.drop_line()
        for i, keys in enumerate((["dr"], ["re", "eC"], ["da", "ab", "bC"])):
            on = {"dr": "dr", "re": "rC", "da": "dC"}[keys[0]]
            nodes = []
            for k in "drC":
                fill = k in on
                target = VGroup(N[k][0].copy().set_fill(AMBER if fill else SURFACE, 1).set_stroke(AMBER if fill else LINE),
                                N[k][1].copy().set_color(BG if fill else TEXT))
                nodes.append(N[k].animate.become(target))
            for k in "abe":
                fill = any(k in x for x in keys)
                nodes.append(N[k][0].animate.set_fill(AMBER if fill else SURFACE, 1).set_stroke(AMBER if fill else LINE))
            self.play(*path(keys), *nodes, *([FadeIn(parts[0], shift=UP * 0.13)] if i == 0 else []),
                      FadeIn(parts[i + 1], shift=UP * 0.13), FadeIn(sums[i], shift=UP * 0.13), run_time=0.6, rate_func=OUT)
            self.wait(0.35)
        self.play(FadeIn(sums[3], shift=UP * 0.13), run_time=0.6, rate_func=OUT)
        self.wait(1.4)
        self.loop([*parts, *sums])


class GreedyVsFlow(Loop):
    """The real greedy_trap scenario: detours in minutes from docs/greedy_trap_walkthrough.md."""

    def construct(self):
        r, y1, y2 = 0.62, 1.55, -1.25
        D1, D2 = node("D1", LEFT * 2.5 + UP * y1, r), node("D2", LEFT * 2.5 + UP * y2, r)
        A, B = node("A", RIGHT * 2.5 + UP * y1, r), node("B", RIGHT * 2.5 + UP * y2, r)
        e1a, e1b, e2a = edge(D1, A, r, r), edge(D1, B, r, r), edge(D2, A, r, r)
        w = VGroup(weight("0.0", e1a), weight("2.9", e1b, 0.74), weight("2.2", e2a, 0.26))
        heads = VGroup(text("Drivers", 34, MUTED).move_to(LEFT * 2.5 + UP * 2.95),
                       text("Riders", 34, MUTED).move_to(RIGHT * 2.5 + UP * 2.95))
        self.hold(status("Two drivers, one seat each"), e1a, e1b, e2a, w, D1, D2, A, B, heads)

        def verdict(name, color, count):
            a, b = status(name, 50, color, bold=True), status(count, 50, TEXT)
            b.next_to(a, RIGHT, buff=0.34, coor_mask=[1, 0, 0])
            return VGroup(a, b).set_x(0)

        # Greedy takes the cheapest edge. D1's only seat is gone, and nobody else can reach B in time.
        one = verdict("Greedy", GREEDY, "1 of 2 riders")
        take = edge(D1, A, r, r, GREEDY, 12, z=1)
        self.drop_line()
        self.play(FadeIn(one[0], shift=UP * 0.13, rate_func=OUT), Create(take, rate_func=MOVE),
                  w[0][1].animate(rate_func=OUT).set_color(TEXT), run_time=0.7)
        self.play(lit(D1, GREEDY), lit(A, GREEDY), run_time=0.45)
        self.play(e1b.animate.set_stroke(opacity=0.35), e2a.animate.set_stroke(opacity=0.35), lit(B, RED, TEXT),
                  FadeIn(one[1], shift=UP * 0.13), run_time=0.6, rate_func=OUT)
        self.wait(1.0)

        # The same graph as a flow network.
        s, t = node("s", LEFT * 5.9 + UP * 0.15, 0.42, 38), node("t", RIGHT * 5.9 + UP * 0.15, 0.42, 38)
        s1, s2 = edge(s, D1, 0.42, r), edge(s, D2, 0.42, r)
        at, bt = edge(A, t, r, 0.42), edge(B, t, r, 0.42)
        net = VGroup(s1, s2, at, bt, s, t)
        two = verdict("Min-cost flow", FLOW, "2 of 2 riders")
        plain = [n.animate.become(node(k, n.get_center(), r)) for n, k in ((D1, "D1"), (A, "A"), (B, "B"))]
        self.play(FadeOut(take), FadeOut(one), *plain, e1b.animate.set_stroke(opacity=1), e2a.animate.set_stroke(opacity=1),
                  w[0][1].animate.set_color(MUTED), FadeIn(net), run_time=0.6, rate_func=OUT)
        self.play(FadeIn(two[0], shift=UP * 0.13), run_time=0.35, rate_func=OUT)

        # One unit of flow per rider, along the min-cost maximum flow: D2 takes A, D1 takes B.
        used = []
        for hops, stops in (((s2, e2a, at), (D2, A)), ((s1, e1b, bt), (D1, B))):
            unit = Dot(hops[0].get_start(), 0.17, color=FLOW).set_z_index(3)
            glow = Dot(hops[0].get_start(), 0.34, color=FLOW, fill_opacity=0.25).set_z_index(3)
            for h, stop in zip(hops, (*stops, None)):
                trail = h.copy().set_color(FLOW).set_stroke(width=12, opacity=1).set_z_index(1)
                used.append(trail)
                self.add(glow, unit)
                self.play(Create(trail), MoveAlongPath(unit, h), MoveAlongPath(glow, h),
                          run_time=0.4, rate_func=rate_functions.ease_in_out_sine)
                if stop:
                    self.remove(unit, glow)
                    self.play(lit(stop, FLOW), run_time=0.12)
            self.remove(unit, glow)
        self.play(FadeIn(two[1], shift=UP * 0.13), lit(s, FLOW), lit(t, FLOW), run_time=0.5, rate_func=OUT)
        self.wait(1.3)
        self.loop([*used, net, two])


class StableMatching(Loop):
    """Gale-Shapley with three riders and three drivers (one seat each), the app's proposing side."""

    RIDERS = {"R1": "D1 D2 D3", "R2": "D1 D3 D2", "R3": "D2 D3 D1"}
    DRIVERS = {"D1": "R2 R1 R3", "D2": "R1 R3 R2", "D3": "R3 R1 R2"}

    def construct(self):
        r, ys = 0.6, (2.55, 0.65, -1.25)
        N, prefs = {}, VGroup()
        for side, people in ((LEFT, self.RIDERS), (RIGHT, self.DRIVERS)):
            for y, (k, order) in zip(ys, people.items()):
                N[k] = node(k, side * 2.9 + UP * y, r)
                prefs.add(text(order.replace(" ", "  "), 32, MUTED).next_to(N[k], side, buff=0.35))
        self.hold(status("Riders propose, drivers keep the best"), *N.values(), prefs)

        held: dict[str, tuple[str, VMobject]] = {}
        rank = {d: order.split() for d, order in self.DRIVERS.items()}
        for rider, driver in self.proposals():
            a, b = N[rider].get_center(), N[driver].get_center()
            full = ArcBetweenPoints(a, b, angle=0.75 if a[1] < b[1] - 0.1 else -0.75, color=AMBER, stroke_width=9)
            n = full.get_length()
            arc = full.copy().pointwise_become_partial(full, (r + 0.05) / n, 1 - (r + 0.05) / n)
            unit = Dot(arc.get_start(), 0.17, color=AMBER).set_z_index(3)
            self.play(Create(arc), MoveAlongPath(unit, arc.copy()),
                      N[rider][0].animate(rate_func=OUT).set_stroke(AMBER), run_time=0.6, rate_func=MOVE)
            self.remove(unit)
            rival = held.get(driver)
            keeps = not rival or rank[driver].index(rider) < rank[driver].index(rival[0])
            if keeps:
                held[driver] = (rider, arc)
                moves = [] if rival else [N[driver][0].animate.set_stroke(AMBER)]
                out = rival
            else:
                moves, out = [], (rider, arc)
            if out:
                loser, path = out
                self.play(path.animate.set_color(RED), N[loser][0].animate.set_stroke(RED), *moves, run_time=0.25, rate_func=OUT)
                # Turned down: the offer goes back the way it came.
                self.play(Uncreate(path, rate_func=MOVE), N[loser][0].animate(rate_func=OUT).set_stroke(LINE), run_time=0.4)
            elif moves:
                self.play(*moves, run_time=0.2, rate_func=OUT)

        done = status("0 blocking pairs", 50, TEXT, bold=True)
        done[0].set_color(AMBER)
        self.drop_line()
        self.play(*[lit(n, AMBER) for n in N.values()], FadeIn(done, shift=UP * 0.13, rate_func=OUT), run_time=0.7)
        self.wait(1.6)
        self.loop([done, *[arc for _, arc in held.values()]])

    def proposals(self):
        """Run the algorithm for real, so the picture cannot disagree with it."""
        wants = {k: v.split() for k, v in self.RIDERS.items()}
        rank = {k: v.split() for k, v in self.DRIVERS.items()}
        free, held, nxt = list(wants), {}, dict.fromkeys(wants, 0)
        while free:
            rider = free.pop(0)
            driver = wants[rider][nxt[rider]]
            nxt[rider] += 1
            yield rider, driver
            rival = held.get(driver)
            if rival and rank[driver].index(rival) < rank[driver].index(rider):
                free.insert(0, rider)
            else:
                held[driver] = rider
                if rival:
                    free.insert(0, rival)
        mate = {r: d for d, r in held.items()}
        blocking = [(r, d) for r in wants for d in wants[r][:wants[r].index(mate[r])]
                    if rank[d].index(r) < rank[d].index(held[d])]
        assert not blocking
