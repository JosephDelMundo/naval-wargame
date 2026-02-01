"""
Data models and unit definitions for Naval Wargame Simulator.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum


@dataclass
class Weapon:
    """Represents a weapon system on a unit."""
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
    """Represents a waypoint for unit movement."""
    x: float
    y: float


@dataclass
class UnitTemplate:
    """Template for creating units with predefined characteristics."""
    name: str
    side: str
    type: str
    damage_category: str
    detection: int
    speed: int
    weapons: List[Dict]
    color: str
    logistics_cost: int = 0


@dataclass
class Unit:
    """Represents a military unit in the game."""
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
    scenario_unit: bool = False  # True if pre-placed by scenario, False if player-placed
    logistics_cost: int = 0  # Cost of this unit for budget tracking
    magazine_reload_timer: int = 0  # Timer for reloading entire magazine when empty


@dataclass
class Missile:
    """Represents a missile or projectile in flight."""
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
    """Game interaction modes."""
    PLACE = 'place'
    DELETE = 'delete'


# Unit type definitions with logistics costs
UNIT_TYPES = {
    'US_CARRIER': UnitTemplate(
        name='CVN (Nimitz/Ford Class)',
        side='US',
        type='surface',
        damage_category='carrier',
        detection=1200,  # Matches F/A-18E/F combat radius with AEW support
        speed=30,
        weapons=[
            {'name': 'F/A-18E/F', 'range': 1200, 'count': 48, 'reload': 0, 'type': 'aircraft'},
            {'name': 'RIM-162 ESSM', 'range': 50, 'count': 32, 'reload': 10, 'type': 'sam'}
        ],
        color='#0066cc',
        logistics_cost=150
    ),
    'US_DESTROYER': UnitTemplate(
        name='DDG (Arleigh Burke)',
        side='US',
        type='surface',
        damage_category='destroyer',
        detection=500,  # AN/SPY-1 radar range for surface targets
        speed=30,
        weapons=[
            {'name': 'SM-6', 'range': 370, 'count': 40, 'reload': 15, 'type': 'sam'},
            {'name': 'Tomahawk', 'range': 2500, 'count': 56, 'reload': 0, 'type': 'cruise'},
            {'name': 'Harpoon', 'range': 220, 'count': 8, 'reload': 0, 'type': 'ashm'}
        ],
        color='#0066cc',
        logistics_cost=60
    ),
    'US_SUBMARINE': UnitTemplate(
        name='SSN (Virginia Class)',
        side='US',
        type='submarine',
        damage_category='submarine',
        detection=300,  # Advanced sonar detection range
        speed=25,
        weapons=[
            {'name': 'Mk 48 Torpedo', 'range': 50, 'count': 24, 'reload': 20, 'type': 'torpedo'},
            {'name': 'Tomahawk', 'range': 2500, 'count': 12, 'reload': 0, 'type': 'cruise'}
        ],
        color='#004d99',
        logistics_cost=75
    ),
    'US_LAND_MISSILE': UnitTemplate(
        name='LRHW (Hypersonic)',
        side='US',
        type='land',
        damage_category='land',
        detection=2800,  # Satellite/network targeting for hypersonic missiles
        speed=0,
        weapons=[
            {'name': 'LRHW', 'range': 2800, 'count': 4, 'reload': 0, 'type': 'hypersonic'}
        ],
        color='#003366',
        logistics_cost=50
    ),
    'US_RADAR': UnitTemplate(
        name='AN/TPY-2 Radar',
        side='US',
        type='land',
        damage_category='land',
        detection=3000,  # Long-range ballistic missile detection
        speed=0,
        weapons=[],
        color='#0099ff',
        logistics_cost=25
    ),
    'CN_CARRIER': UnitTemplate(
        name='Type 003 Fujian',
        side='China',
        type='surface',
        damage_category='carrier',
        detection=1000,  # Matches J-15/J-35 combat radius
        speed=30,
        weapons=[
            {'name': 'J-15/J-35', 'range': 1000, 'count': 40, 'reload': 0, 'type': 'aircraft'},
            {'name': 'HQ-10', 'range': 12, 'count': 24, 'reload': 8, 'type': 'sam'}
        ],
        color='#cc0000',
        logistics_cost=140
    ),
    'CN_DESTROYER': UnitTemplate(
        name='Type 055',
        side='China',
        type='surface',
        damage_category='destroyer',
        detection=600,  # Type 346B AESA radar range
        speed=30,
        weapons=[
            {'name': 'HQ-9B', 'range': 300, 'count': 64, 'reload': 12, 'type': 'sam'},
            {'name': 'YJ-18', 'range': 540, 'count': 16, 'reload': 0, 'type': 'ashm'},
            {'name': 'YJ-21', 'range': 1500, 'count': 16, 'reload': 0, 'type': 'hypersonic'}
        ],
        color='#cc0000',
        logistics_cost=65
    ),
    'CN_SUBMARINE': UnitTemplate(
        name='Type 093B',
        side='China',
        type='submarine',
        damage_category='submarine',
        detection=280,  # Advanced sonar detection
        speed=22,
        weapons=[
            {'name': 'Yu-6 Torpedo', 'range': 50, 'count': 20, 'reload': 25, 'type': 'torpedo'},
            {'name': 'YJ-18 VLS', 'range': 540, 'count': 6, 'reload': 0, 'type': 'ashm'}
        ],
        color='#990000',
        logistics_cost=70
    ),
    'CN_LAND_MISSILE': UnitTemplate(
        name='DF-21D/DF-26',
        side='China',
        type='land',
        damage_category='land',
        detection=1500,  # Network-centric warfare detection range
        speed=0,
        weapons=[
            {'name': 'DF-21D', 'range': 1500, 'count': 6, 'reload': 0, 'type': 'ballistic'},
            {'name': 'DF-26', 'range': 4000, 'count': 4, 'reload': 0, 'type': 'ballistic'}
        ],
        color='#660000',
        logistics_cost=45
    ),
    'CN_RADAR': UnitTemplate(
        name='Type 305B Radar',
        side='China',
        type='land',
        damage_category='land',
        detection=2500,  # Over-the-horizon radar detection
        speed=0,
        weapons=[],
        color='#ff3333',
        logistics_cost=20
    )
}
