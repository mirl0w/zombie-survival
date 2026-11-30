"""Results screen (owner: Member 5).

TODO:
  - Per-survivor table: ID, AT, BT, Priority, CT, TAT, WT, RT  (+ Avg WT, Avg TAT row)
  - Final Gantt chart (full timeline, idle shown)
  - Comparison table: rows = 4 algorithms, cols = Avg WT, Avg TAT; highlight the best (state.best)
  - "Switch Algorithm on Same Data" button(s) -> state.algorithm = X; next_screen="SIM"
  - "Back to Setup" button
  - Display averages rounded to 2 decimals (compute with full precision)
"""
from ui.app import Screen


class ResultsScreen(Screen):
    def on_enter(self):
        pass

    def draw(self, surface):
        surface.fill((30, 25, 45))
