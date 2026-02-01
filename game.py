"""
Main game logic for Naval Wargame Simulator.
"""

import tkinter as tk
import math
import random
from typing import List, Optional

from constants import *
from models import Unit, Missile, Waypoint, Mode, UNIT_TYPES, Weapon
from scenarios import SCENARIOS


class NavalWarGame:
    """Main game class that manages the naval wargame simulation."""

    def __init__(self, root):
        self.root = root
        self.root.title("Naval Wargame Simulator")

        # Set initial window size and minimum size
        self.root.geometry(INITIAL_WINDOW_SIZE)
        self.root.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)

        # Map settings (base dimensions for coordinate system)
        self.base_width = BASE_WIDTH
        self.base_height = BASE_HEIGHT
        self.km_per_pixel = KM_PER_PIXEL

        # Current canvas dimensions (will be updated on resize)
        self.canvas_width = BASE_WIDTH
        self.canvas_height = BASE_HEIGHT

        # Game state
        self.units: List[Unit] = []
        self.missiles: List[Missile] = []
        self.selected_type = 'US_CARRIER'
        self.simulating = False
        self.sim_speed = DEFAULT_SIM_SPEED
        self.time = 0
        self.log: List[str] = []
        self.selected_unit: Optional[Unit] = None
        self.mode = Mode.PLACE

        # Budget system for scenarios
        self.budget = None
        self.budget_spent = 0
        self.player_side = None
        self.difficulty = 'Medium'  # Easy, Medium, or Hard

        # Landmasses for scenarios
        self.landmasses = []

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
        """Display the main menu."""
        for widget in self.root.winfo_children():
            widget.destroy()

        self.animation_running = False

        menu_frame = tk.Frame(self.root, bg=COLOR_BG)
        menu_frame.pack(fill=tk.BOTH, expand=True)

        title_frame = tk.Frame(menu_frame, bg=COLOR_BG)
        title_frame.pack(pady=80)

        tk.Label(title_frame, text="NAVAL WARGAME", bg=COLOR_BG, fg='white',
                font=('Arial', 48, 'bold')).pack()
        tk.Label(title_frame, text="SIMULATOR", bg=COLOR_BG, fg='#6699ff',
                font=('Arial', 32, 'bold')).pack()

        tk.Label(menu_frame, text="Modern Naval Combat Simulation", bg=COLOR_BG, fg='#aaaaaa',
                font=('Arial', 14)).pack(pady=10)

        button_frame = tk.Frame(menu_frame, bg=COLOR_BG)
        button_frame.pack(pady=50)

        tk.Button(
            button_frame,
            text="SANDBOX MODE",
            command=self.enter_sandbox_mode,
            bg='#3366cc',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=25,
            height=2,
            cursor='hand2'
        ).pack(pady=10)

        tk.Button(
            button_frame,
            text="SCENARIOS",
            command=self.enter_scenarios_mode,
            bg='#cc6633',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=25,
            height=2,
            cursor='hand2'
        ).pack(pady=10)

        tk.Button(
            button_frame,
            text="EXIT",
            command=self.root.quit,
            bg='#cc3333',
            fg='white',
            font=('Arial', 16, 'bold'),
            width=25,
            height=2,
            cursor='hand2'
        ).pack(pady=10)

        tk.Label(menu_frame, text="Use arrow keys or mouse to navigate", bg=COLOR_BG, fg='#666666',
                font=('Arial', 10)).pack(side=tk.BOTTOM, pady=20)

    def enter_sandbox_mode(self):
        """Enter sandbox mode (free play)."""
        for widget in self.root.winfo_children():
            widget.destroy()

        self.units = []
        self.missiles = []
        self.simulating = False
        self.time = 0
        self.log = []
        self.selected_unit = None
        self.mode = Mode.PLACE
        self.budget = None
        self.budget_spent = 0
        self.player_side = None
        self.landmasses = []

        self.root.geometry(GAME_WINDOW_SIZE)

        self.setup_ui()
        self.update_unit_selection()
        self.update_budget_display()

        self.animation_running = True
        self.animate()

    def enter_scenarios_mode(self):
        """Enter scenarios mode - show scenario selection."""
        for widget in self.root.winfo_children():
            widget.destroy()

        self.units = []
        self.missiles = []
        self.simulating = False
        self.time = 0
        self.log = []
        self.selected_unit = None
        self.mode = Mode.PLACE
        self.budget = None
        self.budget_spent = 0
        self.player_side = None
        self.landmasses = []

        self.root.geometry(GAME_WINDOW_SIZE)

        self.setup_ui()

        self.animation_running = True
        self.animate()

        self.root.after(100, self.show_scenario_dialog)

    def setup_ui(self):
        """Setup the game UI components."""
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(
            main_frame,
            bg=COLOR_BG,
            highlightthickness=0
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.canvas.bind('<Button-1>', self.on_canvas_click)
        self.canvas.bind('<Button-3>', self.on_canvas_right_click)  # Right-click for waypoints

        sidebar = tk.Frame(main_frame, bg='#1e1e1e', width=300)
        sidebar.pack(side=tk.RIGHT, fill=tk.BOTH)
        sidebar.pack_propagate(False)

        budget_frame = tk.Frame(sidebar, bg='#1e1e1e')
        budget_frame.pack(fill=tk.X, padx=10, pady=(10, 0))

        self.budget_label = tk.Label(budget_frame, text="", bg='#1e1e1e', fg='#66ff66',
                                     font=('Arial', 11, 'bold'))
        self.budget_label.pack()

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

        self.mode_label = tk.Label(sidebar, text="Mode: Place units", bg='#1e1e1e', fg='#66ff66', font=('Arial', 10, 'bold'))
        self.mode_label.pack(pady=5)

        btn_frame = tk.Frame(sidebar, bg='#1e1e1e')
        btn_frame.pack(fill=tk.X, padx=10)

        self.delete_btn = tk.Button(btn_frame, text="Delete Mode [D]", command=self.toggle_delete_mode, bg='#cc3333', fg='white')
        self.delete_btn.pack(fill=tk.X, pady=2)

        tk.Button(btn_frame, text="Load Scenario", command=self.show_scenario_dialog, bg='#3366cc', fg='white', font=('Arial', 9, 'bold')).pack(fill=tk.X, pady=2)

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

        forces_frame = tk.LabelFrame(sidebar, text="Forces", bg='#1e1e1e', fg='white', padx=10, pady=10)
        forces_frame.pack(fill=tk.X, padx=10, pady=10)

        self.us_label = tk.Label(forces_frame, text="US: Active: 0 | Lost: 0", bg='#1e1e1e', fg='#6699ff', font=('Arial', 9))
        self.us_label.pack()

        self.cn_label = tk.Label(forces_frame, text="China: Active: 0 | Lost: 0", bg='#1e1e1e', fg='#ff6666', font=('Arial', 9))
        self.cn_label.pack()

        log_frame = tk.LabelFrame(sidebar, text="Combat Log", bg='#1e1e1e', fg='white', padx=5, pady=5)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.log_text = tk.Text(log_frame, height=20, bg='#0a0a0a', fg='#cccccc', font=('Courier', 8), state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(self.log_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.log_text.yview)

        self.root.bind('<space>', lambda e: self.toggle_simulation())
        self.root.bind('r', lambda e: self.reset())
        self.root.bind('d', lambda e: self.toggle_delete_mode())
        self.root.bind('m', lambda e: self.show_main_menu())
        self.root.bind('<Escape>', lambda e: self.handle_escape())
        self.root.bind('<plus>', lambda e: self.change_speed(1))
        self.root.bind('<minus>', lambda e: self.change_speed(-1))

    def add_log(self, message: str):
        """Add a message to the combat log."""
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

    def create_unit(self, x: float, y: float, unit_type: str, scenario_unit: bool = False) -> Unit:
        """Create a unit from a template.

        Args:
            x, y: Position coordinates
            unit_type: Type of unit to create
            scenario_unit: True if this is a pre-placed scenario unit, False if player-placed
        """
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
            weapons=weapons,
            scenario_unit=scenario_unit,
            logistics_cost=template.logistics_cost
        )
        return unit

    def screen_to_game_coords(self, screen_x, screen_y):
        """Convert screen coordinates to game coordinates."""
        game_x = (screen_x / self.canvas_width) * self.base_width
        game_y = (screen_y / self.canvas_height) * self.base_height
        return game_x, game_y

    def game_to_screen_coords(self, game_x, game_y):
        """Convert game coordinates to screen coordinates."""
        screen_x = (game_x / self.base_width) * self.canvas_width
        screen_y = (game_y / self.base_height) * self.canvas_height
        return screen_x, screen_y

    def scale_value(self, value):
        """Scale a value based on current window size."""
        scale = ((self.canvas_width / self.base_width) + (self.canvas_height / self.base_height)) / 2
        return value * scale

    def on_canvas_click(self, event):
        """Handle left-click on canvas - select units or place new units."""
        if self.simulating:
            return

        x, y = self.screen_to_game_coords(event.x, event.y)

        clicked_unit = None
        for unit in self.units:
            dist = math.sqrt((unit.x - x) ** 2 + (unit.y - y) ** 2)
            if dist < CLICK_RADIUS:
                clicked_unit = unit
                break

        # Delete mode
        if self.mode == Mode.DELETE and clicked_unit:
            # Don't allow deleting scenario units
            if clicked_unit.scenario_unit:
                self.add_log(f"Cannot delete scenario unit: {clicked_unit.name}")
                return

            # Refund budget for player-placed units
            if self.budget is not None and not clicked_unit.scenario_unit:
                self.budget_spent -= clicked_unit.logistics_cost
                self.update_budget_display()
                self.add_log(f"Refunded {clicked_unit.logistics_cost} points for {clicked_unit.name}")

            self.units.remove(clicked_unit)
            if self.selected_unit and self.selected_unit.id == clicked_unit.id:
                self.selected_unit = None
            self.draw_canvas()
            return

        # Select unit or deselect
        if clicked_unit:
            self.selected_unit = clicked_unit
            self.update_mode_display()
            self.draw_canvas()
        else:
            # Place new unit if no unit clicked
            if self.mode != Mode.DELETE:
                unit_type = self.unit_var.get()

                if self.player_side:
                    template = UNIT_TYPES[unit_type]
                    if template.side != self.player_side:
                        self.add_log(f"Cannot place enemy units! You control {self.player_side} forces.")
                        return

                if self.budget is not None:
                    template = UNIT_TYPES[unit_type]
                    cost = template.logistics_cost
                    if self.budget_spent + cost > self.budget:
                        self.add_log(f"Insufficient budget! Need {cost}, have {self.budget - self.budget_spent} remaining.")
                        return

                new_unit = self.create_unit(x, y, unit_type)
                self.units.append(new_unit)

                if self.budget is not None:
                    self.budget_spent += UNIT_TYPES[unit_type].logistics_cost
                    self.update_budget_display()

                self.draw_canvas()

    def on_canvas_right_click(self, event):
        """Handle right-click on canvas - set waypoints for selected unit (RTS-style)."""
        if self.simulating or not self.selected_unit:
            return

        x, y = self.screen_to_game_coords(event.x, event.y)

        # Check if Shift key is held (for queuing waypoints)
        shift_held = (event.state & 0x0001) != 0  # Shift key mask

        if shift_held:
            # Queue waypoint - add to existing waypoints
            self.selected_unit.waypoints.append(Waypoint(x, y))
            self.add_log(f"Waypoint queued for {self.selected_unit.name} (+Shift)")
        else:
            # Replace waypoints - clear existing and add new
            self.selected_unit.waypoints = [Waypoint(x, y)]
            self.selected_unit.current_waypoint = 0
            self.add_log(f"Waypoint set for {self.selected_unit.name}")

        self.draw_canvas()

    def toggle_delete_mode(self):
        """Toggle delete mode on/off."""
        if not self.simulating:
            self.mode = Mode.DELETE if self.mode != Mode.DELETE else Mode.PLACE
            self.update_mode_display()

    def handle_escape(self):
        """Handle Escape key press - context sensitive."""
        if self.paused:
            self.hide_pause_menu()
        elif self.mode == Mode.DELETE:
            self.exit_mode()
        elif self.selected_unit:
            # Deselect unit
            self.selected_unit = None
            self.update_mode_display()
            self.draw_canvas()
        else:
            self.show_pause_menu()

    def exit_mode(self):
        """Exit the current mode and return to place mode."""
        if self.mode == Mode.DELETE:
            self.mode = Mode.PLACE
            self.selected_unit = None
            self.update_mode_display()
            self.draw_canvas()

    def show_pause_menu(self):
        """Show the pause menu overlay."""
        if self.paused or not hasattr(self, 'canvas') or not self.canvas:
            return

        was_simulating = self.simulating
        self.simulating = False
        self.paused = True

        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        self.pause_overlay = tk.Frame(self.canvas, bg='#1a1a1a', bd=0)
        self.pause_overlay.place(x=0, y=0, width=canvas_width, height=canvas_height)

        content_frame = tk.Frame(self.pause_overlay, bg='#2a2a2a', bd=3, relief=tk.RAISED)
        content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(content_frame, text="PAUSED", bg='#2a2a2a', fg='white',
                font=('Arial', 36, 'bold')).pack(pady=30, padx=80)

        button_frame = tk.Frame(content_frame, bg='#2a2a2a')
        button_frame.pack(pady=20, padx=40)

        tk.Button(
            button_frame,
            text="RESUME",
            command=lambda: self.resume_from_pause(was_simulating),
            bg='#33cc33',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=20,
            height=2,
            cursor='hand2'
        ).pack(pady=8)

        tk.Button(
            button_frame,
            text="RETURN TO MENU",
            command=self.return_to_menu_from_pause,
            bg='#cc6633',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=20,
            height=2,
            cursor='hand2'
        ).pack(pady=8)

        tk.Button(
            button_frame,
            text="EXIT GAME",
            command=self.root.quit,
            bg='#cc3333',
            fg='white',
            font=('Arial', 14, 'bold'),
            width=20,
            height=2,
            cursor='hand2'
        ).pack(pady=8)

        tk.Label(content_frame, text="Press ESC to resume", bg='#2a2a2a', fg='#888888',
                font=('Arial', 10)).pack(pady=(10, 20))

    def resume_from_pause(self, was_simulating):
        """Resume from pause menu."""
        self.simulating = was_simulating
        self.hide_pause_menu()

    def hide_pause_menu(self):
        """Hide the pause menu overlay."""
        if self.pause_overlay:
            self.pause_overlay.destroy()
            self.pause_overlay = None
        self.paused = False

    def return_to_menu_from_pause(self):
        """Return to main menu from pause menu."""
        self.hide_pause_menu()
        self.show_main_menu()

    def update_mode_display(self):
        """Update the mode display label."""
        if self.mode == Mode.PLACE:
            if self.selected_unit:
                self.mode_label.config(text=f"Selected: {self.selected_unit.name}", fg='#66ffff')
            else:
                self.mode_label.config(text="Mode: Place units", fg='#66ff66')
            self.delete_btn.config(text="Delete Mode [D]", bg='#cc3333')
        elif self.mode == Mode.DELETE:
            self.mode_label.config(text="Mode: DELETE", fg='#ff6666')
            self.delete_btn.config(text="Exit Delete [Esc]", bg='#ff6666')

    def toggle_simulation(self):
        """Toggle the simulation on/off."""
        if self.units:
            self.simulating = not self.simulating
            if self.simulating:
                self.sim_status_label.config(text="Status: RUNNING", fg='#66ff66')
                self.play_btn.config(text="Pause [Space]")
            else:
                self.sim_status_label.config(text="Status: PAUSED", fg='#ffff66')
                self.play_btn.config(text="Play [Space]")

    def change_speed(self, delta):
        """Change the simulation speed."""
        self.sim_speed = max(MIN_SIM_SPEED, min(MAX_SIM_SPEED, self.sim_speed + delta))
        self.speed_label.config(text=f"Speed: {self.sim_speed}x")

    def reset(self):
        """Reset the game state.

        In scenario mode: Only removes player-placed units and refunds budget.
        In sandbox mode: Removes all units.
        """
        if self.budget is not None:
            # Scenario mode: only remove player-placed units
            player_units = [u for u in self.units if not u.scenario_unit]

            # Refund budget for all player units
            total_refund = sum(u.logistics_cost for u in player_units if not u.sunk)
            if total_refund > 0:
                self.add_log(f"Reset: Refunded {total_refund} logistics points")

            # Remove only player-placed units
            self.units = [u for u in self.units if u.scenario_unit]

            # Reset scenario units to their original state
            for unit in self.units:
                unit.sunk = False
                unit.hit_count = 0
                unit.hits_by_weapon = {}
                unit.current_waypoint = 0
                unit.magazine_reload_timer = 0
                # Reset weapon counts
                for weapon in unit.weapons:
                    weapon.current_count = weapon.count
                    weapon.reload_timer = 0
        else:
            # Sandbox mode: remove all units
            self.units = []

        self.missiles = []
        self.simulating = False
        self.time = 0
        self.selected_unit = None
        self.mode = Mode.PLACE
        self.budget_spent = 0
        self.update_budget_display()
        self.sim_status_label.config(text="Status: PAUSED", fg='#ffff66')
        self.play_btn.config(text="Play [Space]")
        self.update_mode_display()
        self.draw_canvas()

    def show_scenario_dialog(self):
        """Show dialog to select and load a scenario."""
        if self.simulating:
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Load Scenario")
        dialog.geometry("550x480")
        dialog.configure(bg='#1e1e1e')
        dialog.transient(self.root)
        dialog.grab_set()

        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        tk.Label(dialog, text="Select a Scenario", bg='#1e1e1e', fg='white',
                font=('Arial', 14, 'bold')).pack(pady=10)

        # Difficulty selector
        difficulty_frame = tk.Frame(dialog, bg='#1e1e1e')
        difficulty_frame.pack(pady=5)

        tk.Label(difficulty_frame, text="Difficulty:", bg='#1e1e1e', fg='white',
                font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)

        difficulty_var = tk.StringVar(value='Medium')

        difficulties = [
            ('Easy', '1.0x enemy value', '#66ff66'),
            ('Medium', '0.75x enemy value', '#ffaa00'),
            ('Hard', '0.5x enemy value', '#ff6666')
        ]

        for diff_name, diff_desc, color in difficulties:
            rb = tk.Radiobutton(
                difficulty_frame,
                text=f"{diff_name} ({diff_desc})",
                variable=difficulty_var,
                value=diff_name,
                bg='#1e1e1e',
                fg=color,
                selectcolor='#333333',
                activebackground='#2e2e2e',
                activeforeground=color,
                font=('Arial', 9)
            )
            rb.pack(side=tk.LEFT, padx=5)

        desc_label = tk.Label(dialog, text="", bg='#1e1e1e', fg='#aaaaaa',
                             font=('Arial', 9), wraplength=500, justify=tk.LEFT)
        desc_label.pack(pady=5)

        main_frame = tk.Frame(dialog, bg='#1e1e1e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        selected_scenario = {'category': None, 'name': None}

        def update_description(category, name):
            selected_scenario['category'] = category
            selected_scenario['name'] = name
            desc = SCENARIOS[category][name]['description']
            desc_label.config(text=desc)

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

        button_frame = tk.Frame(dialog, bg='#1e1e1e')
        button_frame.pack(pady=10)

        def load_selected():
            if selected_scenario['category'] and selected_scenario['name']:
                self.difficulty = difficulty_var.get()
                self.load_scenario(selected_scenario['category'], selected_scenario['name'])
                dialog.destroy()

        tk.Button(button_frame, text="Load Scenario", command=load_selected,
                 bg='#33cc33', fg='white', font=('Arial', 10, 'bold'),
                 width=15).pack(side=tk.LEFT, padx=5)

        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                 bg='#666666', fg='white', font=('Arial', 10),
                 width=15).pack(side=tk.LEFT, padx=5)

    def update_budget_display(self):
        """Update the budget display label."""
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
        """Load a predefined scenario with difficulty-based budget."""
        self.reset()

        scenario = SCENARIOS[category][scenario_name]

        self.player_side = scenario.get('player_side', None)
        self.landmasses = scenario.get('landmasses', [])

        # Calculate enemy unit value
        enemy_unit_value = 0
        for unit_data in scenario['units']:
            unit = self.create_unit(unit_data['x'], unit_data['y'], unit_data['type'], scenario_unit=True)

            if unit_data.get('waypoints'):
                for wp_coords in unit_data['waypoints']:
                    unit.waypoints.append(Waypoint(wp_coords[0], wp_coords[1]))

            self.units.append(unit)
            enemy_unit_value += unit.logistics_cost

        # Set budget based on difficulty
        difficulty_multipliers = {
            'Easy': 1.0,
            'Medium': 0.75,
            'Hard': 0.5
        }
        multiplier = difficulty_multipliers.get(self.difficulty, 0.75)
        self.budget = int(enemy_unit_value * multiplier)
        self.budget_spent = 0

        self.update_budget_display()

        self.add_log(f"Loaded scenario: {scenario_name}")
        self.add_log(f"Description: {scenario['description']}")
        if self.player_side:
            self.add_log(f"You control: {self.player_side} forces")
            self.add_log(f"Difficulty: {self.difficulty}")
            self.add_log(f"Enemy force value: {enemy_unit_value} points")
            self.add_log(f"Your budget: {self.budget} points ({int(multiplier*100)}%)")
        self.add_log("-" * 40)

        self.update_unit_selection()
        self.draw_canvas()

    def update_unit_selection(self):
        """Update available units based on player side."""
        if self.player_side:
            for rb, unit_type in self.unit_radio_buttons:
                template = UNIT_TYPES[unit_type]
                if template.side != self.player_side:
                    rb.config(state=tk.DISABLED, fg='#666666')
                else:
                    rb.config(state=tk.NORMAL, fg='white')

            for rb, unit_type in self.unit_radio_buttons:
                template = UNIT_TYPES[unit_type]
                if template.side == self.player_side:
                    self.unit_var.set(unit_type)
                    break
        else:
            for rb, unit_type in self.unit_radio_buttons:
                rb.config(state=tk.NORMAL, fg='white')

    def simulate_step(self):
        """Execute one step of the simulation with network-centric warfare."""
        # First pass: Build shared detection networks for each side
        us_detected = set()  # All enemies detected by US forces
        cn_detected = set()  # All enemies detected by Chinese forces

        for unit in self.units:
            if unit.sunk:
                continue

            # Each unit detects enemies independently
            unit.detected = []
            for target in self.units:
                if target.sunk or target.side == unit.side:
                    continue
                dist = math.sqrt((unit.x - target.x) ** 2 + (unit.y - target.y) ** 2) * self.km_per_pixel
                if dist <= unit.detection:
                    unit.detected.append(target.id)

                    # Add to side's shared detection network
                    if unit.side == 'US':
                        us_detected.add(target.id)
                    else:
                        cn_detected.add(target.id)

        # Second pass: Movement, combat, and networked targeting
        for unit in self.units:
            if unit.sunk:
                continue

            is_mission_killed = unit.hit_count >= math.ceil(
                WEAPON_KILL_MODEL[unit.damage_category]['aircraft'] * 0.5
            )

            has_ammo = any(w.current_count > 0 for w in unit.weapons)

            # Movement along waypoints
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

            for weapon in unit.weapons:
                if weapon.reload_timer > 0:
                    weapon.reload_timer -= 1

            # Magazine reload system: when all weapons are empty, reload entire magazine
            if unit.weapons:  # Only for units with weapons
                all_weapons_empty = all(w.current_count == 0 for w in unit.weapons)

                if all_weapons_empty and unit.magazine_reload_timer == 0:
                    # Start magazine reload (cheaper units reload faster)
                    unit.magazine_reload_timer = unit.logistics_cost
                    self.add_log(f"[RELOAD] {unit.name} starting magazine reload ({unit.logistics_cost}s)")

                if unit.magazine_reload_timer > 0:
                    unit.magazine_reload_timer -= 1
                    if unit.magazine_reload_timer == 0:
                        # Magazine reload complete - refill all weapons
                        for weapon in unit.weapons:
                            weapon.current_count = weapon.count
                            weapon.reload_timer = 0
                        self.add_log(f"[RELOAD] {unit.name} magazine reload complete")
                        has_ammo = True  # Update has_ammo flag after reload

            # Get network-shared target list for this unit's side
            network_detected = us_detected if unit.side == 'US' else cn_detected

            # Ramming logic (only for own detections, and not while reloading magazine)
            if not has_ammo and unit.magazine_reload_timer == 0 and unit.detected and unit.type != 'land' and not is_mission_killed:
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

            # Networked targeting: can fire at any enemy detected by friendly forces
            # Cannot fire while magazine is reloading
            if network_detected and not is_mission_killed and has_ammo and unit.magazine_reload_timer == 0:
                # Prioritize own detections, then use network data
                target_id = None
                if unit.detected:
                    target_id = unit.detected[0]  # Prioritize own sensors
                else:
                    target_id = next(iter(network_detected))  # Use network target

                target = next((u for u in self.units if u.id == target_id), None)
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

                            # Log whether this was own detection or network targeting
                            if target_id in unit.detected:
                                self.add_log(f"[LAUNCH] {unit.name} fires {weapon.name} at {target.name}")
                            else:
                                self.add_log(f"[NETWORK] {unit.name} fires {weapon.name} at {target.name} (network target)")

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

        for i in reversed(missiles_to_remove):
            self.missiles.pop(i)

        us_alive = sum(1 for u in self.units if u.side == 'US' and not u.sunk)
        cn_alive = sum(1 for u in self.units if u.side == 'China' and not u.sunk)

        if us_alive == 0 or cn_alive == 0:
            self.simulating = False
            self.sim_status_label.config(text="Status: ENDED", fg='#ff6666')
            self.add_log("=" * 30)
            self.add_log("CHINA VICTORY" if us_alive == 0 else "US VICTORY")
            self.add_log("=" * 30)

    def draw_distance_scale(self):
        """Draw a distance scale legend at the bottom of the canvas.

        With KM_PER_PIXEL = 2, the full map represents 2400 km x 1600 km.
        This 500 km scale bar helps visualize distances relative to weapon ranges.
        """
        scale_length_km = 500
        scale_length_pixels = scale_length_km / self.km_per_pixel

        scale_start_x = 50
        scale_y = self.base_height - 40

        start_x_screen, start_y_screen = self.game_to_screen_coords(scale_start_x, scale_y)
        end_x_screen, end_y_screen = self.game_to_screen_coords(scale_start_x + scale_length_pixels, scale_y)

        self.canvas.create_rectangle(
            start_x_screen - self.scale_value(10),
            start_y_screen - self.scale_value(15),
            end_x_screen + self.scale_value(10),
            end_y_screen + self.scale_value(10),
            fill='#1a1a1a',
            outline='#444444',
            width=1
        )

        self.canvas.create_line(
            start_x_screen, start_y_screen,
            end_x_screen, end_y_screen,
            fill='#ffffff',
            width=3
        )

        tick_height = self.scale_value(5)
        self.canvas.create_line(start_x_screen, start_y_screen - tick_height,
                               start_x_screen, start_y_screen + tick_height,
                               fill='#ffffff', width=2)
        self.canvas.create_line(end_x_screen, end_y_screen - tick_height,
                               end_x_screen, end_y_screen + tick_height,
                               fill='#ffffff', width=2)

        font_size = max(8, int(self.scale_value(9)))
        self.canvas.create_text(start_x_screen, start_y_screen + self.scale_value(12),
                               text='0', fill='#ffffff', font=('Arial', font_size))
        self.canvas.create_text(end_x_screen, end_y_screen + self.scale_value(12),
                               text=f'{scale_length_km} km', fill='#ffffff', font=('Arial', font_size))

        mid_x = (start_x_screen + end_x_screen) / 2
        self.canvas.create_text(mid_x, start_y_screen - self.scale_value(10),
                               text='Distance Scale', fill='#aaaaaa',
                               font=('Arial', font_size - 1, 'bold'))

    def draw_canvas(self):
        """Draw all game elements on the canvas."""
        self.canvas.delete('all')

        # Update canvas dimensions
        self.canvas_width = self.canvas.winfo_width() if self.canvas.winfo_width() > 1 else BASE_WIDTH
        self.canvas_height = self.canvas.winfo_height() if self.canvas.winfo_height() > 1 else BASE_HEIGHT

        num_vertical = int(self.base_width / GRID_SPACING) + 1
        num_horizontal = int(self.base_height / GRID_SPACING) + 1

        for i in range(num_vertical):
            x = i * GRID_SPACING
            x_screen, _ = self.game_to_screen_coords(x, 0)
            self.canvas.create_line(x_screen, 0, x_screen, self.canvas_height, fill=COLOR_GRID)

        for i in range(num_horizontal):
            y = i * GRID_SPACING
            _, y_screen = self.game_to_screen_coords(0, y)
            self.canvas.create_line(0, y_screen, self.canvas_width, y_screen, fill=COLOR_GRID)

        for landmass in self.landmasses:
            if landmass['type'] == 'polygon':
                screen_points = []
                for point in landmass['points']:
                    game_x, game_y = point
                    screen_x, screen_y = self.game_to_screen_coords(game_x, game_y)
                    screen_points.extend([screen_x, screen_y])

                if len(screen_points) >= 6:
                    self.canvas.create_polygon(screen_points, fill=COLOR_LANDMASS, outline=COLOR_LANDMASS_OUTLINE, width=2)

                    if 'name' in landmass and len(landmass['points']) >= 1:
                        center_x = sum(point[0] for point in landmass['points']) / len(landmass['points'])
                        center_y = sum(point[1] for point in landmass['points']) / len(landmass['points'])
                        label_x, label_y = self.game_to_screen_coords(center_x, center_y)
                        self.canvas.create_text(label_x, label_y, text=landmass['name'],
                                              fill=COLOR_LANDMASS_LABEL, font=('Arial', max(8, int(self.scale_value(9))), 'bold'))

        self.draw_distance_scale()

        for unit in self.units:
            unit_x, unit_y = self.game_to_screen_coords(unit.x, unit.y)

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

            detection_radius_game = unit.detection / self.km_per_pixel
            detection_radius_screen = self.scale_value(detection_radius_game)
            self.canvas.create_oval(
                unit_x - detection_radius_screen, unit_y - detection_radius_screen,
                unit_x + detection_radius_screen, unit_y + detection_radius_screen,
                fill='', outline=unit.color, dash=(2, 2), width=1
            )

            if self.selected_unit and self.selected_unit.id == unit.id:
                highlight_radius = self.scale_value(12)
                self.canvas.create_oval(unit_x - highlight_radius, unit_y - highlight_radius,
                                      unit_x + highlight_radius, unit_y + highlight_radius,
                                      outline='#ffff00', width=3)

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

            text_offset = self.scale_value(12)
            font_size_name = max(8, int(self.scale_value(9)))
            font_size_status = max(7, int(self.scale_value(8)))

            self.canvas.create_text(unit_x + text_offset, unit_y - self.scale_value(2),
                                   text=unit.name, fill='white',
                                   font=('Arial', font_size_name), anchor=tk.W)

            # Show magazine reload status if reloading, otherwise show hits or OK
            if unit.magazine_reload_timer > 0:
                status_text = f"RELOAD {unit.magazine_reload_timer}s"
                status_color = '#66ffff'
            elif unit.hit_count > 0:
                status_text = f"{unit.hit_count} hits"
                status_color = '#ffaa00'
            else:
                status_text = "OK"
                status_color = '#ffffff'
            self.canvas.create_text(unit_x + text_offset, unit_y + self.scale_value(10),
                                   text=status_text, fill=status_color,
                                   font=('Arial', font_size_status), anchor=tk.W)

        for missile in self.missiles:
            target = next((u for u in self.units if u.id == missile.target_id), None)
            if target:
                missile_x, missile_y = self.game_to_screen_coords(missile.x, missile.y)

                color = COLOR_US_MISSILE if missile.side == 'US' else COLOR_CN_MISSILE

                missile_radius = self.scale_value(3)
                self.canvas.create_oval(missile_x - missile_radius, missile_y - missile_radius,
                                      missile_x + missile_radius, missile_y + missile_radius,
                                      fill=color, outline='')

        us_alive = sum(1 for u in self.units if u.side == 'US' and not u.sunk)
        us_sunk = sum(1 for u in self.units if u.side == 'US' and u.sunk)
        cn_alive = sum(1 for u in self.units if u.side == 'China' and not u.sunk)
        cn_sunk = sum(1 for u in self.units if u.side == 'China' and u.sunk)

        self.us_label.config(text=f"US: Active: {us_alive} | Lost: {us_sunk}")
        self.cn_label.config(text=f"China: Active: {cn_alive} | Lost: {cn_sunk}")

    def animate(self):
        """Main animation loop."""
        if not self.animation_running:
            return

        if self.simulating:
            self.frame_counter += 1
            frames_per_step = max(1, FRAME_RATE // self.sim_speed)
            if self.frame_counter >= frames_per_step:
                self.frame_counter = 0
                self.time += 1
                if hasattr(self, 'time_label'):
                    self.time_label.config(text=f"Time: {self.time}s")
                self.simulate_step()

            if hasattr(self, 'canvas') and self.canvas:
                self.draw_canvas()

        if self.animation_running:
            self.root.after(FRAME_DELAY, self.animate)
