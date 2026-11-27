"""App shell + screen flow (owner: Member 3).

Screen flow:  START -> SETUP -> SIMULATION -> RESULTS
                         ^____________________|  (back / switch algorithm)

Every screen is a class with the same 3 methods, so the main loop stays tiny.
"""
import pygame

W, H = 1200, 720
FPS = 60


class AppState:
    """Shared state passed between screens (single source of truth)."""
    def __init__(self):
        self.survivors = []          # validated List[Survivor]
        self.algorithm = "FCFS"
        self.results = {}            # from metrics.run_all
        self.reports = {}
        self.best = {}
        self.next_screen = None      # screen sets this string to request navigation


class Screen:
    def __init__(self, state: AppState): self.state = state
    def on_enter(self): pass
    def handle_event(self, event): pass
    def update(self, dt: float): pass
    def draw(self, surface): pass


class StartScreen(Screen):
    # TODO Member 3: "Start Mission" button -> state.next_screen = "SETUP"
    def on_enter(self):
        self.title_font = pygame.font.SysFont(None, 96)
        self.tag_font = pygame.font.SysFont(None, 32)

    def draw(self, surface):
        surface.fill((20, 24, 40))
        title = self.title_font.render("ZOMBIE SURVIVAL", True, (200, 40, 40))
        tag = self.tag_font.render(
            "Pick a scheduling algorithm. Save as many survivors as you can.",
            True, (220, 220, 220))
        surface.blit(title, title.get_rect(center=(W // 2, H // 3)))
        surface.blit(tag, tag.get_rect(center=(W // 2, H // 3 + 70)))


def run():
    pygame.init()
    surface = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Zombie Survival")
    clock = pygame.time.Clock()
    state = AppState()

    # Imported here to avoid circular imports; each owner supplies their class.
    from ui.mission_setup import MissionSetupScreen
    from ui.simulation import SimulationScreen
    from ui.results import ResultsScreen

    screens = {
        "START": StartScreen(state),
        "SETUP": MissionSetupScreen(state),
        "SIM": SimulationScreen(state),
        "RESULTS": ResultsScreen(state),
    }
    current = "START"
    screens[current].on_enter()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                screens[current].handle_event(event)

        screens[current].update(dt)
        screens[current].draw(surface)
        pygame.display.flip()

        if state.next_screen:                 # navigation request
            current, state.next_screen = state.next_screen, None
            screens[current].on_enter()

    pygame.quit()
