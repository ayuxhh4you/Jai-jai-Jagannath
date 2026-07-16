from __future__ import annotations

import math
import os
import random
import sys
import time
import tkinter as tk
from tkinter import messagebox
from dataclasses import dataclass
from typing import List, Tuple

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps, ImageStat, ImageTk


ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_PATH = os.path.join(ROOT_DIR, "assets", "new_reference.png")


@dataclass
class Particle:
    x: float
    y: float
    r: float
    color: Tuple[int, int, int, int]
    speed: float
    phase: float


class JagannathExactSketchApp:
    SKETCH_FRAMES = 110
    COLOR_FRAMES = 95
    FINAL_FRAMES = 180
    FPS_DELAY = 26

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("DcodeVerse • Jagannath Bhagwan New Image Sketch Making")
        self.root.configure(bg="#0f2dbf")
        self.root.attributes("-fullscreen", True)
        self.fullscreen = True

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()

        self.canvas = tk.Canvas(self.root, width=self.screen_w, height=self.screen_h, highlightthickness=0, bg="#0f2dbf")
        self.canvas.pack(fill="both", expand=True)

        self.font_cache = {}
        self.paused = False
        self.running = True
        self.stage = 1
        self.frame = 0
        self.start_time = time.time()
        self.time_scale = 1.0  # >1 means slower / more time, <1 means faster / less time
        self.status_message = ''
        self.status_until = 0.0

        self._build_scene_assets()
        self.current_photo = None
        self.canvas_image_id = self.canvas.create_image(0, 0, anchor="nw")

        self.root.bind("<Escape>", lambda e: self.close())
        self.root.bind("<space>", lambda e: self.toggle_pause())
        self.root.bind("<KeyPress-r>", lambda e: self.replay())
        self.root.bind("<KeyPress-R>", lambda e: self.replay())
        self.root.bind("<KeyPress-f>", lambda e: self.toggle_fullscreen())
        self.root.bind("<KeyPress-F>", lambda e: self.toggle_fullscreen())
        self.root.bind("<KeyPress-plus>", lambda e: self.increase_time_process())
        self.root.bind("<KeyPress-KP_Add>", lambda e: self.increase_time_process())
        self.root.bind("<KeyPress-equal>", lambda e: self.increase_time_process())
        self.root.bind("<KeyPress-minus>", lambda e: self.decrease_time_process())
        self.root.bind("<KeyPress-KP_Subtract>", lambda e: self.decrease_time_process())

        self.root.after(100, self.animate)
        self.root.mainloop()

    def _load_font(self, size: int, bold: bool = False, italic: bool = False):
        key = (size, bold, italic)
        if key in self.font_cache:
            return self.font_cache[key]
        candidates = []
        if sys.platform.startswith("win"):
            win_dir = os.environ.get("WINDIR", "C:\\Windows")
            candidates += [
                os.path.join(win_dir, "Fonts", "arialbd.ttf" if bold else "arial.ttf"),
                os.path.join(win_dir, "Fonts", "ARLRDBD.TTF" if bold else "ARLRDBD.TTF"),
                os.path.join(win_dir, "Fonts", "segoeuib.ttf" if bold else "segoeui.ttf"),
            ]
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    font = ImageFont.truetype(path, size=size)
                    self.font_cache[key] = font
                    return font
                except Exception:
                    pass
        font = ImageFont.load_default()
        self.font_cache[key] = font
        return font

    def _build_scene_assets(self) -> None:
        self.bg = self._make_background(self.screen_w, self.screen_h)
        source = Image.open(ASSET_PATH).convert("RGBA")
        source = self._prepare_reference_image(source)

        max_w = int(self.screen_w * 0.54)
        max_h = int(self.screen_h * 0.54)
        ratio = min(max_w / source.width, max_h / source.height)
        self.target_size = (max(1, int(source.width * ratio)), max(1, int(source.height * ratio)))
        self.ref_img = source.resize(self.target_size, Image.LANCZOS)

        # Position image slightly above center for titles below
        self.img_x = (self.screen_w - self.ref_img.width) // 2
        self.img_y = int(self.screen_h * 0.18)
        self.img_box = (self.img_x, self.img_y, self.img_x + self.ref_img.width, self.img_y + self.ref_img.height)

        # Exact final image shadow/glow helpers
        self.glow = self._make_glow(self.ref_img)

        # Create sketch layer from the exact image.
        self.sketch_rgba = self._make_sketch_layer(self.ref_img)

        # Tile orders for progressive reveal
        self.sketch_tiles = self._generate_tiles(self.ref_img.width, self.ref_img.height, tile=4, seed=7, diagonal_bias=True)
        self.color_tiles = self._generate_tiles(self.ref_img.width, self.ref_img.height, tile=6, seed=21, diagonal_bias=False)

        # Decorative particles
        self.particles = self._build_particles()
        self.cloud_back, self.cloud_front = self._build_cloud_layers()

    def _prepare_reference_image(self, img: Image.Image) -> Image.Image:
        """Clean screenshot artifacts: crop side bars and soften bottom edge."""
        w, h = img.size
        # Crop away right white/gray bar and tiny left border from screenshot.
        left = max(0, int(w * 0.008))
        right = min(w, int(w * 0.915))
        top = 0
        bottom = min(h, int(h * 0.985))
        cleaned = img.crop((left, top, right, bottom))

        # Blend a soft mist at the very bottom to hide screenshot icons and make it devotional.
        mist = Image.new("RGBA", cleaned.size, (0, 0, 0, 0))
        md = ImageDraw.Draw(mist)
        yy = cleaned.size[1] - int(cleaned.size[1] * 0.12)
        md.rectangle((0, yy, cleaned.size[0], cleaned.size[1]), fill=(255, 255, 255, 30))
        mist = mist.filter(ImageFilter.GaussianBlur(12))
        cleaned = Image.alpha_composite(cleaned, mist)
        return cleaned

    def _build_cloud_layers(self):
        def make_layer(width: int, height: int, scale: float, alpha: int, tint=(255,255,255)) -> Image.Image:
            layer = Image.new("RGBA", (width, height), (0,0,0,0))
            d = ImageDraw.Draw(layer)
            base_y = int(height * 0.72)
            x = -80
            random.seed(int(scale * 1000) + 19)
            while x < width + 120:
                cluster_w = random.randint(int(80 * scale), int(150 * scale))
                cluster_h = random.randint(int(35 * scale), int(70 * scale))
                centers = [
                    (x + cluster_w * 0.20, base_y + random.randint(-8, 8)),
                    (x + cluster_w * 0.45, base_y - random.randint(8, 20)),
                    (x + cluster_w * 0.70, base_y + random.randint(-10, 5)),
                    (x + cluster_w * 0.55, base_y + random.randint(0, 15)),
                ]
                for cx, cy in centers:
                    rx = random.randint(int(28 * scale), int(60 * scale))
                    ry = random.randint(int(20 * scale), int(42 * scale))
                    d.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), fill=(*tint, alpha))
                x += random.randint(int(65 * scale), int(110 * scale))
            layer = layer.filter(ImageFilter.GaussianBlur(2.4))
            return layer

        w = self.screen_w + 320
        h = max(180, int(self.screen_h * 0.24))
        back = make_layer(w, h, 1.0, 170, (236, 244, 255))
        front = make_layer(w, h, 1.25, 215, (255, 248, 255))
        return back, front

    def _make_background(self, w: int, h: int) -> Image.Image:
        img = Image.new("RGBA", (w, h), "#2345ca")
        draw = ImageDraw.Draw(img)

        # Vertical blue gradient
        top = (53, 103, 240)
        mid = (36, 72, 210)
        bottom = (31, 60, 186)
        for y in range(h):
            t = y / max(1, h - 1)
            if t < 0.5:
                tt = t / 0.5
                c = tuple(int(top[i] + (mid[i] - top[i]) * tt) for i in range(3))
            else:
                tt = (t - 0.5) / 0.5
                c = tuple(int(mid[i] + (bottom[i] - top[i]) * 0.35 * tt) for i in range(3))
            draw.line((0, y, w, y), fill=c)

        # Central radial glow
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        cx, cy = w // 2, int(h * 0.36)
        for r, a in [(int(h * 0.32), 55), (int(h * 0.25), 85), (int(h * 0.18), 120)]:
            gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(80, 150, 255, a))
        glow = glow.filter(ImageFilter.GaussianBlur(18))
        img = Image.alpha_composite(img, glow)

        # Subtle mandala rings
        ring = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        for mul, alpha in [(0.20, 45), (0.28, 32), (0.36, 22), (0.44, 16)]:
            rx = int(min(w, h) * mul)
            rd.ellipse((cx - rx, cy - rx, cx + rx, cy + rx), outline=(113, 166, 255, alpha), width=2)
        ring = ring.filter(ImageFilter.GaussianBlur(0.4))
        img = Image.alpha_composite(img, ring)

        # Star dots
        random.seed(12)
        sd = ImageDraw.Draw(img)
        for _ in range(160):
            x = random.randint(0, w - 1)
            y = random.randint(int(h * 0.04), int(h * 0.70))
            r = random.randint(1, 2)
            c = random.choice([(255, 245, 185, 220), (140, 245, 255, 210), (255, 133, 160, 200), (240, 240, 255, 210)])
            sd.ellipse((x - r, y - r, x + r, y + r), fill=c)
        return img

    def _make_glow(self, img: Image.Image) -> Image.Image:
        shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        alpha = img.split()[-1]
        shadow.paste((255, 230, 160, 85), (0, 0), alpha)
        shadow = shadow.filter(ImageFilter.GaussianBlur(16))
        return shadow

    def _make_sketch_layer(self, img: Image.Image) -> Image.Image:
        gray = ImageOps.grayscale(img)
        gray = ImageEnhance.Contrast(gray).enhance(2.1)
        edges = gray.filter(ImageFilter.FIND_EDGES)
        edges = ImageEnhance.Contrast(edges).enhance(3.1)
        edges = edges.filter(ImageFilter.MaxFilter(3))
        edges = edges.point(lambda p: 255 if p > 28 else 0)

        # combine with grayscale pencil shading slightly
        soft = gray.filter(ImageFilter.GaussianBlur(1.0)).point(lambda p: int(255 - p * 0.15))
        soft = soft.point(lambda p: 45 if p > 220 else 0)
        alpha = ImageChops.lighter(edges, soft)
        alpha = alpha.filter(ImageFilter.GaussianBlur(0.3))
        sketch = Image.new("RGBA", img.size, (255, 255, 255, 0))
        sketch.putalpha(alpha)
        return sketch

    def _generate_tiles(self, w: int, h: int, tile: int, seed: int, diagonal_bias: bool = True) -> List[Tuple[int, int, int, int, float]]:
        random.seed(seed)
        tiles = []
        max_sum = max(1, (w // tile) + (h // tile))
        for y in range(0, h, tile):
            for x in range(0, w, tile):
                x2 = min(w, x + tile)
                y2 = min(h, y + tile)
                if diagonal_bias:
                    rank = ((x / max(1, w)) * 0.55 + (y / max(1, h)) * 0.45) + random.random() * 0.18
                else:
                    cx = x + tile / 2
                    cy = y + tile / 2
                    dx = (cx - w / 2) / max(1, w / 2)
                    dy = (cy - h / 2) / max(1, h / 2)
                    dist = math.sqrt(dx * dx + dy * dy)
                    rank = dist * 0.72 + random.random() * 0.28
                tiles.append((x, y, x2, y2, rank))
        tiles.sort(key=lambda t: t[4])
        return tiles

    def _build_particles(self) -> List[Particle]:
        random.seed(44)
        particles: List[Particle] = []
        for _ in range(34):
            particles.append(
                Particle(
                    x=random.uniform(self.img_x - 50, self.img_x + self.ref_img.width + 50),
                    y=random.uniform(self.img_y - 40, self.img_y + self.ref_img.height + 30),
                    r=random.uniform(2.0, 5.0),
                    color=random.choice([
                        (255, 245, 185, 210),
                        (126, 237, 255, 190),
                        (255, 135, 158, 180),
                        (255, 210, 100, 210),
                    ]),
                    speed=random.uniform(0.8, 2.2),
                    phase=random.uniform(0, math.tau),
                )
            )
        return particles

    def replay(self) -> None:
        self.stage = 1
        self.frame = 0
        self.paused = False
        self.start_time = time.time()
        self.time_scale = 1.0  # >1 means slower / more time, <1 means faster / less time
        self.status_message = ''
        self.status_until = 0.0

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def set_status(self, msg: str) -> None:
        self.status_message = msg
        self.status_until = time.time() + 1.8

    def increase_time_process(self) -> None:
        # '+' increases total time process (slower animation)
        self.time_scale = min(4.0, self.time_scale * 1.2)
        self.set_status(f"TIME PROCESS +  •  {self.time_scale:.2f}x slower")

    def decrease_time_process(self) -> None:
        # '-' decreases total time process (faster animation)
        self.time_scale = max(0.3, self.time_scale / 1.2)
        self.set_status(f"TIME PROCESS -  •  {1/self.time_scale:.2f}x faster")

    def close(self) -> None:
        self.running = False
        self.root.destroy()

    def _compose_frame(self) -> Image.Image:
        base = self.bg.copy()
        draw = ImageDraw.Draw(base)

        # Title and progress bar
        self._draw_header_and_ui(base, draw)

        # soft plate behind image
        plate = Image.new("RGBA", base.size, (0, 0, 0, 0))
        pd = ImageDraw.Draw(plate)
        pd.ellipse((self.img_x - 35, self.img_y - 25, self.img_x + self.ref_img.width + 35, self.img_y + self.ref_img.height + 55), fill=(70, 120, 255, 50))
        plate = plate.filter(ImageFilter.GaussianBlur(18))
        base = Image.alpha_composite(base, plate)

        if self.stage == 1:
            progress = min(1.0, self.frame / self.SKETCH_FRAMES)
            reveal = self._reveal_tiles(self.sketch_rgba, self.sketch_tiles, progress)
            base.alpha_composite(reveal, (self.img_x, self.img_y))
        elif self.stage == 2:
            # keep full sketch visible underneath, then reveal exact colors
            base.alpha_composite(self.sketch_rgba, (self.img_x, self.img_y))
            progress = min(1.0, self.frame / self.COLOR_FRAMES)
            reveal = self._reveal_tiles(self.ref_img, self.color_tiles, progress)
            base.alpha_composite(reveal, (self.img_x, self.img_y))
        else:
            # final exact image with glow and floating particles
            glow = self.glow.copy()
            pulse = 0.65 + 0.35 * math.sin((self.frame / 14.0))
            g_alpha = glow.getchannel("A").point(lambda p: int(p * pulse))
            glow.putalpha(g_alpha)
            base.alpha_composite(glow, (self.img_x, self.img_y))
            base.alpha_composite(self.ref_img, (self.img_x, self.img_y))
            self._draw_particles(base)

        # animated foreground clouds
        self._draw_animated_clouds(base)

        # lower title like reference
        self._draw_lower_text(base)
        return base

    def _reveal_tiles(self, src: Image.Image, tiles: List[Tuple[int, int, int, int, float]], progress: float) -> Image.Image:
        reveal = Image.new("RGBA", src.size, (0, 0, 0, 0))
        total = len(tiles)
        count = int(total * max(0.0, min(1.0, progress)))
        for x1, y1, x2, y2, _ in tiles[:count]:
            crop = src.crop((x1, y1, x2, y2))
            reveal.paste(crop, (x1, y1), crop)
        return reveal

    def _draw_header_and_ui(self, img: Image.Image, draw: ImageDraw.ImageDraw) -> None:
        title_font = self._load_font(max(24, int(self.screen_h * 0.036)), bold=True)
        sub_font = self._load_font(max(12, int(self.screen_h * 0.018)), bold=True)
        small_font = self._load_font(max(11, int(self.screen_h * 0.015)), bold=False)
        tiny_font = self._load_font(max(10, int(self.screen_h * 0.013)), bold=False)

        draw.text((self.screen_w // 2, int(self.screen_h * 0.04)), "DcodeVerse", font=title_font, fill="#ffd86f", anchor="ma")
        draw.text((self.screen_w // 2, int(self.screen_h * 0.095)), "JAGANNATH BHAGWAN • NEW IMAGE SKETCH MAKING", font=sub_font, fill="#fff3ce", anchor="ma")

        # Progress section top-left
        if self.stage == 1:
            label = "STAGE 1 / 3  •  PENCIL SKETCH"
            percent = int((self.frame / self.SKETCH_FRAMES) * 100)
            overall = int((self.frame / self.SKETCH_FRAMES) * 35)
        elif self.stage == 2:
            label = "STAGE 2 / 3  •  COLOR REVEAL"
            percent = int((self.frame / self.COLOR_FRAMES) * 100)
            overall = 35 + int((self.frame / self.COLOR_FRAMES) * 40)
        else:
            label = "STAGE 3 / 3  •  FINAL DARSHAN"
            percent = min(100, int((self.frame / max(1, self.FINAL_FRAMES)) * 100))
            overall = 75 + int((self.frame / max(1, self.FINAL_FRAMES)) * 25)
        overall = min(overall, 100)

        px = int(self.screen_w * 0.04)
        py = int(self.screen_h * 0.12)
        bw = int(self.screen_w * 0.24)
        bh = 10
        draw.text((px, py), label, font=small_font, fill="#fff0b6")
        draw.rounded_rectangle((px, py + 28, px + bw, py + 28 + bh), radius=6, fill=(80, 114, 210, 200))
        draw.rounded_rectangle((px, py + 28, px + int(bw * overall / 100), py + 28 + bh), radius=6, fill="#ff9c44")
        draw.text((px + bw + 14, py + 19), f"{overall}%", font=small_font, fill="#ffffff")

        controls = "SPACE Pause  •  R Replay  •  + More Time  •  - Less Time  •  F Fullscreen  •  ESC Exit"
        draw.text((self.screen_w // 2, int(self.screen_h * 0.94)), controls, font=tiny_font, fill="#e3ebff", anchor="ma")

        if self.status_message and time.time() < self.status_until:
            status_font = self._load_font(max(11, int(self.screen_h * 0.015)), bold=True)
            draw.rounded_rectangle((int(self.screen_w * 0.76), int(self.screen_h * 0.88), int(self.screen_w * 0.96), int(self.screen_h * 0.925)), radius=14, fill=(8, 20, 82, 165), outline=(255, 217, 110, 170), width=2)
            draw.text((int(self.screen_w * 0.86), int(self.screen_h * 0.902)), self.status_message, font=status_font, fill="#7df2a4", anchor="mm")

        if self.paused:
            pause_font = self._load_font(max(22, int(self.screen_h * 0.03)), bold=True)
            draw.rounded_rectangle((self.screen_w // 2 - 110, self.screen_h // 2 - 36, self.screen_w // 2 + 110, self.screen_h // 2 + 36), radius=18, fill=(4, 13, 58, 170), outline=(255, 223, 125, 180), width=2)
            draw.text((self.screen_w // 2, self.screen_h // 2), "PAUSED", font=pause_font, fill="#ffd86f", anchor="mm")

    def _draw_lower_text(self, img: Image.Image) -> None:
        draw = ImageDraw.Draw(img)
        script_font = self._load_font(max(24, int(self.screen_h * 0.04)), bold=False)
        bold_font = self._load_font(max(16, int(self.screen_h * 0.025)), bold=True)
        small_font = self._load_font(max(10, int(self.screen_h * 0.014)), bold=False)

        y1 = self.img_y + self.ref_img.height + int(self.screen_h * 0.04)
        draw.text((self.screen_w // 2, y1), "Rath Yatra", font=script_font, fill="#ffffff", anchor="ma")
        draw.text((self.screen_w // 2, y1 + 44), "जय जगन्नाथ  •  JAI JAGANNATH", font=bold_font, fill="#ffd451", anchor="ma")
        desc = "Clean sketch-making reveal with moving clouds and final full-image darshan."
        draw.text((self.screen_w // 2, y1 + 76), desc, font=small_font, fill="#dce7ff", anchor="ma")

        if self.stage == 3 and self.frame >= self.FINAL_FRAMES - 1:
            complete_font = self._load_font(max(11, int(self.screen_h * 0.017)), bold=True)
            draw.text((int(self.screen_w * 0.94), int(self.screen_h * 0.90)), "COMPLETE • PRESS R TO REPLAY", font=complete_font, fill="#7df2a4", anchor="ra")

    def _draw_animated_clouds(self, base: Image.Image) -> None:
        t = self.frame / 14.0
        y_base = self.img_y + self.ref_img.height - int(self.cloud_back.size[1] * 0.58)

        # back layer
        bx = int(-120 + math.sin(t * 0.55) * 22)
        base.alpha_composite(self.cloud_back, (bx, y_base + 18))

        # front layer, stronger wiggle left-right
        fx = int(-80 + math.sin(t * 0.95 + 0.7) * 34)
        base.alpha_composite(self.cloud_front, (fx, y_base + 38))

    def _draw_particles(self, base: Image.Image) -> None:
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)
        t = self.frame / 16.0
        for i, p in enumerate(self.particles):
            y = p.y + math.sin(t * p.speed + p.phase) * 12
            x = p.x + math.cos(t * 0.6 + p.phase) * 6
            r = p.r * (0.9 + 0.2 * math.sin(t + p.phase))
            draw.ellipse((x - r, y - r, x + r, y + r), fill=p.color)
        base.alpha_composite(layer)

    def animate(self) -> None:
        if not self.running:
            return

        if not self.paused:
            frame_img = self._compose_frame()
            self.current_photo = ImageTk.PhotoImage(frame_img)
            self.canvas.itemconfig(self.canvas_image_id, image=self.current_photo)

            self.frame += 1
            if self.stage == 1 and self.frame > self.SKETCH_FRAMES:
                self.stage = 2
                self.frame = 0
            elif self.stage == 2 and self.frame > self.COLOR_FRAMES:
                self.stage = 3
                self.frame = 0
            elif self.stage == 3 and self.frame > self.FINAL_FRAMES:
                self.frame = self.FINAL_FRAMES

        delay = max(8, int(self.FPS_DELAY * self.time_scale))
        self.root.after(delay, self.animate)


if __name__ == "__main__":
    try:
        JagannathExactSketchApp()
    except Exception as exc:
        import traceback
        traceback.print_exc()
        try:
            messagebox.showerror("Error", str(exc))
        except Exception:
            pass
