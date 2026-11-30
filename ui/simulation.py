"""Simulation screen (owner: Member 4).

KEY IDEA: do NOT run scheduling logic here. Replay state.results[state.algorithm].timeline.
Keep a float `sim_time`; each frame: sim_time += dt * speed (if playing).
From sim_time derive EVERYTHING (deterministic -> scrubbing / restart is trivial):
   - running block  = block with start <= sim_time < end
   - ready queue    = survivors with at <= sim_time, not finished, not running
   - status badge   = Waiting / Rescuing / Paused (started before, not finished, not running) / Saved
   - Gantt          = draw blocks clipped at sim_time
   - Idle gaps      = IDLE blocks drawn hatched/grey; preemption = flash + "PAUSED by X" label

TODO:
  - Layout: safe-zone background, survivor icons (simple shapes), rescue team sprite moving to current survivor
  - Buttons: Play/Pause, Speed (0.5x/1x/2x/4x), Restart, Skip to Results
  - Live clock, Ready Queue panel, status badges
  - Dynamic Gantt at bottom with time axis
  - When sim_time >= end of last block -> enable "View Results" (-> next_screen = "RESULTS")
"""
from ui.app import Screen


class SimulationScreen(Screen):
    def on_enter(self):
        self.sim_time = 0.0
        self.playing = True
        self.speed = 1.0

    def update(self, dt):
        if self.playing:
            self.sim_time += dt * self.speed

    def draw(self, surface):
        surface.fill((15, 40, 35))
