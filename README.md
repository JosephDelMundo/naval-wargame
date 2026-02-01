# Naval Wargame Simulator

A modern naval combat simulation game featuring realistic weapon systems, network-centric warfare, and strategic scenario-based gameplay.

![Naval Wargame](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Features

### Game Modes
- **Sandbox Mode**: Free play mode with unlimited budget and unit placement
- **Scenario Mode**: Pre-designed scenarios with strategic challenges and budget constraints
  - 6 scenarios featuring US and Chinese forces
  - 3 difficulty levels (Easy, Medium, Hard) based on enemy force value

### Combat Systems
- **Network-Centric Warfare**: Units share detection data across friendly forces for cooperative engagement
- **Magazine Reload System**: Units reload entire magazines when depleted (reload time based on unit cost)
- **Realistic Weapon Systems**:
  - Aircraft (F/A-18E/F, J-15/J-35)
  - Surface-to-Air Missiles (SM-6, HQ-9B, ESSM, HQ-10)
  - Anti-Ship Missiles (Harpoon, YJ-18)
  - Cruise Missiles (Tomahawk)
  - Hypersonic Missiles (LRHW, YJ-21)
  - Ballistic Missiles (DF-21D, DF-26)
  - Torpedoes (Mk 48, Yu-6)

### Unit Types

#### US Forces
- **CVN (Nimitz/Ford Class)**: Aircraft carrier with F/A-18E/F fighters
- **DDG (Arleigh Burke)**: Destroyer with SM-6, Tomahawk, and Harpoon missiles
- **SSN (Virginia Class)**: Submarine with torpedoes and Tomahawk missiles
- **LRHW Launcher**: Hypersonic missile battery
- **AN/TPY-2 Radar**: Long-range detection system

#### Chinese Forces
- **Type 003 Fujian**: Aircraft carrier with J-15/J-35 fighters
- **Type 055 Destroyer**: Advanced destroyer with HQ-9B SAMs and YJ-21 hypersonics
- **Type 093B Submarine**: Attack submarine with torpedoes and cruise missiles
- **DF-21D/DF-26**: Anti-ship ballistic missile system
- **Type 305B Radar**: Over-the-horizon detection system

### Gameplay Features
- **RTS-Style Controls**: StarCraft-like unit selection and waypoint queuing
  - Left-click to select units
  - Right-click to set waypoints
  - Shift + Right-click to queue multiple waypoints
- **Dynamic Detection Ranges**: Realistic sensor ranges based on actual military systems
- **Budget System**: Strategic resource management in scenario mode
- **Real-Time Simulation**: Adjustable simulation speed (1x-5x)
- **Detailed Combat Log**: Track all engagements, hits, intercepts, and kills
- **Landmass Terrain**: Strategic positioning around islands and coastlines

### Map Scale
- Map represents 2400 km × 1600 km of ocean
- Realistic weapon ranges scaled to map (500 km distance scale)
- Dynamic window resizing with coordinate system preservation

## Requirements

- Python 3.8 or higher
- tkinter (usually included with Python)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/naval-wargame.git
cd naval-wargame
```

2. Run the game:
```bash
python main.py
```

## How to Play

### Main Menu
- **Sandbox Mode**: Unlimited resources, place any units
- **Scenarios**: Choose from 6 pre-designed scenarios with budget constraints

### Controls
- **Left-click**: Select unit or place new unit
- **Right-click**: Set waypoint for selected unit
- **Shift + Right-click**: Queue additional waypoint
- **D**: Toggle delete mode
- **Space**: Play/Pause simulation
- **R**: Reset game
- **M**: Return to main menu
- **ESC**: Deselect unit / Exit mode / Pause menu
- **+/-**: Adjust simulation speed

### Strategy Tips
- Use radar units to extend detection range for your fleet
- Network-centric warfare allows units to fire at targets detected by allies
- Manage ammunition carefully - magazine reloads take time
- Position units strategically around terrain features
- Submarines have limited detection but are hard to detect
- Aircraft carriers provide powerful long-range strike capability
- Layer defenses with SAM-equipped ships to intercept incoming missiles

## Project Structure

```
naval-wargame/
├── main.py           # Entry point
├── game.py           # Main game logic and UI
├── models.py         # Data models and unit definitions
├── constants.py      # Game constants and configuration
├── scenarios.py      # Predefined scenarios
└── README.md         # This file
```

## Combat Mechanics

### Detection
- Each unit has a detection range based on its sensors
- Detected enemies are shared across all friendly units (network-centric warfare)
- Units can fire at any enemy detected by friendly forces

### Weapon Systems
- Each weapon has range, ammunition count, and reload time
- Individual weapons reload independently
- When all weapons are empty, the unit enters magazine reload
- Magazine reload time = unit logistics cost (cheaper units reload faster)

### Damage Model
- Different weapons require different numbers of hits to destroy targets
- Carriers are the most resilient, submarines the most vulnerable
- SAM-equipped units can intercept incoming missiles
- Hit probability varies by weapon type

### Victory Conditions
- Eliminate all enemy units to win
- Scenario mode includes strategic objectives and budget constraints

## License

This project is licensed under the MIT License - feel free to use and modify as you wish.

## Credits

Developed with Claude AI assistance.

## Future Enhancements

Potential features for future development:
- Save/Load game state
- Custom scenario editor
- Multiplayer support
- Additional unit types and nations
- Weather and environmental effects
- Mission objectives beyond unit elimination
