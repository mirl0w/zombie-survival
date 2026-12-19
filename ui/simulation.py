"""Simulation screen (owner: Member 4).

Replays the PRECOMPUTED schedule; it never schedules anything itself.
  state.survivors            list of {"id","at","bt","priority"}
  state.algorithm            "FCFS" | "SJF" | "SRTF" | "PRIORITY" | "PRIORITY_NP" | "RR"
  state.quantum              Round Robin time quantum (shown in the header for RR)
  state.results[algorithm]   the timeline (list of Gantt blocks) from core.metrics.run_all

All "what is happening now" questions are answered by ui/replay.py from `sim_time`.

Try it on its own (no other screens needed), from the repo root:
    python -m ui.simulation            # SRTF wave, shows preemption
    python -m ui.simulation RR         # any of FCFS / SJF / SRTF / PRIORITY / PRIORITY_NP / RR
"""
import math
import sys
import pygame

from ui.app import Screen, W, H
from ui import replay
from core.data_contract import ALGORITHMS, LABELS

# ---------------- look & feel: change freely ----------------
BG = (14, 24, 20)
SAFE_ZONE = (28, 62, 44)
PANEL = (24, 30, 38)
TEXT = (235, 235, 235)
DIM = (140, 150, 150)
RED = (220, 60, 60)
STATUS_COLOR = {
    replay.NOT_ARRIVED: (70, 80, 80),
    replay.WAITING: (235, 170, 50),
    replay.RESCUING: (70, 160, 255),
    replay.PAUSED: (225, 90, 90),
    replay.SAVED: (90, 210, 120),
}
PALETTE = [(90, 160, 230), (230, 140, 70), (150, 200, 90), (200, 110, 200), (230, 200, 70),
           (90, 200, 200), (230, 100, 130), (160, 140, 230), (120, 180, 140), (200, 160, 110)]
SURVIVOR_Y = 242
ZOMBIE_SIZE = 1.35         # overall zombie size; 1.0 would be ~70 px tall
ZOMBIE_SPAWN_Y = 142      # where a zombie's feet are when it spawns (far away, small)
ZOMBIE_REACH_Y = 206      # where its feet are when it reaches the survivor (close, full size)
SPEEDS = [0.5, 1, 2, 4]            # simulation time units per real second


class SimulationScreen(Screen):
    def on_enter(self):
        pygame.font.init()
        self.font = pygame.font.SysFont(None, 24)
        self.small = pygame.font.SysFont(None, 20)
        self.big = pygame.font.SysFont(None, 42)

        self.survivors = list(self.state.survivors)
        self.timeline = self.state.results.get(self.state.algorithm, [])
        self.total = replay.total_time(self.timeline)
        self.colors = {s["id"]: PALETTE[i % len(PALETTE)] for i, s in enumerate(self.survivors)}

        self.sim_time = 0.0
        self.playing = True
        self.speed_idx = 1
        self.team_x = 90.0                       # rescue team sprite position (smoothly follows)

        y = H - 58
        self.buttons = {
            "play": pygame.Rect(20, y, 110, 40),
            "speed": pygame.Rect(140, y, 110, 40),
            "restart": pygame.Rect(260, y, 110, 40),
            "setup": pygame.Rect(W - 400, y, 150, 40),
            "results": pygame.Rect(W - 240, y, 220, 40),
        }

    # ------------------------------------------------------------ events / update
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.playing = not self.playing
            elif event.key == pygame.K_r:
                self.restart()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            b = self.buttons
            if b["play"].collidepoint(event.pos):
                if replay.is_finished(self.timeline, self.sim_time):
                    self.restart()
                else:
                    self.playing = not self.playing
            elif b["speed"].collidepoint(event.pos):
                self.speed_idx = (self.speed_idx + 1) % len(SPEEDS)
            elif b["restart"].collidepoint(event.pos):
                self.restart()
            elif b["setup"].collidepoint(event.pos):
                self.state.next_screen = "SETUP"
            elif b["results"].collidepoint(event.pos) and self.finished():
                self.state.next_screen = "RESULTS"

    def restart(self):
        self.sim_time = 0.0
        self.playing = True

    def finished(self):
        return replay.is_finished(self.timeline, self.sim_time)

    def update(self, dt):
        if self.playing and not self.finished():
            self.sim_time = min(self.total, self.sim_time + dt * SPEEDS[self.speed_idx])
        target = self.survivor_x(self.running_id()) if self.running_id() else 90
        self.team_x += (target - self.team_x) * min(1.0, dt * 8)      # smooth move

    # ------------------------------------------------------------ helpers
    def running_id(self):
        b = replay.current_block(self.timeline, self.sim_time)
        return b["id"] if b and b["id"] != "IDLE" else None

    def survivor_x(self, sid):
        n = len(self.survivors)
        spacing = min(110, (W - 220) / max(1, n))
        x0 = W / 2 - (n - 1) * spacing / 2
        for i, s in enumerate(self.survivors):
            if s["id"] == sid:
                return x0 + i * spacing
        return 90

    def text(self, surface, s, font, color, pos, center=False):
        img = font.render(str(s), True, color)
        rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
        surface.blit(img, rect)

    # ------------------------------------------------------------ drawing
    def draw(self, surface):
        surface.fill(BG)
        statuses = replay.all_statuses(self.survivors, self.timeline, self.sim_time)
        block = replay.current_block(self.timeline, self.sim_time)

        self.draw_header(surface)
        self.draw_scene(surface, statuses, block)
        self.draw_queue(surface, statuses)
        self.draw_gantt(surface)
        self.draw_buttons(surface)

    def draw_header(self, surface):
        name = LABELS.get(self.state.algorithm, str(self.state.algorithm))
        if self.state.algorithm == "RR":
            name += " (quantum %d)" % self.state.quantum
        self.text(surface, "Algorithm: " + name, self.big, TEXT, (20, 14))
        self.text(surface, "Time: %.1f / %d" % (self.sim_time, self.total), self.big, TEXT,
                  (W - 280, 14))

    def draw_scene(self, surface, statuses, block):
        zone = pygame.Rect(0, 65, W, 340)
        pygame.draw.rect(surface, SAFE_ZONE, zone)
        self.text(surface, "SAFE ZONE", self.small, DIM, (20, 72))

        # survivors: circle coloured by status, id inside, status badge below
        for s in self.survivors:
            st = statuses[s["id"]]
            x, y = self.survivor_x(s["id"]), SURVIVOR_Y
            pygame.draw.circle(surface, STATUS_COLOR[st], (int(x), y), 30)
            pygame.draw.circle(surface, self.colors[s["id"]], (int(x), y), 30, 4)
            self.text(surface, s["id"], self.font, (10, 10, 10), (x, y), center=True)
            self.text(surface, st, self.small, TEXT, (x, y + 46), center=True)
            self.text(surface, "AT %d  BT %d" % (s["at"], s["bt"]), self.small, DIM,
                      (x, y + 64), center=True)

        # zombies: one per survivor, all timing comes from the schedule (see replay.zombie_state)
        worst = replay.longest_wait(self.survivors, self.timeline)
        for i, sv in enumerate(self.survivors):
            z = replay.zombie_state(sv, self.survivors, self.timeline, self.sim_time)
            if not z["visible"]:
                continue
            x, y_feet, scale = self.zombie_pose(sv, z["progress"])
            self.draw_lane(surface, x, y_feet)
            self.draw_zombie(surface, (x, y_feet), scale, z["moving"], i)
            waited = replay.waited_so_far(sv, self.timeline, self.sim_time)
            tag = "Z-%s  %d/%d" % (sv["id"], waited, worst) + ("" if z["moving"] else "  held")
            self.text(surface, tag, self.small, DIM if z["moving"] else (130, 175, 220),
                      (x, y_feet - 78 * scale - 8), center=True)
            if z["progress"] >= 0.999 and z["moving"]:               # the zombie has reached its survivor
                pulse = 36 + int(3 * (1 + math.sin(self.sim_time * 8)))
                pygame.draw.circle(surface, RED, (int(x), SURVIVOR_Y), pulse, 3)
        self.text(surface, "A zombie only walks while its survivor is waiting. It stops (blue 'held') while the "
                           "rescue team is on that survivor.", self.small, DIM, (20, 372))
        self.text(surface, "Label = time waited / longest wait in this run (%d). The zombie reaches its survivor "
                           "after the longest wait." % worst, self.small, DIM, (20, 388))

        # rescue team sprite follows the survivor being rescued
        team = pygame.Rect(0, 0, 70, 36)
        team.center = (int(self.team_x), 348)
        pygame.draw.rect(surface, (60, 120, 220), team, border_radius=8)
        self.text(surface, "RESCUE", self.small, TEXT, team.center, center=True)

        # banners: idle gap / preemption flash / finished
        if block and block["id"] == "IDLE":
            self.banner(surface, "IDLE - no survivor to rescue yet", (120, 130, 130))
        flash = replay.preempt_flash(self.timeline, self.sim_time)
        if flash:
            self.banner(surface, "PAUSED: %s  (taken over by %s)" % flash, RED)
        if self.finished():
            self.banner(surface, "All survivors saved!", (60, 170, 90))

    def zombie_pose(self, survivor, progress):
        """(x, feet_y, scale). The zombie walks straight down its survivor's lane and grows as it
        gets closer, so 'far away' looks small and 'about to reach the survivor' looks big."""
        x = self.survivor_x(survivor["id"])
        y = ZOMBIE_SPAWN_Y + (ZOMBIE_REACH_Y - ZOMBIE_SPAWN_Y) * progress
        return x, y, ZOMBIE_SIZE * (0.55 + 0.45 * progress)

    def draw_lane(self, surface, x, y_feet):
        """Dotted path from the spawn point to the survivor, so you can see how far it has to go."""
        for yy in range(int(ZOMBIE_SPAWN_Y), int(SURVIVOR_Y - 34), 9):
            if yy > y_feet:
                pygame.draw.circle(surface, (64, 104, 80), (int(x), yy), 1)

    def draw_zombie(self, surface, feet, scale, moving, seed=0):
        """A shambling zombie drawn from simple shapes. feet = (x, y) where it stands.
        Walking animation is driven by the simulation clock, so it freezes when paused and when held."""
        x, y = feet
        s = scale
        phase = self.sim_time * 5.5 + seed * 1.7
        swing = math.sin(phase) if moving else 0.0
        bob = abs(math.sin(phase)) * 2.0 * s if moving else 0.0
        tilt = (math.sin(phase * 0.5) * 3 + 2) if moving else 1
        skin = (122, 164, 100) if moving else (120, 136, 130)
        skin_d = (58, 86, 52) if moving else (70, 82, 82)
        shirt = (74, 82, 104) if moving else (84, 90, 100)
        pants = (54, 50, 64)
        blood = (150, 28, 30)
        lw = max(1, int(1.6 * s))

        def P(dx, dy):
            return (x + dx * s, y - bob + dy * s)

        def R(cx, cy, w, h):
            px, py = P(cx, cy)
            return pygame.Rect(px - w * s / 2, py - h * s / 2, w * s, h * s)

        pygame.draw.ellipse(surface, (16, 40, 28), (x - 17 * s, y - 4 * s, 34 * s, 8 * s))   # ground shadow

        for side in (-1, 1):                                       # legs: one lifts while the other plants
            lift = max(0.0, swing * side) * 6
            leg = [P(side * 5 - 4, -24), P(side * 5 + 4, -24),
                   P(side * 5 + 4, -3 - lift), P(side * 5 - 4, -3 - lift)]
            pygame.draw.polygon(surface, pants, leg)
            pygame.draw.polygon(surface, (24, 22, 30), leg, lw)
            pygame.draw.ellipse(surface, (30, 28, 34), R(side * 5 + side * 1, -2 - lift, 11, 5))   # shoe

        torso = [P(-13, -47), P(13, -47), P(11, -22), P(8, -19), P(4, -23), P(0, -18),
                 P(-4, -23), P(-8, -19), P(-11, -22)]              # torn shirt with a ragged hem
        pygame.draw.polygon(surface, shirt, torso)
        pygame.draw.polygon(surface, (30, 34, 46), torso, lw)
        rip = [P(-5, -40), P(2, -42), P(5, -33), P(-2, -30)]       # rip showing skin and ribs
        pygame.draw.polygon(surface, skin_d, rip)
        for k in range(3):
            a, b = P(-4 + k * 3, -39 + k * 3), P(3 + k * 0.5, -40 + k * 3)
            pygame.draw.line(surface, (200, 205, 190) if moving else (170, 175, 175), a, b, 1)
        pygame.draw.ellipse(surface, blood, R(6, -36, 8, 6))       # blood stain

        for side in (-1, 1):                                       # arms reaching out toward the survivor
            sw = swing * side * 2
            shoulder, elbow, hand = P(side * 13, -44), P(side * 20, -33 + sw), P(side * 16, -47 + sw)
            pygame.draw.lines(surface, skin, False, [shoulder, elbow, hand], max(2, int(5 * s)))
            pygame.draw.circle(surface, skin_d, (int(hand[0]), int(hand[1])), max(2, int(3.6 * s)))

        hx, hy = P(tilt, -59)                                      # head, tilting as it shambles
        head = pygame.Rect(hx - 11 * s, hy - 12.5 * s, 22 * s, 25 * s)
        for k in range(4):                                         # patchy hair
            a = (hx - 7 * s + k * 4.6 * s, hy - 11 * s)
            pygame.draw.line(surface, (40, 34, 30), a, (a[0] + (k - 1.5) * s, a[1] - 5 * s), lw)
        pygame.draw.ellipse(surface, skin, head)
        pygame.draw.ellipse(surface, skin_d, head, lw)
        for ex, big in ((-5, 7), (5, 8.5)):                        # sunken eyes with a dim glow
            pygame.draw.ellipse(surface, (20, 26, 20), R(ex + tilt / s, -61, big, big))
            glow = (255, 70, 50) if moving else (130, 90, 90)
            pygame.draw.circle(surface, glow, (int(hx + ex * s), int(hy - 2 * s)), max(1, int(1.8 * s)))
        pygame.draw.line(surface, skin_d, P(tilt - 1, -57), P(tilt + 1, -54), lw)     # nose
        mouth = [P(tilt - 6, -51), P(tilt + 6, -51), P(tilt + 4, -47), P(tilt - 4, -47)]
        pygame.draw.polygon(surface, (50, 12, 16), mouth)
        for k in range(3):                                         # ragged teeth
            tx = tilt - 4 + k * 4
            pygame.draw.polygon(surface, (225, 225, 205),
                                [P(tx, -51), P(tx + 2.4, -51), P(tx + 1.2, -48.5)])
        pygame.draw.line(surface, blood, P(tilt - 9, -67), P(tilt - 2, -64), lw)       # stitched scar
        for k in range(3):
            c = P(tilt - 8 + k * 2.6, -66.3 + k * 1.1)
            pygame.draw.line(surface, (40, 30, 30), (c[0], c[1] - 2 * s), (c[0], c[1] + 2 * s), 1)

    def banner(self, surface, message, color):
        img = self.big.render(message, True, (255, 255, 255))
        rect = img.get_rect(center=(W // 2, 105))
        pygame.draw.rect(surface, color, rect.inflate(30, 14), border_radius=10)
        surface.blit(img, rect)

    def draw_queue(self, surface, statuses):
        panel = pygame.Rect(20, 420, 360, 190)
        pygame.draw.rect(surface, PANEL, panel, border_radius=8)
        self.text(surface, "Rescue Queue (Ready Queue)", self.font, TEXT, (32, 430))
        queue = replay.ready_queue(self.survivors, self.timeline, self.sim_time)
        if not queue:
            self.text(surface, "(empty)", self.small, DIM, (32, 462))
        for i, sid in enumerate(queue[:6]):
            self.text(surface, "%d. %s  - %s" % (i + 1, sid, statuses[sid]), self.small,
                      STATUS_COLOR[statuses[sid]], (32, 460 + i * 24))
        if len(queue) > 6:
            self.text(surface, "... +%d more" % (len(queue) - 6), self.small, DIM, (32, 460 + 6 * 24))

    def draw_gantt(self, surface):
        gx, gy, gw, gh = 400, 440, W - 430, 70
        self.text(surface, "Gantt chart", self.font, TEXT, (gx, gy - 24))
        pygame.draw.rect(surface, PANEL, (gx, gy, gw, gh))
        if self.total <= 0:
            return
        scale = gw / self.total
        for b in replay.gantt_visible(self.timeline, self.sim_time):
            r = pygame.Rect(gx + b["start"] * scale, gy, max(1, (b["end"] - b["start"]) * scale), gh)
            idle = b["id"] == "IDLE"
            pygame.draw.rect(surface, (90, 95, 95) if idle else self.colors.get(b["id"], (150, 150, 150)), r)
            pygame.draw.rect(surface, BG, r, 1)
            if r.width > 26:
                self.text(surface, "IDLE" if idle else b["id"], self.small, (10, 10, 10), r.center, center=True)
            if b.get("preempted") and b["end"] <= self.sim_time:   # red mark where it was paused
                pygame.draw.line(surface, RED, (r.right, gy), (r.right, gy + gh), 4)
        # time axis
        step = next(s for s in (1, 2, 5, 10, 20, 50, 100) if self.total / s <= 20)
        for t in range(0, int(self.total) + 1, step):
            x = gx + t * scale
            pygame.draw.line(surface, DIM, (x, gy + gh), (x, gy + gh + 6))
            self.text(surface, t, self.small, DIM, (x, gy + gh + 8), center=True)
        x = gx + self.sim_time * scale                              # "now" marker
        pygame.draw.line(surface, (255, 255, 255), (x, gy - 6), (x, gy + gh + 6), 2)

    def draw_buttons(self, surface):
        labels = {
            "play": "Replay" if self.finished() else ("Pause" if self.playing else "Play"),
            "speed": "Speed %sx" % SPEEDS[self.speed_idx],
            "restart": "Restart",
            "setup": "Back to Setup",
            "results": "View Results",
        }
        for name, rect in self.buttons.items():
            enabled = name != "results" or self.finished()
            pygame.draw.rect(surface, (50, 110, 190) if enabled else (50, 55, 60), rect, border_radius=8)
            self.text(surface, labels[name], self.font, TEXT if enabled else DIM, rect.center, center=True)
        self.text(surface, "SPACE = play/pause   R = restart", self.small, DIM, (400, H - 100))


# ---------------------------------------------------------------- standalone demo
if __name__ == "__main__":
    from ui.app import AppState, FPS
    from core.datasets import get_sample_processes
    from core.metrics import run_all

    algo = sys.argv[1].upper() if len(sys.argv) > 1 else "SRTF"
    if algo not in ALGORITHMS:
        sys.exit("Unknown algorithm %r. Choose one of: %s" % (algo, ", ".join(ALGORITHMS)))
    wave = {"FCFS": "Proposal Default", "SJF": "Proposal Default", "SRTF": "SRTF",
            "PRIORITY": "Priority Preemption & Ties", "PRIORITY_NP": "Priority Preemption & Ties",
            "RR": "Proposal Default"}[algo]

    pygame.init()
    screen_surface = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Simulation screen demo")
    clock = pygame.time.Clock()

    state = AppState()
    state.survivors = get_sample_processes(wave)
    state.algorithm = algo
    state.results, state.reports, state.best = run_all(state.survivors, state.quantum)

    screen = SimulationScreen(state)
    screen.on_enter()
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            else:
                screen.handle_event(e)
        screen.update(dt)
        screen.draw(screen_surface)
        pygame.display.flip()
        if state.next_screen:                        # no other screens here: just report it
            print("Navigation requested:", state.next_screen)
            state.next_screen = None
    pygame.quit()