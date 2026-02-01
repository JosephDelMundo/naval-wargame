"""
Predefined scenarios for Naval Wargame Simulator.
"""

SCENARIOS = {
    'Chinese Scenarios': {
        'South China Sea Standoff': {
            'description': 'US carrier group faces Chinese fleet near disputed islands',
            'player_side': 'US',
            'budget': 300,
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
            'budget': 350,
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
            'budget': 275,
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
