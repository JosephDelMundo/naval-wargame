import pygame
import math
import random
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum

# Initialize Pygame
pygame.init()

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

# Weapon kill model - each weapon type takes X hits to sink each platform type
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
    color: Tuple[int, int, int]

# Unit type definitions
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
        color=(0, 102, 204)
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
        color=(0, 102, 204)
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
        color=(0, 77, 153)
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
        color=(0, 51, 102)
    ),
    'US_RADAR': UnitTemplate(
        name='AN/TPY-2 Radar',
        side='US',
        type='land',
        damage_category='land',
        detection=1000,
        speed=0,
        weapons=[],
        color=(0, 153, 255)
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
        color=(204, 0, 0)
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
        color=(204, 0, 0)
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
        color=(153, 0, 0)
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
        color=(102, 0, 0)
    ),
    'CN_RADAR': UnitTemplate(
        name='Type 305B Radar',
        side='China',
        type='land',
        damage_category='land',
        detection=900,
        speed=0,
        weapons=[],
        color=(255, 51, 51)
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
    color: Tuple[int, int, int]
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

class NavalWarGame:
    def __init__(self):
        # Window settings
        self.map_width = 1200
        self.map_height = 800
        self.sidebar_width = 300
        self.window_width = self.map_width + self.sidebar_width
        self.window_height = self.map_height

        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Naval Wargame Simulator")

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

        # Map settings
        self.km_per_pixel = 5

        # Fonts
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_large = pygame.font.Font(None, 32)

        # Clock for frame rate
        self.clock = pygame.time.Clock()
        self.frame_counter = 0

        # UI state
        self.scroll_offset = 0

    def add_log(self, message: str):
        self.log.append(message)
        if len(self.log) > 30:
            self.log = self.log[-30:]

    def create_unit(self, x: float, y: float, unit_type: str) -> Unit:
        template = UNIT_TYPES[unit_type]
        weapons = [Weapon(**w) for w in template.weapons]

        unit = Unit(
            id=int(pygame.time.get_ticks() * 1000 + random.random() * 1000),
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

    def handle_canvas_click(self, mouse_x: float, mouse_y: float):
        if self.simulating:
            return

        # Find clicked unit
        clicked_unit = None
        for unit in self.units:
            dist = math.sqrt((unit.x - mouse_x) ** 2 + (unit.y - mouse_y) ** 2)
            if dist < 15:
                clicked_unit = unit
                break

        # Delete mode
        if self.mode == Mode.DELETE and clicked_unit:
            self.units.remove(clicked_unit)
            if self.selected_unit and self.selected_unit.id == clicked_unit.id:
                self.selected_unit = None
            return

        # Waypoint mode
        if self.mode == Mode.WAYPOINT and self.selected_unit:
            if clicked_unit and clicked_unit.id == self.selected_unit.id:
                self.mode = Mode.PLACE
                self.selected_unit = None
            else:
                self.selected_unit.waypoints.append(Waypoint(mouse_x, mouse_y))
            return

        # Place or select mode
        if clicked_unit:
            self.selected_unit = clicked_unit
            self.mode = Mode.WAYPOINT
        else:
            new_unit = self.create_unit(mouse_x, mouse_y, self.selected_type)
            self.units.append(new_unit)

    def simulate_step(self):
        # Move units and detect enemies
        for unit in self.units:
            if unit.sunk:
                continue

            is_mission_killed = unit.hit_count >= math.ceil(
                WEAPON_KILL_MODEL[unit.damage_category]['aircraft'] * 0.5
            )

            # Check if unit has ammo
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

            # Ramming logic if out of ammo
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
                        self.add_log(f"[RAMMING] {unit.name} rams {target.name} - BOTH SHIPS DESTROYED")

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
                                id=pygame.time.get_ticks() + random.random(),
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
                # Missile impact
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
                    self.add_log(f"[SUNK] {missile.weapon} destroys {target.name} ({target.hit_count} total hits)")
                else:
                    remaining = hits_to_kill - hits_from_this_weapon
                    self.add_log(f"[HIT] {missile.weapon} strikes {target.name} ({remaining} more {missile.weapon_type} needed)")
            else:
                # Move missile
                move_distance = min(missile.speed, dist)
                missile.x += (dx / dist) * move_distance
                missile.y += (dy / dist) * move_distance

        # Remove missiles
        for i in reversed(missiles_to_remove):
            self.missiles.pop(i)

        # Check victory conditions
        us_alive = sum(1 for u in self.units if u.side == 'US' and not u.sunk)
        cn_alive = sum(1 for u in self.units if u.side == 'China' and not u.sunk)

        if us_alive == 0 or cn_alive == 0:
            self.simulating = False
            self.add_log("===============================")
            self.add_log("CHINA VICTORY" if us_alive == 0 else "US VICTORY")
            self.add_log("===============================")

    def draw_canvas(self, surface):
        # Draw ocean background
        surface.fill((13, 31, 45))

        # Draw grid
        grid_color = (26, 58, 74)
        for i in range(0, self.map_width, 100):
            pygame.draw.line(surface, grid_color, (i, 0), (i, self.map_height))
        for i in range(0, self.map_height, 100):
            pygame.draw.line(surface, grid_color, (0, i), (self.map_width, i))

        # Draw units
        for unit in self.units:
            # Draw waypoints
            if unit.waypoints and not unit.sunk:
                color_with_alpha = (*unit.color, 128)
                points = [(unit.x, unit.y)] + [(wp.x, wp.y) for wp in unit.waypoints]
                if len(points) >= 2:
                    pygame.draw.lines(surface, unit.color, False, points, 2)

                for i, wp in enumerate(unit.waypoints):
                    pygame.draw.circle(surface, unit.color, (int(wp.x), int(wp.y)), 5)
                    text = self.font_small.render(str(i + 1), True, (255, 255, 255))
                    surface.blit(text, (wp.x - 3, wp.y - 6))

            # Draw sunk units
            if unit.sunk:
                pygame.draw.circle(surface, (68, 68, 68), (int(unit.x), int(unit.y)), 6)
                pygame.draw.line(surface, (136, 136, 136),
                               (unit.x - 8, unit.y - 8), (unit.x + 8, unit.y + 8), 2)
                pygame.draw.line(surface, (136, 136, 136),
                               (unit.x + 8, unit.y - 8), (unit.x - 8, unit.y + 8), 2)
                text = self.font_small.render('SUNK', True, (136, 136, 136))
                surface.blit(text, (unit.x + 10, unit.y - 4))
                continue

            # Draw detection radius
            detection_radius = int(unit.detection / self.km_per_pixel)
            s = pygame.Surface((detection_radius * 2, detection_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*unit.color, 68), (detection_radius, detection_radius), detection_radius)
            surface.blit(s, (unit.x - detection_radius, unit.y - detection_radius))

            # Highlight selected unit
            if self.selected_unit and self.selected_unit.id == unit.id:
                pygame.draw.circle(surface, (255, 255, 0), (int(unit.x), int(unit.y)), 12, 3)

            # Draw unit icon
            if unit.type == 'submarine':
                points = [(unit.x - 8, unit.y), (unit.x, unit.y - 8),
                         (unit.x + 8, unit.y), (unit.x, unit.y + 8)]
                pygame.draw.polygon(surface, unit.color, points)
            elif unit.type == 'land':
                pygame.draw.rect(surface, unit.color, (unit.x - 6, unit.y - 6, 12, 12))
            else:
                pygame.draw.circle(surface, unit.color, (int(unit.x), int(unit.y)), 8)

            # Draw unit name and status
            text = self.font_small.render(unit.name, True, (255, 255, 255))
            surface.blit(text, (unit.x + 12, unit.y - 6))

            status_text = f"{unit.hit_count} hits" if unit.hit_count > 0 else "OK"
            status_color = (255, 170, 0) if unit.hit_count > 0 else (255, 255, 255)
            status = self.font_small.render(status_text, True, status_color)
            surface.blit(status, (unit.x + 12, unit.y + 4))

        # Draw missiles
        for missile in self.missiles:
            target = next((u for u in self.units if u.id == missile.target_id), None)
            if target:
                color = (0, 170, 255) if missile.side == 'US' else (255, 68, 68)
                pygame.draw.line(surface, color, (missile.from_x, missile.from_y),
                               (missile.x, missile.y), 2)
                pygame.draw.circle(surface, color, (int(missile.x), int(missile.y)), 3)

    def draw_ui(self, surface):
        # Sidebar background
        sidebar_rect = pygame.Rect(self.map_width, 0, self.sidebar_width, self.map_height)
        pygame.draw.rect(surface, (30, 30, 30), sidebar_rect)

        y_offset = 10

        # Unit Placement section
        text = self.font_medium.render("Unit Placement", True, (255, 255, 255))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 35

        unit_types_display = {
            'US_CARRIER': 'UC CVN',
            'US_DESTROYER': 'US DDG',
            'US_LAND_MISSILE': 'LRHW Launcher',
            'US_RADAR': 'AN/TPY-2 Radar',
            'CN_CARRIER': 'CN CVN',
            'CN_DESTROYER': 'CN DDG',
            'CN_LAND_MISSILE': 'DF-21D/26',
            'CN_RADAR': 'Type 305B Radar'
        }

        text = self.font_small.render(f"Selected: {unit_types_display[self.selected_type]}", True, (200, 200, 200))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 30

        # Mode display
        if self.mode == Mode.PLACE:
            text = self.font_small.render("Mode: Place units", True, (100, 255, 100))
            surface.blit(text, (self.map_width + 10, y_offset))
            y_offset += 20
            text = self.font_small.render("[D] Delete mode", True, (150, 150, 150))
            surface.blit(text, (self.map_width + 10, y_offset))
        elif self.mode == Mode.DELETE:
            text = self.font_small.render("Mode: DELETE", True, (255, 100, 100))
            surface.blit(text, (self.map_width + 10, y_offset))
            y_offset += 20
            text = self.font_small.render("[Esc] Exit delete", True, (150, 150, 150))
            surface.blit(text, (self.map_width + 10, y_offset))
        elif self.mode == Mode.WAYPOINT:
            text = self.font_small.render("Mode: Waypoints", True, (100, 255, 255))
            surface.blit(text, (self.map_width + 10, y_offset))
            y_offset += 20
            if self.selected_unit:
                text = self.font_small.render(f"Unit: {self.selected_unit.name}", True, (150, 150, 150))
                surface.blit(text, (self.map_width + 10, y_offset))
                y_offset += 20
            text = self.font_small.render("[Esc] Done", True, (150, 150, 150))
            surface.blit(text, (self.map_width + 10, y_offset))

        y_offset += 40

        # Simulation section
        pygame.draw.line(surface, (100, 100, 100), (self.map_width + 10, y_offset),
                        (self.map_width + self.sidebar_width - 10, y_offset))
        y_offset += 10

        text = self.font_medium.render("Simulation", True, (255, 255, 255))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 30

        status = "RUNNING" if self.simulating else "PAUSED"
        status_color = (100, 255, 100) if self.simulating else (255, 255, 100)
        text = self.font_small.render(f"Status: {status}", True, status_color)
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 25

        text = self.font_small.render(f"Time: {self.time}s", True, (200, 200, 200))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 25

        text = self.font_small.render(f"Speed: {self.sim_speed}x", True, (200, 200, 200))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 25

        text = self.font_small.render("[Space] Play/Pause", True, (150, 150, 150))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 20

        text = self.font_small.render("[R] Reset", True, (150, 150, 150))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 20

        text = self.font_small.render("[+/-] Speed", True, (150, 150, 150))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 40

        # Forces section
        pygame.draw.line(surface, (100, 100, 100), (self.map_width + 10, y_offset),
                        (self.map_width + self.sidebar_width - 10, y_offset))
        y_offset += 10

        text = self.font_medium.render("Forces", True, (255, 255, 255))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 30

        us_alive = sum(1 for u in self.units if u.side == 'US' and not u.sunk)
        us_sunk = sum(1 for u in self.units if u.side == 'US' and u.sunk)
        cn_alive = sum(1 for u in self.units if u.side == 'China' and not u.sunk)
        cn_sunk = sum(1 for u in self.units if u.side == 'China' and u.sunk)

        text = self.font_small.render("United States", True, (100, 150, 255))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 20

        text = self.font_small.render(f"Active: {us_alive} | Lost: {us_sunk}", True, (150, 150, 150))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 25

        text = self.font_small.render("China", True, (255, 100, 100))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 20

        text = self.font_small.render(f"Active: {cn_alive} | Lost: {cn_sunk}", True, (150, 150, 150))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 40

        # Combat Log section
        pygame.draw.line(surface, (100, 100, 100), (self.map_width + 10, y_offset),
                        (self.map_width + self.sidebar_width - 10, y_offset))
        y_offset += 10

        text = self.font_medium.render("Combat Log", True, (255, 255, 255))
        surface.blit(text, (self.map_width + 10, y_offset))
        y_offset += 30

        # Draw log entries
        log_start_y = y_offset
        max_log_height = self.map_height - log_start_y - 10

        for entry in self.log[-20:]:
            if y_offset > self.map_height - 30:
                break

            color = (200, 200, 200)
            if '[SUNK]' in entry:
                color = (255, 100, 100)
            elif '[RAMMING]' in entry:
                color = (200, 100, 255)
            elif '[INTERCEPT]' in entry:
                color = (100, 255, 100)
            elif '[MISS]' in entry:
                color = (120, 120, 120)
            elif '[HIT]' in entry:
                color = (255, 255, 100)
            elif 'VICTORY' in entry:
                color = (100, 255, 100)

            # Word wrap for long entries
            if len(entry) > 35:
                entry = entry[:35] + "..."

            text = self.font_small.render(entry, True, color)
            surface.blit(text, (self.map_width + 10, y_offset))
            y_offset += 18

    def reset(self):
        self.units = []
        self.missiles = []
        self.simulating = False
        self.time = 0
        self.log = []
        self.selected_unit = None
        self.mode = Mode.PLACE

    def run(self):
        running = True

        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        mouse_x, mouse_y = event.pos
                        if mouse_x < self.map_width:  # Click on map
                            self.handle_canvas_click(mouse_x, mouse_y)

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if self.units:
                            self.simulating = not self.simulating

                    elif event.key == pygame.K_r:
                        self.reset()

                    elif event.key == pygame.K_d:
                        if not self.simulating:
                            self.mode = Mode.DELETE if self.mode != Mode.DELETE else Mode.PLACE

                    elif event.key == pygame.K_ESCAPE:
                        if self.mode == Mode.DELETE or self.mode == Mode.WAYPOINT:
                            self.mode = Mode.PLACE
                            self.selected_unit = None

                    elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                        self.sim_speed = min(5, self.sim_speed + 1)

                    elif event.key == pygame.K_MINUS:
                        self.sim_speed = max(1, self.sim_speed - 1)

                    # Number keys for unit selection
                    elif event.key == pygame.K_1:
                        self.selected_type = 'US_CARRIER'
                    elif event.key == pygame.K_2:
                        self.selected_type = 'US_DESTROYER'
                    elif event.key == pygame.K_3:
                        self.selected_type = 'US_LAND_MISSILE'
                    elif event.key == pygame.K_4:
                        self.selected_type = 'US_RADAR'
                    elif event.key == pygame.K_5:
                        self.selected_type = 'CN_CARRIER'
                    elif event.key == pygame.K_6:
                        self.selected_type = 'CN_DESTROYER'
                    elif event.key == pygame.K_7:
                        self.selected_type = 'CN_LAND_MISSILE'
                    elif event.key == pygame.K_8:
                        self.selected_type = 'CN_RADAR'

            # Simulation step
            if self.simulating:
                self.frame_counter += 1
                frames_per_step = max(1, 60 // self.sim_speed)
                if self.frame_counter >= frames_per_step:
                    self.frame_counter = 0
                    self.time += 1
                    self.simulate_step()

            # Drawing
            canvas_surface = pygame.Surface((self.map_width, self.map_height))
            self.draw_canvas(canvas_surface)
            self.screen.blit(canvas_surface, (0, 0))

            self.draw_ui(self.screen)

            pygame.display.flip()
            self.clock.tick(60)  # 60 FPS

        pygame.quit()

if __name__ == "__main__":
    game = NavalWarGame()
    game.run()
