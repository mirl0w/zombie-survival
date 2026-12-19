"""Mission Setup screen (owner: Member 3).

Survivors are GENERATED: arrival, burst and priority are random, never typed.
Pick how many, choose an algorithm, then press RUN.

  state.survivors   <- list of {"id","at","bt","priority"}
  state.algorithm   <- one of core.data_contract.ALGORITHMS
  state.quantum     <- Round Robin time quantum (1..5)
  state.results / state.reports / state.best  <- filled from core.metrics.run_all
  state.next_screen <- "SIM"
"""
import random

import pygame

from ui.app import Screen, W, H
from core.datasets import SAMPLE_PROCESSES, get_sample_processes
from core.data_contract import ALGORITHMS, LABELS, MIN_QUANTUM, MAX_QUANTUM
from core.metrics import run_all

MIN_SURVIVORS = 1
MAX_SURVIVORS = 10
DEFAULT_COUNT = 5

AT_MAX = 10          # arrival times are generated in 0..AT_MAX
BT_MAX = 8           # burst times are generated in 1..BT_MAX
PRIORITY_MAX = 4     # priorities are generated in 1..PRIORITY_MAX (1 = most urgent)

BG = (25, 30, 50)
PANEL = (34, 40, 66)
TEXT = (230, 230, 235)
MUTED = (150, 155, 175)
ACCENT = (200, 40, 40)
BTN = (60, 70, 110)
BTN_HOVER = (80, 92, 140)
BTN_ON = (46, 140, 90)
ERROR = (255, 110, 110)


def generate_survivors(n, rng=random):
    """n random survivors. Arrival, burst and priority are generated, never typed.
    Sorted by arrival and named P1..Pn in that order; the first one arrives at 0."""
    rows = [(rng.randint(0, AT_MAX), rng.randint(1, BT_MAX), rng.randint(1, PRIORITY_MAX))
            for _ in range(n)]
    rows.sort(key=lambda r: r[0])
    first = rows[0][0] if rows else 0
    return [{"id": "P%d" % (i + 1), "at": at - first, "bt": bt, "priority": pr}
            for i, (at, bt, pr) in enumerate(rows)]


def next_id(existing_ids):
    n = 1
    while "P%d" % n in existing_ids:
        n += 1
    return "P%d" % n


class MissionSetupScreen(Screen):
    def on_enter(self):
        pygame.font.init()
        self.font = pygame.font.SysFont(None, 26)
        self.small = pygame.font.SysFont(None, 21)
        self.big = pygame.font.SysFont(None, 52)

        self.survivors = [dict(s) for s in self.state.survivors]
        self.algorithm = self.state.algorithm if self.state.algorithm in ALGORITHMS else ALGORITHMS[0]
        self.quantum = min(max(self.state.quantum, MIN_QUANTUM), MAX_QUANTUM)
        self.count = min(max(len(self.survivors), MIN_SURVIVORS), MAX_SURVIVORS) if self.survivors else DEFAULT_COUNT
        self.error = ""

        self.btn_minus = pygame.Rect(240, 134, 44, 44)
        self.btn_plus = pygame.Rect(366, 134, 44, 44)
        self.btn_generate = pygame.Rect(30, 200, 380, 52)
        self.btn_add_one = pygame.Rect(30, 266, 380, 40)
        self.sample_rects = {name: pygame.Rect(30, 440 + i * 40, 380, 34)
                             for i, name in enumerate(SAMPLE_PROCESSES)}
        # algorithms: 3 buttons per row
        self.algo_rects = {a: pygame.Rect(470 + (i % 3) * 232, 98 + (i // 3) * 44, 222, 38)
                           for i, a in enumerate(ALGORITHMS)}
        self.q_minus = pygame.Rect(760, 186, 34, 34)
        self.q_plus = pygame.Rect(840, 186, 34, 34)
        self.table_x = 470
        self.table_y = 238
        self.row_h = 36
        self.btn_run = pygame.Rect(470, 650, 300, 50)
        self.btn_clear_all = pygame.Rect(790, 650, 200, 50)

    # ------------------------------------------------------------ helpers
    def _delete_rect(self, i):
        y = self.table_y + 34 + i * self.row_h
        return pygame.Rect(self.table_x + 560, y + 3, 90, self.row_h - 6)

    def _generate(self):
        self.survivors = generate_survivors(self.count)
        self.error = ""

    def _add_one(self):
        if len(self.survivors) >= MAX_SURVIVORS:
            self.error = "You can have at most %d survivors." % MAX_SURVIVORS
            return
        ids = [s["id"] for s in self.survivors]
        last_at = max([s["at"] for s in self.survivors], default=0)
        self.survivors.append({"id": next_id(ids),
                               "at": random.randint(0, max(AT_MAX, last_at)),
                               "bt": random.randint(1, BT_MAX),
                               "priority": random.randint(1, PRIORITY_MAX)})
        self.error = ""

    def _run(self):
        if not self.survivors:
            self.error = "Generate some survivors first (or load a sample wave)."
            return
        self.state.survivors = [dict(s) for s in self.survivors]
        self.state.algorithm = self.algorithm
        self.state.quantum = self.quantum
        self.state.results, self.state.reports, self.state.best = run_all(self.state.survivors, self.quantum)
        self.state.next_screen = "SIM"

    # ------------------------------------------------------------ events
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.btn_minus.collidepoint(pos):
                self.count = max(MIN_SURVIVORS, self.count - 1)
            elif self.btn_plus.collidepoint(pos):
                self.count = min(MAX_SURVIVORS, self.count + 1)
            elif self.q_minus.collidepoint(pos):
                self.quantum = max(MIN_QUANTUM, self.quantum - 1)
            elif self.q_plus.collidepoint(pos):
                self.quantum = min(MAX_QUANTUM, self.quantum + 1)
            elif self.btn_generate.collidepoint(pos):
                self._generate()
            elif self.btn_add_one.collidepoint(pos):
                self._add_one()
            elif self.btn_run.collidepoint(pos):
                self._run()
            elif self.btn_clear_all.collidepoint(pos):
                self.survivors = []
                self.error = ""
            for name, r in self.sample_rects.items():
                if r.collidepoint(pos):
                    self.survivors = get_sample_processes(name)
                    self.error = ""
            for a, r in self.algo_rects.items():
                if r.collidepoint(pos):
                    self.algorithm = a
            for i in range(len(self.survivors)):
                if self._delete_rect(i).collidepoint(pos):
                    self.survivors.pop(i)
                    self.error = ""
                    break

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._generate()
            elif event.key in (pygame.K_UP, pygame.K_RIGHT, pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
                self.count = min(MAX_SURVIVORS, self.count + 1)
            elif event.key in (pygame.K_DOWN, pygame.K_LEFT, pygame.K_MINUS, pygame.K_KP_MINUS):
                self.count = max(MIN_SURVIVORS, self.count - 1)

    # ------------------------------------------------------------ drawing
    def _text(self, surface, s, font, color, pos):
        surface.blit(font.render(s, True, color), pos)

    def _button(self, surface, rect, label, on=False, color=None, font=None):
        hover = rect.collidepoint(pygame.mouse.get_pos())
        c = BTN_ON if on else (color or (BTN_HOVER if hover else BTN))
        pygame.draw.rect(surface, c, rect, border_radius=6)
        img = (font or self.font).render(label, True, TEXT)
        surface.blit(img, img.get_rect(center=rect.center))

    def draw(self, surface):
        surface.fill(BG)
        self._text(surface, "MISSION SETUP", self.big, ACCENT, (30, 24))
        self._text(surface, "Arrival, burst and priority are generated.",
                   self.small, MUTED, (30, 76))

        # left: generator panel
        pygame.draw.rect(surface, PANEL, (20, 96, 400, 222), border_radius=8)
        self._text(surface, "How many survivors?", self.font, TEXT, (30, 108))
        self._button(surface, self.btn_minus, "-", font=self.big)
        self._button(surface, self.btn_plus, "+", font=self.big)
        num = self.big.render(str(self.count), True, TEXT)
        surface.blit(num, num.get_rect(center=((self.btn_minus.right + self.btn_plus.left) // 2,
                                                self.btn_minus.centery)))
        self._button(surface, self.btn_generate, "GENERATE SURVIVORS", color=ACCENT)
        self._button(surface, self.btn_add_one, "Add 1 more survivor")
        self._text(surface, "Press Enter to generate again.", self.small, MUTED, (30, 326))

        if self.error:
            words, line, y = self.error.split(), "", 352
            for w in words:
                if self.small.size(line + " " + w)[0] > 390:
                    self._text(surface, line, self.small, ERROR, (30, y))
                    line, y = w, y + 20
                else:
                    line = (line + " " + w).strip()
            self._text(surface, line, self.small, ERROR, (30, y))

        # samples
        self._text(surface, "Or load a ready-made wave:", self.font, TEXT, (30, 410))
        for name, r in self.sample_rects.items():
            self._button(surface, r, name)

        # right: algorithm + table
        self._text(surface, "Algorithm", self.small, MUTED, (470, 78))
        for a, r in self.algo_rects.items():
            self._button(surface, r, LABELS[a], on=(a == self.algorithm))
        rr_on = self.algorithm == "RR"
        qcol = TEXT if rr_on else (95, 100, 120)
        self._text(surface, "Round Robin time quantum", self.font, qcol, (470, 194))
        self._button(surface, self.q_minus, "-", color=None if rr_on else (45, 52, 80))
        self._button(surface, self.q_plus, "+", color=None if rr_on else (45, 52, 80))
        qn = self.font.render(str(self.quantum), True, qcol)
        surface.blit(qn, qn.get_rect(center=((self.q_minus.right + self.q_plus.left) // 2, self.q_minus.centery)))

        x0, y0 = self.table_x, self.table_y
        pygame.draw.rect(surface, PANEL, (x0 - 10, y0 - 6, 690, 34 + self.row_h * MAX_SURVIVORS + 10),
                         border_radius=8)
        for label, dx in (("ID", 0), ("Arrival", 110), ("Burst", 220), ("Priority", 330)):
            self._text(surface, label, self.small, MUTED, (x0 + dx + 8, y0 + 4))
        self._text(surface, "Survivors: %d / %d" % (len(self.survivors), MAX_SURVIVORS),
                   self.small, MUTED, (x0 + 460, y0 + 4))
        for i, s in enumerate(self.survivors):
            y = y0 + 34 + i * self.row_h
            for val, dx in ((s["id"], 0), (s["at"], 110), (s["bt"], 220), (s["priority"], 330)):
                self._text(surface, str(val), self.font, TEXT, (x0 + dx + 8, y + 8))
            self._button(surface, self._delete_rect(i), "Remove", color=(120, 50, 55))
        if not self.survivors:
            self._text(surface, "No survivors yet. Press GENERATE SURVIVORS.", self.font, MUTED,
                       (x0 + 8, y0 + 50))

        self._button(surface, self.btn_run, "RUN MISSION", color=ACCENT)
        self._button(surface, self.btn_clear_all, "Clear All")


# ---------------------------------------------------------------- self-tests
# Run with:  python -m ui.mission_setup
def test_generate_ranges_and_shape():
    for n in range(1, MAX_SURVIVORS + 1):
        for seed in range(30):
            rows = generate_survivors(n, random.Random(seed))
            assert len(rows) == n
            assert [r["id"] for r in rows] == ["P%d" % (i + 1) for i in range(n)]
            assert rows[0]["at"] == 0                              # simulation starts at once
            assert [r["at"] for r in rows] == sorted(r["at"] for r in rows)
            for r in rows:
                assert set(r) == {"id", "at", "bt", "priority"}
                assert 0 <= r["at"] <= AT_MAX
                assert 1 <= r["bt"] <= BT_MAX
                assert 1 <= r["priority"] <= PRIORITY_MAX


def test_generate_is_random_and_seedable():
    a = generate_survivors(8, random.Random(1))
    assert a == generate_survivors(8, random.Random(1))
    assert any(a != generate_survivors(8, random.Random(s)) for s in range(2, 10))


def test_next_id_fills_gaps():
    assert next_id([]) == "P1"
    assert next_id(["P1", "P2"]) == "P3"
    assert next_id(["P2"]) == "P1"


def test_generated_survivors_schedule_with_every_algorithm():
    for seed in range(20):
        survivors = generate_survivors(random.Random(seed).randint(1, MAX_SURVIVORS), random.Random(seed))
        timelines, metrics, best = run_all(survivors)
        for alg in ALGORITHMS:
            ran = {}
            for b in timelines[alg]:
                if b["id"] != "IDLE":
                    ran[b["id"]] = ran.get(b["id"], 0) + b["end"] - b["start"]
            assert ran == {s["id"]: s["bt"] for s in survivors}, (seed, alg)
        assert best["avg_wt"] and best["avg_tat"]


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for _t in tests:
        _t()
    print("All %d tests passed!" % len(tests))