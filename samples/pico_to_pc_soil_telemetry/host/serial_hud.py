import math
import re
import threading
import time
import tkinter as tk

import serial

PORT = "/dev/ttyACM0"
BAUD = 115200

BG_COLOR = "#182936"
TEXT_COLOR = "#f0f4f8"
BAR_BG = "#0f1b24"
BAR_BORDER = "#4a6572"
BAR_FILL = "#5cb3e8"
GOOD_COLOR = "#6fdc8c"
WARN_COLOR = "#f4c542"
DRY_COLOR = "#ff6b6b"

# Palette matching your pixel-art plant
PALETTE = {
    ".": None,          # Transparent
    "O": "#132a1c",     # Dark outline
    "G": "#4ca64c",     # Leaf green
    "L": "#82d173",     # Leaf highlight
    "S": "#2d6a3e",     # Stem
    "R": "#7cc6f0",     # Pot rim (light blue)
    "r": "#a8dcfa",     # Pot rim highlight
    "P": "#6da69e",     # Pot body (sage/teal)
    "p": "#4d7d76",     # Pot shadow
    "E": "#101820",     # Eyes / mouth
    "W": "#ffffff",     # Eye sparkle
    "C": "#4a8279",     # Cheek blush
    "H": "#ff8fab",     # Floating heart
}

# 20x24 pixel-art base grid (leaves + stem + pot)
PLANT_GRID = [
    "........OO..........",
    ".......OGGO.OO......",
    "......OGLGOOGGO.....",
    "......OGGLOGLGO.....",
    ".......OGGOGGO......",
    "........OOSO........",
    "..OO.....OS.....OO..",
    ".OGGO....OS....OGGO.",
    "OOGLGO...OS...OGLGO.",
    "OGGLLGO..OS..OGLLGGO",
    ".OGGGGO..OS..OGGGGO.",
    "..OOGGGO.OS.OGGGOO..",
    "....OOGGOOSOGGOO....",
    "......OOGOSGOO......",
    "........OOSO........",
    "....OOOOOOOOOOOO....",
    "...ORrrrrrrrrrrRO...",
    "...ORRRRRRRRRRRRO...",
    "....OPPPPPPPPPpO....",
    "....OPPPPPPPPPpO....",
    "....OPPPPPPPPPpO....",
    "....OPPPPPPPPPpO....",
    ".....OPPPPPPPpO.....",
    "......OOOOOOOO......",
]


class SproutBitHUD:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"SproutBit // PicoSoil-HUD - {PORT}")
        self.root.geometry("380x520")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        # Animation state
        self.moisture = None
        self.phase = 0.0
        self.pixel_size = 8
        self.stage_w = 340
        self.stage_h = 250

        self.stage = tk.Canvas(
            root,
            width=self.stage_w,
            height=self.stage_h,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.stage.pack(pady=(14, 4))

        # Moisture percentage
        self.moisture_var = tk.StringVar(value="MOISTURE: --.-%")
        tk.Label(
            root,
            textvariable=self.moisture_var,
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            font=("Courier", 18, "bold"),
        ).pack(pady=(4, 2))

        # Status text
        self.status_var = tk.StringVar(value=f"Waiting on {PORT}...")
        tk.Label(
            root,
            textvariable=self.status_var,
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            font=("Courier", 11, "bold"),
        ).pack(pady=(0, 12))

        # Progress bar canvas
        self.bar_width = 250
        self.bar_height = 18
        self.canvas = tk.Canvas(
            root,
            width=self.bar_width,
            height=self.bar_height,
            bg=BAR_BG,
            highlightthickness=2,
            highlightbackground=BAR_BORDER,
        )
        self.canvas.pack(pady=(0, 18))
        self.bar_rect = self.canvas.create_rectangle(
            0, 0, 0, self.bar_height, fill=BAR_FILL, width=0
        )

        # Footer connection indicator
        self.conn_var = tk.StringVar(value="Pico 2 Waiting // GP26 (ADC0)")
        self.conn_label = tk.Label(
            root,
            textvariable=self.conn_var,
            fg=WARN_COLOR,
            bg=BG_COLOR,
            font=("Courier", 10, "bold"),
        )
        self.conn_label.pack(side="bottom", pady=14)

        self.running = True
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        threading.Thread(target=self.read_serial_loop, daemon=True).start()
        self.animate_plant()

    def draw_px(self, gx, gy, color, ox, oy):
        s = self.pixel_size
        x1 = ox + gx * s
        y1 = oy + gy * s
        self.stage.create_rectangle(x1, y1, x1 + s, y1 + s, fill=color, outline="")

    def draw_plant(self, dx=0.0, dy=0.0, mood="happy", blink=False):
        self.stage.delete("all")
        grid_w = len(PLANT_GRID[0]) * self.pixel_size
        grid_h = len(PLANT_GRID) * self.pixel_size
        ox = (self.stage_w - grid_w) / 2 + dx
        oy = (self.stage_h - grid_h) / 2 + 8 + dy

        # Slight leaf droop/tint when dry
        for gy, row in enumerate(PLANT_GRID):
            for gx, ch in enumerate(row):
                color = PALETTE.get(ch)
                if not color:
                    continue
                if mood == "dry" and ch in ("G", "L"):
                    color = "#9aa64c" if ch == "G" else "#c2c96b"
                elif mood == "thirsty" and ch == "L":
                    color = "#b8d173"
                self.draw_px(gx, gy, color, ox, oy)

        # Draw animated face on the pot
        # Cheeks
        self.draw_px(5, 20, PALETTE["C"], ox, oy)
        self.draw_px(13, 20, PALETTE["C"], ox, oy)

        if blink:
            # Closed blinking eyes
            self.draw_px(6, 19, PALETTE["E"], ox, oy)
            self.draw_px(7, 19, PALETTE["E"], ox, oy)
            self.draw_px(11, 19, PALETTE["E"], ox, oy)
            self.draw_px(12, 19, PALETTE["E"], ox, oy)
        else:
            # Open eyes
            for ex in (6, 11):
                self.draw_px(ex, 19, PALETTE["E"], ox, oy)
                self.draw_px(ex + 1, 19, PALETTE["E"], ox, oy)
                self.draw_px(ex, 20, PALETTE["E"], ox, oy)
                self.draw_px(ex + 1, 20, PALETTE["E"], ox, oy)
                # Eye sparkle
                self.draw_px(ex, 19, PALETTE["W"], ox, oy)

        # Mouth by mood
        if mood == "happy":
            self.draw_px(9, 20, PALETTE["E"], ox, oy)
        elif mood == "thirsty":
            self.draw_px(9, 21, PALETTE["E"], ox, oy)
            self.draw_px(10, 21, PALETTE["E"], ox, oy)
        else:
            # Sad/dry mouth
            self.draw_px(8, 21, PALETTE["E"], ox, oy)
            self.draw_px(9, 20, PALETTE["E"], ox, oy)
            self.draw_px(10, 21, PALETTE["E"], ox, oy)

        # Mood particles
        if mood == "happy":
            rise = (self.phase * 1.4) % 4
            hx, hy = 1, 14 - rise
            self.draw_px(hx, hy, PALETTE["H"], ox, oy)
            self.draw_px(hx + 2, hy, PALETTE["H"], ox, oy)
            self.draw_px(hx + 1, hy + 1, PALETTE["H"], ox, oy)
        elif mood == "dry":
            drop_y = 16 + ((self.phase * 1.8) % 5)
            self.draw_px(16, drop_y, BAR_FILL, ox, oy)

    def animate_plant(self):
        if not self.running:
            return

        dx = 0.0
        dy = math.sin(self.phase) * 4.0
        blink = int(self.phase * 2) % 24 == 0

        if self.moisture is None:
            speed = 0.09
            mood = "happy"
            dots = int((self.phase * 1.2) % 4)
            self.status_var.set(f"Waiting on {PORT}" + "." * dots)
        elif self.moisture >= 60:
            speed = 0.12
            mood = "happy"
        elif self.moisture >= 30:
            speed = 0.18
            mood = "thirsty"
            dx = math.sin(self.phase * 2.2) * 3.0
        else:
            speed = 0.35
            mood = "dry"
            dx = math.sin(self.phase * 4.5) * 6.0
            dy = abs(math.cos(self.phase * 2.0)) * 2.0

        self.draw_plant(dx=dx, dy=dy, mood=mood, blink=blink)
        self.phase += speed
        self.root.after(40, self.animate_plant)

    def update_ui(self, moisture: float):
        clamped = max(0.0, min(100.0, moisture))
        self.moisture = clamped
        self.moisture_var.set(f"MOISTURE: {clamped:.1f}%")

        if clamped >= 60:
            self.status_var.set("STATUS: HAPPY & HYDRATED")
            color = BAR_FILL
        elif clamped >= 30:
            self.status_var.set("STATUS: GETTING THIRSTY")
            color = WARN_COLOR
        else:
            self.status_var.set("STATUS: WATER ME NOW!")
            color = DRY_COLOR

        fill_w = int((clamped / 100.0) * self.bar_width)
        self.canvas.coords(self.bar_rect, 0, 0, fill_w, self.bar_height)
        self.canvas.itemconfig(self.bar_rect, fill=color)

        self.conn_var.set("Pico 2 Connected // GP26 (ADC0)")
        self.conn_label.config(fg=GOOD_COLOR)

    def read_serial_loop(self):
        pattern = re.compile(r"(\d+(?:\.\d+)?)")
        while self.running:
            try:
                with serial.Serial(PORT, BAUD, timeout=1) as ser:
                    while self.running:
                        line = ser.readline().decode("utf-8", errors="ignore").strip()
                        if not line:
                            continue
                        if "moisture" in line.lower() or "%" in line:
                            match = pattern.search(line)
                            if match:
                                val = float(match.group(1))
                                self.root.after(0, self.update_ui, val)
            except serial.SerialException:
                self.moisture = None
                self.root.after(
                    0,
                    lambda: (
                        self.conn_var.set(f"Disconnected ({PORT})"),
                        self.conn_label.config(fg=DRY_COLOR),
                    ),
                )
                time.sleep(2)

    def on_close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    SproutBitHUD(root)
    root.mainloop()
