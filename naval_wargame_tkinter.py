import tkinter as tk
from tkinter import ttk
import math
import random
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum

# Weapon hit probability by type
WEAPON_HIT_CHANCE = {
    'aircraft': 0.7,
    'sam': 0.6,
    'cruise': 0.75,
    'ashm': 0.65,
    'torpedo': 0.8,
    'hypersonic': 0.85,
    'ballistic': 0.7
}

# Weapon kill model
WEAPON_KILL_MODEL = {
    'carrier': {
        'aircraft': 8,
        'cruise': 6,
        'ashm': 5,
        'hypersonic': 3,
        'ballistic': 3,
        'torpedo': 4,
        'interceptChance': 0.4
    },
    'destroyer': {
        'aircraft': 4,
        'cruise': 3,
        'ashm': 3,
        'hypersonic': 2,
        'ballistic': 2,
        'torpedo': 2,
        'interceptChance': 0.5
    },
    'submarine': {
        'aircraft': 2,
        'cruise': 2,
        'ashm': 2,
        'hypersonic': 1,
        'ballistic': 1,
        'torpedo': 1,
        'interceptChance': 0.1
    },
    'land': {
        'aircraft': 3,
        'cruise': 2,
        'ashm': 2,
        'hypersonic': 1,
        'ballistic': 1,
        'torpedo': 999,
        'interceptChance': 0.2
    }
}

@dataclass
class Weapon:
    name: str
    range: int
    count: int
    reload: int
    type: str
    current_count: int = 0
    reload_timer: int = 0

    def __post_init__(self):
        if self.current_count == 0:
            self.current_count = self.count

@dataclass
class Waypoint:
    x: float
    y: float

@dataclass
class UnitTemplate:
    name: str
    side: str
    type: str
    damage_category: str
    detection: int
    speed: int
    weapons: List[Dict]
    color: str
    logistics_cost: int = 0  # Cost in logistics points

# Unit type definitions with logistics costs
UNIT_TYPES = {
    'US_CARRIER': UnitTemplate(
        name='CVN (Nimitz/Ford Class)',
        side='US',
        type='surface',
        damage_category='carrier',
        detection=400,
        speed=30,
        weapons=[
            {'name': 'F/A-18E/F', 'range': 800, 'count': 48, 'reload': 0, 'type': 'aircraft'},
            {'name': 'RIM-162 ESSM', 'range': 50, 'count': 32, 'reload': 10, 'type': 'sam'}
        ],
        color='#0066cc',
        logistics_cost=150  # 100,000 ton displacement, most expensive
    ),
    'US_DESTROYER': UnitTemplate(
        name='DDG (Arleigh Burke)',
        side='US',
        type='surface',
        damage_category='destroyer',
        detection=350,
        speed=30,
        weapons=[
            {'name': 'SM-6', 'range': 240, 'count': 40, 'reload': 15, 'type': 'sam'},
            {'name': 'Tomahawk', 'range': 1600, 'count': 56, 'reload': 0, 'type': 'cruise'},
            {'name': 'Harpoon', 'range': 150, 'count': 8, 'reload': 0, 'type': 'ashm'}
        ],
        color='#0066cc',
        logistics_cost=60  # ~10,000 ton displacement
    ),
    'US_SUBMARINE': UnitTemplate(
        name='SSN (Virginia Class)',
        side='US',
        type='submarine',
        damage_category='submarine',
        detection=200,
        speed=25,
        weapons=[
            {'name': 'Mk 48 Torpedo', 'range': 50, 'count': 24, 'reload': 20, 'type': 'torpedo'},
            {'name': 'Tomahawk', 'range': 1600, 'count': 12, 'reload': 0, 'type': 'cruise'}
        ],
        color='#004d99',
        logistics_cost=75  # ~8,000 tons, high-tech
    ),
    'US_LAND_MISSILE': UnitTemplate(
        name='LRHW (Hypersonic)',
        side='US',
        type='land',
        damage_category='land',
        detection=300,
        speed=0,
        weapons=[
            {'name': 'LRHW', 'range': 2800, 'count': 4, 'reload': 0, 'type': 'hypersonic'}
        ],
        color='#003366',
        logistics_cost=50  # Advanced system, moderate cost
    ),
    'US_RADAR': UnitTemplate(
        name='AN/TPY-2 Radar',
        side='US',
        type='land',
        damage_category='land',
        detection=1000,
        speed=0,
        weapons=[],
        color='#0099ff',
        logistics_cost=25  # Support asset
    ),
    'CN_CARRIER': UnitTemplate(
        name='Type 003 Fujian',
        side='China',
        type='surface',
        damage_category='carrier',
        detection=350,
        speed=30,
        weapons=[
            {'name': 'J-15/J-35', 'range': 700, 'count': 40, 'reload': 0, 'type': 'aircraft'},
            {'name': 'HQ-10', 'range': 12, 'count': 24, 'reload': 8, 'type': 'sam'}
        ],
        color='#cc0000',
        logistics_cost=140  # 80,000 ton displacement
    ),
    'CN_DESTROYER': UnitTemplate(
        name='Type 055',
        side='China',
        type='surface',
        damage_category='destroyer',
        detection=400,
        speed=30,
        weapons=[
            {'name': 'HQ-9B', 'range': 250, 'count': 64, 'reload': 12, 'type': 'sam'},
            {'name': 'YJ-18', 'range': 540, 'count': 16, 'reload': 0, 'type': 'ashm'},
            {'name': 'YJ-21', 'range': 1000, 'count': 16, 'reload': 0, 'type': 'hypersonic'}
        ],
        color='#cc0000',
        logistics_cost=65  # ~13,000 tons, heavily armed
    ),
    'CN_SUBMARINE': UnitTemplate(
        name='Type 093B',
        side='China',
        type='submarine',
        damage_category='submarine',
        detection=180,
        speed=22,
        weapons=[
            {'name': 'Yu-6 Torpedo', 'range': 45, 'count': 20, 'reload': 25, 'type': 'torpedo'},
            {'name': 'YJ-18 VLS', 'range': 540, 'count': 6, 'reload': 0, 'type': 'ashm'}
        ],
        color='#990000',
        logistics_cost=70  # ~7,000 tons
    ),
    'CN_LAND_MISSILE': UnitTemplate(
        name='DF-21D/DF-26',
        side='China',
        type='land',
        damage_category='land',
        detection=250,
        speed=0,
        weapons=[
            {'name': 'DF-21D', 'range': 1500, 'count': 6, 'reload': 0, 'type': 'ballistic'},
            {'name': 'DF-26', 'range': 4000, 'count': 4, 'reload': 0, 'type': 'ballistic'}
        ],
        color='#660000',
        logistics_cost=45  # Mobile missile system
    ),
    'CN_RADAR': UnitTemplate(
        name='Type 305B Radar',
        side='China',
        type='land',
        damage_category='land',
        detection=900,
        speed=0,
        weapons=[],
        color='#ff3333',
        logistics_cost=20  # Support asset
    )
}

@dataclass
class Unit:
    id: int
    name: str
    side: str
    type: str
    damage_category: str
    detection: int
    speed: int
    color: str
    x: float
    y: float
    weapons: List[Weapon] = field(default_factory=list)
    detected: List[int] = field(default_factory=list)
    waypoints: List[Waypoint] = field(default_factory=list)
    current_waypoint: int = 0
    sunk: bool = False
    hit_count: int = 0
    hits_by_weapon: Dict[str, int] = field(default_factory=dict)

@dataclass
class Missile:
    id: float
    from_x: float
    from_y: float
    x: float
    y: float
    target_id: int
    weapon: str
    weapon_type: str
    side: str
    speed: float = 20

class Mode(Enum):
    PLACE = 'place'
    WAYPOINT = 'waypoint'
    DELETE = 'delete'

# Predefined scenarios
SCENARIOS = {
    'Chinese Scenarios': {
        'South China Sea Standoff': {
            'description': 'US carrier group faces Chinese fleet near disputed islands',
            'player_side': 'US',
            'budget': 300,  # Logistics points for player
            'landmasses': [
                # Hainan Island (China)
                {'type': 'polygon', 'points': [(1050, 50), (1150, 80), (1180, 150), (1150, 180), (1050, 160)], 'name': 'Hainan'},
                # Spratly Islands (disputed)
                {'type': 'polygon', 'points': [(550, 350), (580, 340), (600, 370), (580, 390), (550, 380)], 'name': 'Spratly'},
                # Small reef
                {'type': 'polygon', 'points': [(700, 500), (720, 495), (725, 510), (710, 520), (695, 515)], 'name': 'Reef'},
            ],
            'units': [
                # Chinese Forces (right side) - Enemy pre-placed
                {'type': 'CN_CARRIER', 'x': 1000, 'y': 400, 'waypoints': [(900, 400), (900, 500)]},
                {'type': 'CN_DESTROYER', 'x': 950, 'y': 300, 'waypoints': [(850, 300), (850, 350)]},
                {'type': 'CN_DESTROYER', 'x': 950, 'y': 500, 'waypoints': [(850, 450), (850, 550)]},
                {'type': 'CN_SUBMARINE', 'x': 900, 'y': 200, 'waypoints': [(750, 250), (600, 300)]},
                {'type': 'CN_LAND_MISSILE', 'x': 1100, 'y': 100, 'waypoints': []},
                {'type': 'CN_RADAR', 'x': 1100, 'y': 700, 'waypoints': []},
            ]
        },
        'Taiwan Strait Crisis': {
            'description': 'Chinese forces mass for blockade, US responds with carrier strike group',
            'player_side': 'US',
            'budget': 350,  # Higher budget for difficult scenario
            'landmasses': [
                # Taiwan (east side)
                {'type': 'polygon', 'points': [(50, 200), (80, 150), (120, 180), (150, 300), (140, 500), (120, 600), (80, 650), (50, 620)], 'name': 'Taiwan'},
                # Mainland China (west side)
                {'type': 'polygon', 'points': [(1050, 0), (1200, 0), (1200, 250), (1180, 300), (1200, 800), (1050, 800), (1080, 700), (1100, 600), (1080, 400), (1100, 200)], 'name': 'Fujian'},
            ],
            'units': [
                # Chinese Forces (superior numbers) - Enemy pre-placed
                {'type': 'CN_DESTROYER', 'x': 900, 'y': 200, 'waypoints': [(700, 250), (500, 300)]},
                {'type': 'CN_DESTROYER', 'x': 900, 'y': 350, 'waypoints': [(700, 350), (500, 400)]},
                {'type': 'CN_DESTROYER', 'x': 900, 'y': 500, 'waypoints': [(700, 450), (500, 400)]},
                {'type': 'CN_SUBMARINE', 'x': 1000, 'y': 600, 'waypoints': [(800, 550), (600, 500)]},
                {'type': 'CN_SUBMARINE', 'x': 1000, 'y': 100, 'waypoints': [(800, 150), (600, 200)]},
                {'type': 'CN_LAND_MISSILE', 'x': 1100, 'y': 300, 'waypoints': []},
                {'type': 'CN_LAND_MISSILE', 'x': 1100, 'y': 500, 'waypoints': []},
                {'type': 'CN_RADAR', 'x': 1150, 'y': 400, 'waypoints': []},
            ]
        },
        'First Island Chain Defense': {
            'description': 'Chinese A2/AD vs US carrier penetration attempt',
            'player_side': 'US',
            'budget': 325,
            'landmasses': [
                # Mainland China (right)
                {'type': 'polygon', 'points': [(1100, 0), (1200, 0), (1200, 800), (1100, 800), (1120, 700), (1150, 500), (1120, 300), (1150, 100)], 'name': 'Mainland'},
                # Ryukyu Islands (island chain)
                {'type': 'polygon', 'points': [(400, 100), (430, 90), (450, 110), (440, 130), (410, 125)], 'name': 'Okinawa'},
                {'type': 'polygon', 'points': [(500, 400), (520, 395), (530, 410), (515, 420), (495, 415)], 'name': 'Miyako'},
                {'type': 'polygon', 'points': [(420, 650), (445, 645), (455, 665), (435, 675), (415, 670)], 'name': 'Yaeyama'},
            ],
            'units': [
                # Chinese Forces (heavy A2/AD) - Enemy pre-placed
                {'type': 'CN_CARRIER', 'x': 1000, 'y': 400, 'waypoints': [(900, 400)]},
                {'type': 'CN_DESTROYER', 'x': 950, 'y': 300, 'waypoints': [(850, 300), (700, 300)]},
                {'type': 'CN_DESTROYER', 'x': 950, 'y': 500, 'waypoints': [(850, 500), (700, 500)]},
                {'type': 'CN_SUBMARINE', 'x': 850, 'y': 150, 'waypoints': [(650, 200)]},
                {'type': 'CN_SUBMARINE', 'x': 850, 'y': 650, 'waypoints': [(650, 600)]},
                {'type': 'CN_LAND_MISSILE', 'x': 1150, 'y': 200, 'waypoints': []},
                {'type': 'CN_LAND_MISSILE', 'x': 1150, 'y': 400, 'waypoints': []},
                {'type': 'CN_LAND_MISSILE', 'x': 1150, 'y': 600, 'waypoints': []},
                {'type': 'CN_RADAR', 'x': 1120, 'y': 100, 'waypoints': []},
                {'type': 'CN_RADAR', 'x': 1120, 'y': 700, 'waypoints': []},
            ]
        }
    },
    'US Scenarios': {
        'Pearl Harbor Defense': {
            'description': 'Chinese task force threatens Hawaii, US defends with shore-based assets',
            'player_side': 'China',
            'budget': 275,  # Attacking against fortified position
            'landmasses': [
                # Oahu (Pearl Harbor)
                {'type': 'polygon', 'points': [(1050, 300), (1100, 280), (1180, 320), (1200, 380), (1180, 450), (1150, 520), (1100, 540), (1050, 500), (1070, 450), (1080, 400), (1070, 350)], 'name': 'Oahu'},
                # Molokai
                {'type': 'polygon', 'points': [(1050, 180), (1100, 170), (1130, 190), (1120, 210), (1080, 215), (1050, 205)], 'name': 'Molokai'},
                # Hawaii (Big Island)
                {'type': 'polygon', 'points': [(1100, 600), (1150, 580), (1200, 620), (1200, 700), (1170, 750), (1120, 760), (1090, 720), (1100, 650)], 'name': 'Hawaii'},
            ],
            'units': [
                # US Forces (defending, shore-based advantage) - Enemy pre-placed
                {'type': 'US_CARRIER', 'x': 1050, 'y': 400, 'waypoints': [(950, 400)]},
                {'type': 'US_DESTROYER', 'x': 1000, 'y': 250, 'waypoints': [(900, 250)]},
                {'type': 'US_DESTROYER', 'x': 1000, 'y': 550, 'waypoints': [(900, 550)]},
                {'type': 'US_SUBMARINE', 'x': 850, 'y': 150, 'waypoints': [(650, 200)]},
                {'type': 'US_SUBMARINE', 'x': 850, 'y': 650, 'waypoints': [(650, 600)]},
                {'type': 'US_LAND_MISSILE', 'x': 1150, 'y': 300, 'waypoints': []},
                {'type': 'US_LAND_MISSILE', 'x': 1150, 'y': 500, 'waypoints': []},
                {'type': 'US_RADAR', 'x': 1130, 'y': 100, 'waypoints': []},
                {'type': 'US_RADAR', 'x': 1120, 'y': 700, 'waypoints': []},
            ]
        },
        'Guam Siege': {
            'description': 'Chinese forces attempt to neutralize Guam, US counter-attacks',
            'player_side': 'China',
            'budget': 300,
            'landmasses': [
                # Guam
                {'type': 'polygon', 'points': [(1080, 320), (1120, 300), (1160, 330), (1180, 380), (1170, 450), (1140, 480), (1100, 490), (1080, 460), (1090, 420), (1095, 370)], 'name': 'Guam'},
                # Rota (nearby)
                {'type': 'polygon', 'points': [(1050, 200), (1070, 195), (1085, 210), (1075, 225), (1055, 220)], 'name': 'Rota'},
            ],
            'units': [
                # US Forces (Guam-based) - Enemy pre-placed
                {'type': 'US_DESTROYER', 'x': 1000, 'y': 300, 'waypoints': [(900, 300)]},
                {'type': 'US_DESTROYER', 'x': 1000, 'y': 500, 'waypoints': [(900, 500)]},
                {'type': 'US_SUBMARINE', 'x': 900, 'y': 150, 'waypoints': [(700, 200), (500, 250)]},
                {'type': 'US_SUBMARINE', 'x': 900, 'y': 650, 'waypoints': [(700, 600), (500, 550)]},
                {'type': 'US_LAND_MISSILE', 'x': 1120, 'y': 200, 'waypoints': []},
                {'type': 'US_LAND_MISSILE', 'x': 1130, 'y': 400, 'waypoints': []},
                {'type': 'US_LAND_MISSILE', 'x': 1120, 'y': 600, 'waypoints': []},
                {'type': 'US_RADAR', 'x': 1150, 'y': 400, 'waypoints': []},
            ]
        },
        'Japanese Waters Incursion': {
            'description': 'Chinese fleet operates near Japan, US and allies respond',
            'player_side': 'China',
            'budget': 325,
            'landmasses': [
                # Kyushu (southern Japan)
                {'type': 'polygon', 'points': [(1000, 0), (1100, 0), (1150, 50), (1180, 120), (1170, 180), (1140, 220), (1100, 240), (1050, 230), (1020, 180), (1010, 100), (1020, 50)], 'name': 'Kyushu'},
                # Shikoku
                {'type': 'polygon', 'points': [(1050, 600), (1120, 590), (1170, 620), (1180, 680), (1160, 720), (1110, 730), (1070, 710), (1050, 670)], 'name': 'Shikoku'},
                # Small island
                {'type': 'polygon', 'points': [(900, 400), (920, 395), (930, 410), (920, 425), (900, 420)], 'name': 'Island'},
            ],
            'units': [
                # US Forces (allied waters) - Enemy pre-placed
                {'type': 'US_CARRIER', 'x': 1050, 'y': 350, 'waypoints': [(950, 350)]},
                {'type': 'US_DESTROYER', 'x': 1000, 'y': 200, 'waypoints': [(900, 200)]},
                {'type': 'US_DESTROYER', 'x': 1000, 'y': 500, 'waypoints': [(900, 500)]},
                {'type': 'US_DESTROYER', 'x': 1100, 'y': 600, 'waypoints': [(1000, 600)]},
                {'type': 'US_SUBMARINE', 'x': 850, 'y': 250, 'waypoints': [(650, 300)]},
                {'type': 'US_LAND_MISSILE', 'x': 1120, 'y': 100, 'waypoints': []},
                {'type': 'US_RADAR', 'x': 1100, 'y': 700, 'waypoints': []},
            ]
        }
    }
}

class NavalWarGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Naval Wargame Simulator")

        # Set initial window size and minimum size
        self.root.geometry("800x600")  # Initial menu size
        self.root.minsize(800, 600)  # Minimum window size

        # Map settings (base dimensions for coordinate system)
        self.base_width = 1200
        self.base_height = 800
        self.km_per_pixel = 5

        # Current canvas dimensions (will be updated on resize)
        self.canvas_width = 1200
        self.canvas_height = 800

        # Game state
        self.units: List[Unit] = []
        self.missiles: List[Missile] = []
        self.selected_type = 'US_CARRIER'
        self.simulating = False
        self.sim_speed = 1
        self.time = 0
        self.log: List[str] = []
        self.selected_unit: Optional[Unit] = None
        self.mode = Mode.PLACE

        # Budget system for scenarios
        self.budget = None  # Logistics budget (None = unlimited for sandbox)
        self.budget_spent = 0
        self.player_side = None  # 'US' or 'China' for scenarios

        # Landmasses for scenarios
        self.landmasses = []  # List of landmass definitions

        # Animation state
        self.animation_running = False
        self.frame_counter = 0

        # UI containers
        self.main_container = None
        self.canvas = None
        self.pause_overlay = None
        self.paused = False

        # Show main menu
        self.show_main_menu()

    def show_main_menu(self):
        """Display the main menu"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()

        # Stop animation if running
        self.animation_running = False

        # Create menu container
        menu_frame = tk.Frame(self.root, bg='#0d1f2d')
        menu_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_frame = tk.Frame(menu_frame, bg='#0d1f2d')
        title_frame.pack(pady=80)

        tk.Label(title_frame, text="NAVAL WARGAME", bg='#0d1f2d', fg='white',
                font=('Arial', 48, 'bold')).pack()
        tk.Label(title_frame, text="SIMULATOR", bg='#0d1f2d', fg='#6699ff',
                font=('Arial', 32, 'bold')).pack()

        # Subtitle
        tk.Label(menu_frame, text="Modern Naval Combat Simulation", bg='#0d1f2d', fg='#aaaaaa',
                font=('Arial', 14)).pack(pady=10)

        # Buttons frame
        button_frame = tk.Frame(menu_frame, bg='#0d1f2d')
        button_frame.pack(pady=50)

        # Sandbox Mode button
        sandbox_btn = tk.Button(
            button_frame,
            text="SANDBOX MODE",
            command=self.enter_sandbox_mode,
            bg='#3366cc',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=25,
            height=2,
            cursor='hand2'
        )
        sandbox_btn.pack(pady=10)

        # Scenarios button
        scenarios_btn = tk.Button(
            button_frame,
            text="SCENARIOS",
            command=self.enter_scenarios_mode,
            bg='#cc6633',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=25,
            height=2,
            cursor='hand2'
        )
        scenarios_btn.pack(pady=10)

        # Exit button
        exit_btn = tk.Button(
            button_frame,
            text="EXIT",
            command=self.root.quit,
            bg='#cc3333',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=25,
            height=2,
            cursor='hand2'
        )
        exit_btn.pack(pady=10)

        # Footer
        tk.Label(menu_frame, text="Use arrow keys or mouse to navigate", bg='#0d1f2d', fg='#666666',
                font=('Arial', 10)).pack(side=tk.BOTTOM, pady=20)

    def enter_sandbox_mode(self):
        """Enter sandbox mode (free play)"""
        # Clear menu
        for widget in self.root.winfo_children():
            widget.destroy()

        # Reset game state
        self.units = []
        self.missiles = []
        self.simulating = False
        self.time = 0
        self.log = []
        self.selected_unit = None
        self.mode = Mode.PLACE

        # No budget or side restrictions in sandbox
        self.budget = None
        self.budget_spent = 0
        self.player_side = None

        # Resize window for game
        self.root.geometry("1520x820")

        # Create game UI
        self.setup_ui()

        # Enable all units
        self.update_unit_selection()
        self.update_budget_display()

        # Start animation loop
        self.animation_running = True
        self.animate()

    def enter_scenarios_mode(self):
        """Enter scenarios mode - show scenario selection"""
        # Clear menu
        for widget in self.root.winfo_children():
            widget.destroy()

        # Reset game state
        self.units = []
        self.missiles = []
        self.simulating = False
        self.time = 0
        self.log = []
        self.selected_unit = None
        self.mode = Mode.PLACE

        # Budget will be set by scenario
        self.budget = None
        self.budget_spent = 0
        self.player_side = None

        # Resize window for game
        self.root.geometry("1520x820")

        # Create game UI
        self.setup_ui()

        # Start animation loop
        self.animation_running = True
        self.animate()

        # Show scenario dialog immediately
        self.root.after(100, self.show_scenario_dialog)

    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Canvas for map - make it expandable
        self.canvas = tk.Canvas(
            main_frame,
            bg='#0d1f2d',
            highlightthickness=0
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.canvas.bind('<Button-1>', self.on_canvas_click)

        # Sidebar
        sidebar = tk.Frame(main_frame, bg='#1e1e1e', width=300)
        sidebar.pack(side=tk.RIGHT, fill=tk.BOTH)
        sidebar.pack_propagate(False)

        # Budget Display (if in scenario mode)
        budget_frame = tk.Frame(sidebar, bg='#1e1e1e')
        budget_frame.pack(fill=tk.X, padx=10, pady=(10, 0))

        self.budget_label = tk.Label(budget_frame, text="", bg='#1e1e1e', fg='#66ff66',
                                     font=('Arial', 11, 'bold'))
        self.budget_label.pack()

        # Unit Placement
        placement_frame = tk.LabelFrame(sidebar, text="Unit Placement", bg='#1e1e1e', fg='white', padx=10, pady=10)
        placement_frame.pack(fill=tk.X, padx=10, pady=10)

        self.unit_var = tk.StringVar(value='US_CARRIER')
        units_list = [
            ('US Forces', [
                ('US_CARRIER', 'CVN Carrier', 150),
                ('US_DESTROYER', 'DDG Destroyer', 60),
                ('US_SUBMARINE', 'SSN Submarine', 75),
                ('US_LAND_MISSILE', 'LRHW Launcher', 50),
                ('US_RADAR', 'AN/TPY-2 Radar', 25)
            ]),
            ('Chinese Forces', [
                ('CN_CARRIER', 'Type 003 Carrier', 140),
                ('CN_DESTROYER', 'Type 055 Destroyer', 65),
                ('CN_SUBMARINE', 'Type 093B Submarine', 70),
                ('CN_LAND_MISSILE', 'DF-21D/26', 45),
                ('CN_RADAR', 'Type 305B Radar', 20)
            ])
        ]

        self.unit_radio_buttons = []

        for group_name, group_units in units_list:
            tk.Label(placement_frame, text=group_name, bg='#1e1e1e', fg='#888888', font=('Arial', 9, 'bold')).pack(anchor=tk.W)
            for value, label, cost in group_units:
                rb = tk.Radiobutton(
                    placement_frame,
                    text=f"{label} ({cost})",
                    variable=self.unit_var,
                    value=value,
                    bg='#1e1e1e',
                    fg='white',
                    selectcolor='#333333',
                    activebackground='#2e2e2e',
                    activeforeground='white'
                )
                rb.pack(anchor=tk.W)
                self.unit_radio_buttons.append((rb, value))

        # Mode display
        self.mode_label = tk.Label(sidebar, text="Mode: Place units", bg='#1e1e1e', fg='#66ff66', font=('Arial', 10, 'bold'))
        self.mode_label.pack(pady=5)

        btn_frame = tk.Frame(sidebar, bg='#1e1e1e')
        btn_frame.pack(fill=tk.X, padx=10)

        self.delete_btn = tk.Button(btn_frame, text="Delete Mode [D]", command=self.toggle_delete_mode, bg='#cc3333', fg='white')
        self.delete_btn.pack(fill=tk.X, pady=2)

        tk.Button(btn_frame, text="Load Scenario", command=self.show_scenario_dialog, bg='#3366cc', fg='white', font=('Arial', 9, 'bold')).pack(fill=tk.X, pady=2)

        # Simulation controls
        sim_frame = tk.LabelFrame(sidebar, text="Simulation", bg='#1e1e1e', fg='white', padx=10, pady=10)
        sim_frame.pack(fill=tk.X, padx=10, pady=10)

        self.sim_status_label = tk.Label(sim_frame, text="Status: PAUSED", bg='#1e1e1e', fg='#ffff66', font=('Arial', 9))
        self.sim_status_label.pack()

        self.time_label = tk.Label(sim_frame, text="Time: 0s", bg='#1e1e1e', fg='white')
        self.time_label.pack()

        self.speed_label = tk.Label(sim_frame, text="Speed: 1x", bg='#1e1e1e', fg='white')
        self.speed_label.pack()

        btn_frame2 = tk.Frame(sim_frame, bg='#1e1e1e')
        btn_frame2.pack(fill=tk.X, pady=5)

        self.play_btn = tk.Button(btn_frame2, text="Play [Space]", command=self.toggle_simulation, bg='#3366cc', fg='white')
        self.play_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)

        tk.Button(btn_frame2, text="Reset [R]", command=self.reset, bg='#cc3333', fg='white').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)

        # Pause Menu and Back to Menu buttons
        pause_menu_frame = tk.Frame(sim_frame, bg='#1e1e1e')
        pause_menu_frame.pack(fill=tk.X, pady=(10, 0))

        tk.Button(pause_menu_frame, text="Pause Menu [ESC]", command=self.show_pause_menu,
                 bg='#996633', fg='white', font=('Arial', 9)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))

        tk.Button(pause_menu_frame, text="Main Menu [M]", command=self.show_main_menu,
                 bg='#666666', fg='white', font=('Arial', 9)).pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(2, 0))

        speed_frame = tk.Frame(sim_frame, bg='#1e1e1e')
        speed_frame.pack(fill=tk.X)

        tk.Button(speed_frame, text="-", command=lambda: self.change_speed(-1), bg='#555555', fg='white', width=3).pack(side=tk.LEFT)
        tk.Button(speed_frame, text="+", command=lambda: self.change_speed(1), bg='#555555', fg='white', width=3).pack(side=tk.RIGHT)

        # Forces
        forces_frame = tk.LabelFrame(sidebar, text="Forces", bg='#1e1e1e', fg='white', padx=10, pady=10)
        forces_frame.pack(fill=tk.X, padx=10, pady=10)

        self.us_label = tk.Label(forces_frame, text="US: Active: 0 | Lost: 0", bg='#1e1e1e', fg='#6699ff', font=('Arial', 9))
        self.us_label.pack()

        self.cn_label = tk.Label(forces_frame, text="China: Active: 0 | Lost: 0", bg='#1e1e1e', fg='#ff6666', font=('Arial', 9))
        self.cn_label.pack()

        # Combat Log
        log_frame = tk.LabelFrame(sidebar, text="Combat Log", bg='#1e1e1e', fg='white', padx=5, pady=5)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.log_text = tk.Text(log_frame, height=20, bg='#0a0a0a', fg='#cccccc', font=('Courier', 8), state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Scrollbar for log
        scrollbar = tk.Scrollbar(self.log_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.log_text.yview)

        # Keyboard bindings
        self.root.bind('<space>', lambda e: self.toggle_simulation())
        self.root.bind('r', lambda e: self.reset())
        self.root.bind('d', lambda e: self.toggle_delete_mode())
        self.root.bind('m', lambda e: self.show_main_menu())
        self.root.bind('<Escape>', lambda e: self.handle_escape())
        self.root.bind('<plus>', lambda e: self.change_speed(1))
        self.root.bind('<minus>', lambda e: self.change_speed(-1))

    def add_log(self, message: str):
        self.log.append(message)
        if len(self.log) > 100:
            self.log = self.log[-100:]

        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete('1.0', tk.END)

        for entry in self.log[-30:]:
            color = '#cccccc'
            if '[SUNK]' in entry:
                color = '#ff6666'
            elif '[RAMMING]' in entry:
                color = '#cc66ff'
            elif '[INTERCEPT]' in entry:
                color = '#66ff66'
            elif '[MISS]' in entry:
                color = '#888888'
            elif '[HIT]' in entry:
                color = '#ffff66'
            elif 'VICTORY' in entry:
                color = '#66ff66'

            self.log_text.insert(tk.END, entry + '\n', 'color')
            self.log_text.tag_config('color', foreground=color)

        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)

    def create_unit(self, x: float, y: float, unit_type: str) -> Unit:
        template = UNIT_TYPES[unit_type]
        weapons = [Weapon(**w) for w in template.weapons]

        unit = Unit(
            id=int(random.random() * 1000000),
            name=template.name,
            side=template.side,
            type=template.type,
            damage_category=template.damage_category,
            detection=template.detection,
            speed=template.speed,
            color=template.color,
            x=x,
            y=y,
            weapons=weapons
        )
        return unit

    def on_canvas_resize(self, event):
        """Handle canvas resize events"""
        self.canvas_width = event.width
        self.canvas_height = event.height
        self.draw_canvas()

    def screen_to_game_coords(self, screen_x, screen_y):
        """Convert screen coordinates to game coordinates"""
        game_x = (screen_x / self.canvas_width) * self.base_width
        game_y = (screen_y / self.canvas_height) * self.base_height
        return game_x, game_y

    def game_to_screen_coords(self, game_x, game_y):
        """Convert game coordinates to screen coordinates"""
        screen_x = (game_x / self.base_width) * self.canvas_width
        screen_y = (game_y / self.base_height) * self.canvas_height
        return screen_x, screen_y

    def scale_value(self, value):
        """Scale a value based on current zoom"""
        # Use average of width and height scaling
        scale = ((self.canvas_width / self.base_width) + (self.canvas_height / self.base_height)) / 2
        return value * scale

    def on_canvas_click(self, event):
        if self.simulating:
            return

        # Convert screen coordinates to game coordinates
        x, y = self.screen_to_game_coords(event.x, event.y)

        # Find clicked unit (using game coordinates)
        clicked_unit = None
        click_radius = 15  # Base click radius in game coordinates
        for unit in self.units:
            dist = math.sqrt((unit.x - x) ** 2 + (unit.y - y) ** 2)
            if dist < click_radius:
                clicked_unit = unit
                break

        # Delete mode
        if self.mode == Mode.DELETE and clicked_unit:
            self.units.remove(clicked_unit)
            if self.selected_unit and self.selected_unit.id == clicked_unit.id:
                self.selected_unit = None
            self.draw_canvas()
            return

        # Waypoint mode
        if self.mode == Mode.WAYPOINT and self.selected_unit:
            if clicked_unit and clicked_unit.id == self.selected_unit.id:
                self.mode = Mode.PLACE
                self.selected_unit = None
                self.update_mode_display()
            else:
                self.selected_unit.waypoints.append(Waypoint(x, y))
            self.draw_canvas()
            return

        # Place or select mode
        if clicked_unit:
            self.selected_unit = clicked_unit
            self.mode = Mode.WAYPOINT
            self.update_mode_display()
        else:
            unit_type = self.unit_var.get()

            # Check if unit is from player's side (in scenario mode)
            if self.player_side:
                template = UNIT_TYPES[unit_type]
                if template.side != self.player_side:
                    self.add_log(f"Cannot place enemy units! You control {self.player_side} forces.")
                    return

            # Check budget
            if self.budget is not None:
                template = UNIT_TYPES[unit_type]
                cost = template.logistics_cost
                if self.budget_spent + cost > self.budget:
                    self.add_log(f"Insufficient budget! Need {cost}, have {self.budget - self.budget_spent} remaining.")
                    return

            new_unit = self.create_unit(x, y, unit_type)
            self.units.append(new_unit)

            # Deduct from budget
            if self.budget is not None:
                self.budget_spent += UNIT_TYPES[unit_type].logistics_cost
                self.update_budget_display()

        self.draw_canvas()

    def toggle_delete_mode(self):
        if not self.simulating:
            self.mode = Mode.DELETE if self.mode != Mode.DELETE else Mode.PLACE
            self.update_mode_display()

    def handle_escape(self):
        """Handle Escape key press - context sensitive"""
        if self.paused:
            # If already paused, resume
            self.hide_pause_menu()
        elif self.mode in [Mode.DELETE, Mode.WAYPOINT]:
            # Exit delete/waypoint mode
            self.exit_mode()
        else:
            # Show pause menu
            self.show_pause_menu()

    def exit_mode(self):
        if self.mode in [Mode.DELETE, Mode.WAYPOINT]:
            self.mode = Mode.PLACE
            self.selected_unit = None
            self.update_mode_display()
            self.draw_canvas()

    def show_pause_menu(self):
        """Show the pause menu overlay"""
        if self.paused or not hasattr(self, 'canvas') or not self.canvas:
            return

        # Pause the simulation
        was_simulating = self.simulating
        self.simulating = False
        self.paused = True

        # Create semi-transparent overlay
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        # Create frame overlay on canvas
        self.pause_overlay = tk.Frame(self.canvas, bg='#000000', bd=0)
        self.pause_overlay.place(x=0, y=0, width=canvas_width, height=canvas_height)

        # Make it semi-transparent by using a darker background
        self.pause_overlay.config(bg='#1a1a1a')

        # Center content frame
        content_frame = tk.Frame(self.pause_overlay, bg='#2a2a2a', bd=3, relief=tk.RAISED)
        content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Title
        tk.Label(content_frame, text="PAUSED", bg='#2a2a2a', fg='white',
                font=('Arial', 36, 'bold')).pack(pady=30, padx=80)

        # Buttons
        button_frame = tk.Frame(content_frame, bg='#2a2a2a')
        button_frame.pack(pady=20, padx=40)

        # Resume button
        resume_btn = tk.Button(
            button_frame,
            text="RESUME",
            command=lambda: self.resume_from_pause(was_simulating),
            bg='#33cc33',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=20,
            height=2,
            cursor='hand2'
        )
        resume_btn.pack(pady=8)

        # Return to Menu button
        menu_btn = tk.Button(
            button_frame,
            text="RETURN TO MENU",
            command=self.return_to_menu_from_pause,
            bg='#cc6633',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=20,
            height=2,
            cursor='hand2'
        )
        menu_btn.pack(pady=8)

        # Exit Game button
        exit_btn = tk.Button(
            button_frame,
            text="EXIT GAME",
            command=self.root.quit,
            bg='#cc3333',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=20,
            height=2,
            cursor='hand2'
        )
        exit_btn.pack(pady=8)

        # Instructions
        tk.Label(content_frame, text="Press ESC to resume", bg='#2a2a2a', fg='#888888',
                font=('Arial', 10)).pack(pady=(10, 20))

    def resume_from_pause(self, was_simulating):
        """Resume from pause menu"""
        self.simulating = was_simulating
        self.hide_pause_menu()

    def hide_pause_menu(self):
        """Hide the pause menu overlay"""
        if self.pause_overlay:
            self.pause_overlay.destroy()
            self.pause_overlay = None
        self.paused = False

    def return_to_menu_from_pause(self):
        """Return to main menu from pause menu"""
        self.hide_pause_menu()
        self.show_main_menu()

    def update_mode_display(self):
        if self.mode == Mode.PLACE:
            self.mode_label.config(text="Mode: Place units", fg='#66ff66')
            self.delete_btn.config(text="Delete Mode [D]", bg='#cc3333')
        elif self.mode == Mode.DELETE:
            self.mode_label.config(text="Mode: DELETE", fg='#ff6666')
            self.delete_btn.config(text="Exit Delete [Esc]", bg='#ff6666')
        elif self.mode == Mode.WAYPOINT:
            unit_name = self.selected_unit.name if self.selected_unit else ""
            self.mode_label.config(text=f"Mode: Waypoints - {unit_name}", fg='#66ffff')

    def toggle_simulation(self):
        if self.units:
            self.simulating = not self.simulating
            if self.simulating:
                self.sim_status_label.config(text="Status: RUNNING", fg='#66ff66')
                self.play_btn.config(text="Pause [Space]")
            else:
                self.sim_status_label.config(text="Status: PAUSED", fg='#ffff66')
                self.play_btn.config(text="Play [Space]")

    def change_speed(self, delta):
        self.sim_speed = max(1, min(5, self.sim_speed + delta))
        self.speed_label.config(text=f"Speed: {self.sim_speed}x")

    def reset(self):
        self.units = []
        self.missiles = []
        self.simulating = False
        self.time = 0
        self.log = []
        self.selected_unit = None
        self.mode = Mode.PLACE
        # Don't reset budget/player_side here - they should persist until exiting scenario
        self.budget_spent = 0
        self.update_budget_display()
        self.sim_status_label.config(text="Status: PAUSED", fg='#ffff66')
        self.play_btn.config(text="Play [Space]")
        self.update_mode_display()
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete('1.0', tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.draw_canvas()

    def show_scenario_dialog(self):
        """Show dialog to select and load a scenario"""
        if self.simulating:
            return

        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Load Scenario")
        dialog.geometry("500x400")
        dialog.configure(bg='#1e1e1e')
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Title
        tk.Label(dialog, text="Select a Scenario", bg='#1e1e1e', fg='white',
                font=('Arial', 14, 'bold')).pack(pady=10)

        # Description label
        desc_label = tk.Label(dialog, text="", bg='#1e1e1e', fg='#aaaaaa',
                             font=('Arial', 9), wraplength=450, justify=tk.LEFT)
        desc_label.pack(pady=5)

        # Frame for scenario lists
        main_frame = tk.Frame(dialog, bg='#1e1e1e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        selected_scenario = {'category': None, 'name': None}

        def update_description(category, name):
            selected_scenario['category'] = category
            selected_scenario['name'] = name
            desc = SCENARIOS[category][name]['description']
            desc_label.config(text=desc)

        # Chinese scenarios column
        chinese_frame = tk.LabelFrame(main_frame, text="Chinese Scenarios", bg='#1e1e1e',
                                     fg='#ff6666', font=('Arial', 10, 'bold'))
        chinese_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        for scenario_name in SCENARIOS['Chinese Scenarios'].keys():
            btn = tk.Button(
                chinese_frame,
                text=scenario_name,
                command=lambda cat='Chinese Scenarios', name=scenario_name: update_description(cat, name),
                bg='#cc3333',
                fg='white',
                font=('Arial', 9),
                wraplength=180,
                height=3
            )
            btn.pack(fill=tk.X, padx=5, pady=5)

        # US scenarios column
        us_frame = tk.LabelFrame(main_frame, text="US Scenarios", bg='#1e1e1e',
                                fg='#6666ff', font=('Arial', 10, 'bold'))
        us_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        for scenario_name in SCENARIOS['US Scenarios'].keys():
            btn = tk.Button(
                us_frame,
                text=scenario_name,
                command=lambda cat='US Scenarios', name=scenario_name: update_description(cat, name),
                bg='#3333cc',
                fg='white',
                font=('Arial', 9),
                wraplength=180,
                height=3
            )
            btn.pack(fill=tk.X, padx=5, pady=5)

        # Action buttons
        button_frame = tk.Frame(dialog, bg='#1e1e1e')
        button_frame.pack(pady=10)

        def load_selected():
            if selected_scenario['category'] and selected_scenario['name']:
                self.load_scenario(selected_scenario['category'], selected_scenario['name'])
                dialog.destroy()

        tk.Button(button_frame, text="Load Scenario", command=load_selected,
                 bg='#33cc33', fg='white', font=('Arial', 10, 'bold'),
                 width=15).pack(side=tk.LEFT, padx=5)

        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                 bg='#666666', fg='white', font=('Arial', 10),
                 width=15).pack(side=tk.LEFT, padx=5)

    def update_budget_display(self):
        """Update the budget display label"""
        if self.budget is not None:
            remaining = self.budget - self.budget_spent
            color = '#66ff66' if remaining > 50 else '#ffaa00' if remaining > 0 else '#ff6666'
            self.budget_label.config(
                text=f"Budget: {remaining}/{self.budget} points",
                fg=color
            )
        else:
            self.budget_label.config(text="")

    def load_scenario(self, category: str, scenario_name: str):
        """Load a predefined scenario"""
        # Reset current game
        self.reset()

        scenario = SCENARIOS[category][scenario_name]

        # Set budget and player side
        self.budget = scenario.get('budget', None)
        self.budget_spent = 0
        self.player_side = scenario.get('player_side', None)

        # Load landmasses
        self.landmasses = scenario.get('landmasses', [])

        # Update budget display
        self.update_budget_display()

        # Create enemy units from scenario (pre-placed)
        for unit_data in scenario['units']:
            unit = self.create_unit(unit_data['x'], unit_data['y'], unit_data['type'])

            # Add waypoints if specified
            if unit_data.get('waypoints'):
                for wp_coords in unit_data['waypoints']:
                    unit.waypoints.append(Waypoint(wp_coords[0], wp_coords[1]))

            self.units.append(unit)

        # Log scenario load
        self.add_log(f"Loaded scenario: {scenario_name}")
        self.add_log(f"Description: {scenario['description']}")
        if self.player_side:
            self.add_log(f"You control: {self.player_side} forces")
            self.add_log(f"Deployment budget: {self.budget} points")
        self.add_log("-" * 40)

        # Update unit selection based on player side
        self.update_unit_selection()

        # Redraw canvas
        self.draw_canvas()

    def update_unit_selection(self):
        """Update available units based on player side"""
        if self.player_side:
            # Disable enemy unit selection
            for rb, unit_type in self.unit_radio_buttons:
                template = UNIT_TYPES[unit_type]
                if template.side != self.player_side:
                    rb.config(state=tk.DISABLED, fg='#666666')
                else:
                    rb.config(state=tk.NORMAL, fg='white')

            # Auto-select first available unit of player's side
            for rb, unit_type in self.unit_radio_buttons:
                template = UNIT_TYPES[unit_type]
                if template.side == self.player_side:
                    self.unit_var.set(unit_type)
                    break
        else:
            # Enable all units in sandbox mode
            for rb, unit_type in self.unit_radio_buttons:
                rb.config(state=tk.NORMAL, fg='white')

    def simulate_step(self):
        # Move units and detect enemies
        for unit in self.units:
            if unit.sunk:
                continue

            is_mission_killed = unit.hit_count >= math.ceil(
                WEAPON_KILL_MODEL[unit.damage_category]['aircraft'] * 0.5
            )

            has_ammo = any(w.current_count > 0 for w in unit.weapons)

            # Move along waypoints
            if unit.waypoints and unit.type != 'land' and not is_mission_killed:
                if unit.current_waypoint < len(unit.waypoints):
                    target_wp = unit.waypoints[unit.current_waypoint]
                    dx = target_wp.x - unit.x
                    dy = target_wp.y - unit.y
                    dist = math.sqrt(dx * dx + dy * dy)

                    if dist < unit.speed / 2:
                        unit.current_waypoint = (unit.current_waypoint + 1) % len(unit.waypoints)
                    else:
                        move_speed = unit.speed / 2
                        unit.x += (dx / dist) * move_speed
                        unit.y += (dy / dist) * move_speed

            # Detect enemies
            unit.detected = []
            for target in self.units:
                if target.sunk or target.side == unit.side:
                    continue
                dist = math.sqrt((unit.x - target.x) ** 2 + (unit.y - target.y) ** 2) * self.km_per_pixel
                if dist <= unit.detection:
                    unit.detected.append(target.id)

            # Update weapon reload timers
            for weapon in unit.weapons:
                if weapon.reload_timer > 0:
                    weapon.reload_timer -= 1

            # Ramming logic
            if not has_ammo and unit.detected and unit.type != 'land' and not is_mission_killed:
                target = next((u for u in self.units if u.id == unit.detected[0]), None)
                if target and not target.sunk and target.type != 'land':
                    dx = target.x - unit.x
                    dy = target.y - unit.y
                    dist = math.sqrt(dx * dx + dy * dy)

                    move_speed = unit.speed / 2
                    unit.x += (dx / dist) * move_speed
                    unit.y += (dy / dist) * move_speed

                    if dist < 20:
                        unit.sunk = True
                        target.sunk = True
                        self.add_log(f"[RAMMING] {unit.name} rams {target.name} - BOTH DESTROYED")

            # Fire weapons
            if unit.detected and not is_mission_killed and has_ammo:
                target = next((u for u in self.units if u.id == unit.detected[0]), None)
                if target and not target.sunk:
                    dist = math.sqrt((unit.x - target.x) ** 2 + (unit.y - target.y) ** 2) * self.km_per_pixel

                    for weapon in unit.weapons:
                        if weapon.current_count > 0 and weapon.reload_timer == 0 and dist <= weapon.range:
                            weapon.current_count -= 1
                            weapon.reload_timer = weapon.reload

                            missile = Missile(
                                id=random.random(),
                                from_x=unit.x,
                                from_y=unit.y,
                                x=unit.x,
                                y=unit.y,
                                target_id=target.id,
                                weapon=weapon.name,
                                weapon_type=weapon.type,
                                side=unit.side
                            )
                            self.missiles.append(missile)
                            self.add_log(f"[LAUNCH] {unit.name} fires {weapon.name} at {target.name}")

        # Update missiles
        missiles_to_remove = []
        for i, missile in enumerate(self.missiles):
            target = next((u for u in self.units if u.id == missile.target_id), None)
            if not target or target.sunk:
                missiles_to_remove.append(i)
                continue

            dx = target.x - missile.x
            dy = target.y - missile.y
            dist = math.sqrt(dx * dx + dy * dy)

            if dist < missile.speed:
                missiles_to_remove.append(i)

                has_active_sam = any(w.type == 'sam' and w.current_count > 0 for w in target.weapons)
                kill_model = WEAPON_KILL_MODEL[target.damage_category]
                intercept_chance = kill_model['interceptChance'] if has_active_sam else 0

                if random.random() < intercept_chance:
                    self.add_log(f"[INTERCEPT] {target.name} shoots down {missile.weapon}")
                    continue

                hit_chance = WEAPON_HIT_CHANCE.get(missile.weapon_type, 0.7)
                if random.random() > hit_chance:
                    self.add_log(f"[MISS] {missile.weapon} misses {target.name}")
                    continue

                target.hit_count += 1

                if missile.weapon_type not in target.hits_by_weapon:
                    target.hits_by_weapon[missile.weapon_type] = 0
                target.hits_by_weapon[missile.weapon_type] += 1

                hits_to_kill = kill_model.get(missile.weapon_type, 999)
                hits_from_this_weapon = target.hits_by_weapon[missile.weapon_type]

                if hits_from_this_weapon >= hits_to_kill:
                    target.sunk = True
                    self.add_log(f"[SUNK] {missile.weapon} destroys {target.name} ({target.hit_count} hits)")
                else:
                    remaining = hits_to_kill - hits_from_this_weapon
                    self.add_log(f"[HIT] {missile.weapon} hits {target.name} ({remaining} more {missile.weapon_type})")
            else:
                move_distance = min(missile.speed, dist)
                missile.x += (dx / dist) * move_distance
                missile.y += (dy / dist) * move_distance

        # Remove missiles
        for i in reversed(missiles_to_remove):
            self.missiles.pop(i)

        # Check victory
        us_alive = sum(1 for u in self.units if u.side == 'US' and not u.sunk)
        cn_alive = sum(1 for u in self.units if u.side == 'China' and not u.sunk)

        if us_alive == 0 or cn_alive == 0:
            self.simulating = False
            self.sim_status_label.config(text="Status: ENDED", fg='#ff6666')
            self.add_log("=" * 30)
            self.add_log("CHINA VICTORY" if us_alive == 0 else "US VICTORY")
            self.add_log("=" * 30)

    def draw_distance_scale(self):
        """Draw a distance scale legend at the bottom of the canvas"""
        # Scale bar parameters (in game coordinates)
        scale_length_km = 500  # 500 km scale bar
        scale_length_pixels = scale_length_km / self.km_per_pixel

        # Convert to screen coordinates
        scale_start_x = 50  # Start 50 game pixels from left
        scale_y = self.base_height - 40  # 40 game pixels from bottom

        start_x_screen, start_y_screen = self.game_to_screen_coords(scale_start_x, scale_y)
        end_x_screen, end_y_screen = self.game_to_screen_coords(scale_start_x + scale_length_pixels, scale_y)

        # Draw scale bar background
        bg_height = self.scale_value(25)
        self.canvas.create_rectangle(
            start_x_screen - self.scale_value(10),
            start_y_screen - self.scale_value(15),
            end_x_screen + self.scale_value(10),
            end_y_screen + self.scale_value(10),
            fill='#1a1a1a',
            outline='#444444',
            width=1
        )

        # Draw scale bar
        self.canvas.create_line(
            start_x_screen, start_y_screen,
            end_x_screen, end_y_screen,
            fill='#ffffff',
            width=3
        )

        # Draw tick marks
        tick_height = self.scale_value(5)
        self.canvas.create_line(start_x_screen, start_y_screen - tick_height,
                               start_x_screen, start_y_screen + tick_height,
                               fill='#ffffff', width=2)
        self.canvas.create_line(end_x_screen, end_y_screen - tick_height,
                               end_x_screen, end_y_screen + tick_height,
                               fill='#ffffff', width=2)

        # Draw labels
        font_size = max(8, int(self.scale_value(9)))
        self.canvas.create_text(start_x_screen, start_y_screen + self.scale_value(12),
                               text='0', fill='#ffffff', font=('Arial', font_size))
        self.canvas.create_text(end_x_screen, end_y_screen + self.scale_value(12),
                               text=f'{scale_length_km} km', fill='#ffffff', font=('Arial', font_size))

        # Draw scale info
        mid_x = (start_x_screen + end_x_screen) / 2
        self.canvas.create_text(mid_x, start_y_screen - self.scale_value(10),
                               text='Distance Scale', fill='#aaaaaa',
                               font=('Arial', font_size - 1, 'bold'))

    def draw_canvas(self):
        self.canvas.delete('all')

        # Draw grid (scaled to current canvas size)
        grid_spacing = 100  # Grid spacing in game coordinates
        num_vertical = int(self.base_width / grid_spacing) + 1
        num_horizontal = int(self.base_height / grid_spacing) + 1

        for i in range(num_vertical):
            x = i * grid_spacing
            x_screen, _ = self.game_to_screen_coords(x, 0)
            self.canvas.create_line(x_screen, 0, x_screen, self.canvas_height, fill='#1a3a4a')

        for i in range(num_horizontal):
            y = i * grid_spacing
            _, y_screen = self.game_to_screen_coords(0, y)
            self.canvas.create_line(0, y_screen, self.canvas_width, y_screen, fill='#1a3a4a')

        # Draw landmasses
        for landmass in self.landmasses:
            if landmass['type'] == 'polygon':
                # Convert game coordinates to screen coordinates
                screen_points = []
                for point in landmass['points']:
                    game_x, game_y = point
                    screen_x, screen_y = self.game_to_screen_coords(game_x, game_y)
                    screen_points.extend([screen_x, screen_y])

                # Draw landmass
                if len(screen_points) >= 6:  # At least 3 points
                    self.canvas.create_polygon(screen_points, fill='#2d4a2d', outline='#3a5a3a', width=2)

                    # Draw label
                    if 'name' in landmass and len(landmass['points']) >= 1:
                        # Calculate centroid for label placement
                        center_x = sum(point[0] for point in landmass['points']) / len(landmass['points'])
                        center_y = sum(point[1] for point in landmass['points']) / len(landmass['points'])
                        label_x, label_y = self.game_to_screen_coords(center_x, center_y)
                        self.canvas.create_text(label_x, label_y, text=landmass['name'],
                                              fill='#8fbc8f', font=('Arial', max(8, int(self.scale_value(9))), 'bold'))

        # Draw distance scale legend at bottom
        self.draw_distance_scale()

        # Draw units
        for unit in self.units:
            # Convert unit position to screen coordinates
            unit_x, unit_y = self.game_to_screen_coords(unit.x, unit.y)

            # Draw waypoints
            if unit.waypoints and not unit.sunk:
                points = [unit_x, unit_y]
                for wp in unit.waypoints:
                    wp_x, wp_y = self.game_to_screen_coords(wp.x, wp.y)
                    points.extend([wp_x, wp_y])
                if len(points) >= 4:
                    self.canvas.create_line(*points, fill=unit.color, dash=(5, 5), width=2)

                for i, wp in enumerate(unit.waypoints):
                    wp_x, wp_y = self.game_to_screen_coords(wp.x, wp.y)
                    wp_radius = self.scale_value(5)
                    self.canvas.create_oval(wp_x - wp_radius, wp_y - wp_radius,
                                          wp_x + wp_radius, wp_y + wp_radius,
                                          fill=unit.color, outline='')
                    self.canvas.create_text(wp_x, wp_y, text=str(i + 1), fill='white',
                                          font=('Arial', max(8, int(self.scale_value(8)))))

            # Draw sunk units
            if unit.sunk:
                sunk_radius = self.scale_value(6)
                cross_size = self.scale_value(8)
                self.canvas.create_oval(unit_x - sunk_radius, unit_y - sunk_radius,
                                      unit_x + sunk_radius, unit_y + sunk_radius,
                                      fill='#444444', outline='')
                self.canvas.create_line(unit_x - cross_size, unit_y - cross_size,
                                      unit_x + cross_size, unit_y + cross_size,
                                      fill='#888888', width=2)
                self.canvas.create_line(unit_x + cross_size, unit_y - cross_size,
                                      unit_x - cross_size, unit_y + cross_size,
                                      fill='#888888', width=2)
                self.canvas.create_text(unit_x + self.scale_value(20), unit_y,
                                      text='SUNK', fill='#888888',
                                      font=('Arial', max(8, int(self.scale_value(8)))))
                continue

            # Draw detection radius (in game coordinates, then scale)
            detection_radius_game = unit.detection / self.km_per_pixel
            detection_radius_screen = self.scale_value(detection_radius_game)
            self.canvas.create_oval(
                unit_x - detection_radius_screen, unit_y - detection_radius_screen,
                unit_x + detection_radius_screen, unit_y + detection_radius_screen,
                fill='', outline=unit.color, dash=(2, 2), width=1
            )

            # Highlight selected unit
            if self.selected_unit and self.selected_unit.id == unit.id:
                highlight_radius = self.scale_value(12)
                self.canvas.create_oval(unit_x - highlight_radius, unit_y - highlight_radius,
                                      unit_x + highlight_radius, unit_y + highlight_radius,
                                      outline='#ffff00', width=3)

            # Draw unit icon
            icon_size = self.scale_value(8)
            if unit.type == 'submarine':
                points = [
                    unit_x - icon_size, unit_y,
                    unit_x, unit_y - icon_size,
                    unit_x + icon_size, unit_y,
                    unit_x, unit_y + icon_size
                ]
                self.canvas.create_polygon(points, fill=unit.color, outline='')
            elif unit.type == 'land':
                land_size = self.scale_value(6)
                self.canvas.create_rectangle(unit_x - land_size, unit_y - land_size,
                                           unit_x + land_size, unit_y + land_size,
                                           fill=unit.color, outline='')
            else:
                self.canvas.create_oval(unit_x - icon_size, unit_y - icon_size,
                                      unit_x + icon_size, unit_y + icon_size,
                                      fill=unit.color, outline='')

            # Draw unit name and status
            text_offset = self.scale_value(12)
            font_size_name = max(8, int(self.scale_value(9)))
            font_size_status = max(7, int(self.scale_value(8)))

            self.canvas.create_text(unit_x + text_offset, unit_y - self.scale_value(2),
                                   text=unit.name, fill='white',
                                   font=('Arial', font_size_name), anchor=tk.W)

            status_text = f"{unit.hit_count} hits" if unit.hit_count > 0 else "OK"
            status_color = '#ffaa00' if unit.hit_count > 0 else '#ffffff'
            self.canvas.create_text(unit_x + text_offset, unit_y + self.scale_value(10),
                                   text=status_text, fill=status_color,
                                   font=('Arial', font_size_status), anchor=tk.W)

        # Draw missiles
        for missile in self.missiles:
            target = next((u for u in self.units if u.id == missile.target_id), None)
            if target:
                # Convert missile coordinates to screen coordinates
                from_x, from_y = self.game_to_screen_coords(missile.from_x, missile.from_y)
                missile_x, missile_y = self.game_to_screen_coords(missile.x, missile.y)

                color = '#00aaff' if missile.side == 'US' else '#ff4444'
                self.canvas.create_line(from_x, from_y, missile_x, missile_y,
                                       fill=color, width=2)

                missile_radius = self.scale_value(3)
                self.canvas.create_oval(missile_x - missile_radius, missile_y - missile_radius,
                                      missile_x + missile_radius, missile_y + missile_radius,
                                      fill=color, outline='')

        # Update force counts
        us_alive = sum(1 for u in self.units if u.side == 'US' and not u.sunk)
        us_sunk = sum(1 for u in self.units if u.side == 'US' and u.sunk)
        cn_alive = sum(1 for u in self.units if u.side == 'China' and not u.sunk)
        cn_sunk = sum(1 for u in self.units if u.side == 'China' and u.sunk)

        self.us_label.config(text=f"US: Active: {us_alive} | Lost: {us_sunk}")
        self.cn_label.config(text=f"China: Active: {cn_alive} | Lost: {cn_sunk}")

    def animate(self):
        if not self.animation_running:
            return

        if self.simulating:
            self.frame_counter += 1
            frames_per_step = max(1, 60 // self.sim_speed)
            if self.frame_counter >= frames_per_step:
                self.frame_counter = 0
                self.time += 1
                if hasattr(self, 'time_label'):
                    self.time_label.config(text=f"Time: {self.time}s")
                self.simulate_step()

            if hasattr(self, 'canvas') and self.canvas:
                self.draw_canvas()

        if self.animation_running:
            self.root.after(16, self.animate)  # ~60 FPS

if __name__ == "__main__":
    root = tk.Tk()
    game = NavalWarGame(root)
    root.mainloop()
