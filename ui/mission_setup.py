"""Mission Setup screen (owner: Member 3).

TODO list:
  - Table of survivors (ID, AT, BT, Priority) with Edit / Delete per row
  - Text input fields (build a small reusable TextInput widget: focus, cursor, backspace)
  - "Add Survivor" button -> validation.validate_row -> show red error text on failure
  - "Load Sample" buttons S1..S4 (datasets.SAMPLES)
  - Algorithm switcher (FCFS / SJF / SRTF / PRIORITY)
  - "Run" button: validate_dataset -> metrics.run_all -> store in state -> next_screen="SIM"
"""
from ui.app import Screen


class MissionSetupScreen(Screen):
    def on_enter(self):
        pass

    def handle_event(self, event):
        pass

    def draw(self, surface):
        surface.fill((25, 30, 50))
