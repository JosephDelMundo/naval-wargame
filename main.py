"""
Naval Wargame Simulator
Entry point for the application.

This is a modern naval combat simulation game featuring:
- Sandbox mode for free play
- Predefined scenarios with strategic challenges
- Realistic weapon systems and unit capabilities
- Budget-based unit deployment system
- Dynamic window scaling

Run this file to start the game.
"""

import tkinter as tk
from game import NavalWarGame


def main():
    """Initialize and run the Naval Wargame Simulator."""
    root = tk.Tk()
    game = NavalWarGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
