"""Results screen (owner: Member 5).

Reads (all produced by core.metrics.run_all and stored by the Setup screen):
    state.survivors            list of {"id","at","bt","priority"}
    state.algorithm            algorithm that was just simulated
    state.results[alg]         timeline (Gantt blocks)
    state.reports[alg]         {"rows": [...], "avg_wt", "avg_tat"}
    state.best                 {"avg_wt": [...], "avg_tat": [...]}

Shows: per-survivor table, final Gantt chart, algorithm comparison with the best highlighted,
and "Switch Algorithm on Same Data" buttons (same survivors, other algorithm -> Simulation).

Try it on its own (no other screens needed), from the repo root:
    python -m ui.results            # SRTF on the proposal example
    python -m ui.results SJF
"""
import sys
import pygame

from ui.app import Screen, W, H
from ui import results_data as rd
from core.data_contract import LABELS
from ui import replay
from ui.simulation import BG, PANEL, TEXT, DIM, RED, PALETTE

GREEN = (46, 140, 80)
HEADER_BG = (40, 52, 66)
BLUE = (50, 110, 190)


class ResultsScreen(Screen):
    def on_enter(self):
        pygame.font.init()
        self.font = pygame.font.SysFont(None, 24)
        self.small = pygame.font.SysFont(None, 20)
        self.big = pygame.font.SysFont(None, 42)

        self.survivors = list(self.state.survivors)
        self.algorithm = self.state.algorithm
        self.report = self.state.reports.get(self.algorithm)
        self.timeline = self.state.results.get(self.algorithm, [])
        self.colors = {s["id"]: PALETTE[i % len(PALETTE)] for i, s in enumerate(self.survivors)}

        self.buttons = {}
        for i, name in enumerate(rd.ALGORITHMS):             # 2-column grid under the comparison table
            self.buttons["algo_" + name] = pygame.Rect(740 + (i % 2) * 222, 316 + (i // 2) * 34, 210, 30)
        y = H - 58
        self.buttons["replay"] = pygame.Rect(20, y, 190, 40)
        self.buttons["setup"] = pygame.Rect(W - 190, y, 170, 40)

    # ------------------------------------------------------------ events
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in self.buttons.items():
                if rect.collidepoint(event.pos):
                    if name.startswith("algo_"):
                        self.state.algorithm = name[5:]       # same survivors, other algorithm
                        self.state.next_screen = "SIM"
                    elif name == "replay":
                        self.state.next_screen = "SIM"
                    elif name == "setup":
                        self.state.next_screen = "SETUP"

    # ------------------------------------------------------------ helpers
    def text(self, surface, s, font, color, pos, center=False):
        img = font.render(str(s), True, color)
        rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
        surface.blit(img, rect)

    def draw_table(self, surface, x, y, widths, header, rows, row_h=26,
                   cell_colors=None, outline_row=None, last_row_special=False):
        """Simple grid. cell_colors = {(row_index, col_index): background colour}."""
        cell_colors = cell_colors or {}
        total_w = sum(widths)
        pygame.draw.rect(surface, HEADER_BG, (x, y, total_w, row_h))
        cx = x
        for w, h in zip(widths, header):
            self.text(surface, h, self.font, TEXT, (cx + w / 2, y + row_h / 2), center=True)
            cx += w
        for r, row in enumerate(rows):
            ry = y + row_h * (r + 1)
            special = last_row_special and r == len(rows) - 1
            pygame.draw.rect(surface, HEADER_BG if special else PANEL, (x, ry, total_w, row_h))
            cx = x
            for c, (w, cell) in enumerate(zip(widths, row)):
                if (r, c) in cell_colors:
                    pygame.draw.rect(surface, cell_colors[(r, c)], (cx + 2, ry + 2, w - 4, row_h - 4),
                                     border_radius=4)
                self.text(surface, cell, self.font, TEXT, (cx + w / 2, ry + row_h / 2), center=True)
                cx += w
            pygame.draw.line(surface, BG, (x, ry), (x + total_w, ry))
            if outline_row == r:
                pygame.draw.rect(surface, (255, 255, 255), (x, ry, total_w, row_h), 2)

    # ------------------------------------------------------------ drawing
    def draw(self, surface):
        surface.fill(BG)
        if self.report is None:
            self.text(surface, "No results yet - run a mission from the Setup screen.", self.big,
                      TEXT, (W // 2, H // 2), center=True)
            self.draw_buttons(surface)
            return
        self.draw_header(surface)
        self.draw_survivor_table(surface)
        self.draw_comparison(surface)
        self.draw_gantt(surface)
        self.draw_buttons(surface)

    def draw_header(self, surface):
        title = LABELS.get(self.algorithm, str(self.algorithm))
        if self.algorithm == "RR":
            title += " (q=%d)" % self.state.quantum
        self.text(surface, "Mission Results - " + title, self.big, TEXT, (20, 14))
        self.text(surface, "Avg WT %s    Avg TAT %s" % (rd.fmt(self.report["avg_wt"]),
                                                       rd.fmt(self.report["avg_tat"])),
                  self.font, DIM, (W - 330, 24))

    def draw_survivor_table(self, surface):
        header, rows, avg = rd.survivor_table(self.report)
        self.text(surface, "Per-survivor metrics", self.font, DIM, (20, 56))
        self.draw_table(surface, 20, 80, [90, 70, 70, 90, 70, 80, 70, 70], header, rows + [avg],
                        last_row_special=True)

    def draw_comparison(self, surface):
        table = rd.comparison_table(self.state.reports, self.state.best)
        self.text(surface, "Algorithm comparison (same data)", self.font, DIM, (740, 56))
        rows, colors, outline = [], {}, None
        for i, r in enumerate(table):
            rows.append([r["label"], r["avg_wt"], r["avg_tat"]])
            if r["best_wt"]:
                colors[(i, 1)] = GREEN
            if r["best_tat"]:
                colors[(i, 2)] = GREEN
            if r["algorithm"] == self.algorithm:
                outline = i
        self.draw_table(surface, 740, 80, [160, 140, 140], rd.COMPARISON_HEADER, rows, row_h=26,
                        cell_colors=colors, outline_row=outline)
        self.text(surface, "Green = lowest (best). Ties are all highlighted.", self.small, DIM,
                  (740, 80 + 26 * (len(rows) + 1) + 6))
        self.text(surface, "Switch Algorithm on Same Data", self.font, TEXT, (740, 292))

    def draw_gantt(self, surface):
        gx, gy, gw, gh = 20, 440, W - 40, 70
        self.text(surface, "Final Gantt chart", self.font, TEXT, (gx, gy - 26))
        pygame.draw.rect(surface, PANEL, (gx, gy, gw, gh))
        total = replay.total_time(self.timeline)
        if total <= 0:
            return
        scale = gw / total
        for b in self.timeline:
            r = pygame.Rect(gx + b["start"] * scale, gy, max(1, (b["end"] - b["start"]) * scale), gh)
            idle = b["id"] == "IDLE"
            pygame.draw.rect(surface, (90, 95, 95) if idle else self.colors.get(b["id"], (150, 150, 150)), r)
            pygame.draw.rect(surface, BG, r, 1)
            if r.width > 26:
                self.text(surface, "IDLE" if idle else b["id"], self.small, (10, 10, 10), r.center, center=True)
            if b.get("preempted"):
                pygame.draw.line(surface, RED, (r.right, gy), (r.right, gy + gh), 4)
        step = next(s for s in (1, 2, 5, 10, 20, 50, 100) if total / s <= 30)
        for t in range(0, int(total) + 1, step):
            x = gx + t * scale
            pygame.draw.line(surface, DIM, (x, gy + gh), (x, gy + gh + 6))
            self.text(surface, t, self.small, DIM, (x, gy + gh + 8), center=True)
        self.text(surface, "Red marks = survivor paused (preempted). Grey = idle CPU.", self.small, DIM,
                  (gx, gy + gh + 28))

    def draw_buttons(self, surface):
        labels = {"replay": "Replay Simulation", "setup": "Back to Setup"}
        for name, rect in self.buttons.items():
            current = name == "algo_" + str(self.algorithm)
            colour = GREEN if current else BLUE
            pygame.draw.rect(surface, colour, rect, border_radius=8)
            label = labels.get(name, LABELS.get(name[5:], name[5:]))
            self.text(surface, label, self.font, TEXT, rect.center, center=True)


# ---------------------------------------------------------------- standalone demo
if __name__ == "__main__":
    from ui.app import AppState, FPS
    from core.datasets import get_sample_processes
    from core.metrics import run_all

    algo = sys.argv[1].upper() if len(sys.argv) > 1 else "SRTF"

    pygame.init()
    window = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Results screen demo")
    clock = pygame.time.Clock()

    state = AppState()
    state.survivors = get_sample_processes("Proposal Default")
    state.algorithm = algo
    state.results, state.reports, state.best = run_all(state.survivors, state.quantum)

    screen = ResultsScreen(state)
    screen.on_enter()
    running = True
    while running:
        clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            else:
                screen.handle_event(e)
        screen.draw(window)
        pygame.display.flip()
        if state.next_screen:                        # no other screens here: report and re-open
            print("Navigation requested:", state.next_screen, "| algorithm:", state.algorithm)
            if state.next_screen == "SIM":           # demo only: reload the results for the new algorithm
                screen.on_enter()
            state.next_screen = None
    pygame.quit()