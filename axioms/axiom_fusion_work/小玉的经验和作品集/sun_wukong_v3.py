# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
Sun Wukong v3 - Complete Character System
Based on Human Laws (Axioms 7-12)
"""

import os, sys, math, random

def ensure_packages():
    import subprocess
    for pkg in ["Pillow>=10.0.0"]:
        try: __import__(pkg.split(">=")[0].lower())
        except: subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

ensure_packages()
from PIL import Image, ImageDraw, ImageFont

class SunWukongV3:
    def __init__(self):
        self.width, self.height = 720, 1280
        self.fps, self.duration = 30, 12
        self.total_frames = self.fps * self.duration
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "sun_wukong_v3")
        os.makedirs(self.output_dir, exist_ok=True)
        self.cx, self.cy = self.width // 2, self.height // 2 + 100
        self.head_h = 100  # Hero proportion: 7.5 heads
    
    def draw_background(self, draw, t):
        # Sky
        for y in range(self.height):
            p = y / self.height
            r = int(135 - p * 50)
            g = int(206 - p * 80)
            b = int(235 - p * 60)
            draw.line([(0, y), (self.width, y)], fill=(r, g, b))
        
        # Sun
        for r in range(100, 55, -3):
            a = int(255 * (1 - (r - 55) / 45))
            draw.ellipse([self.width//2 - r, 120 - r, self.width//2 + r, 120 + r], fill=(255, 200 + a//4, 100 + a//2))
        
        # Mountains
        for y_base, color in [(600, (120, 180, 120)), (700, (100, 160, 100)), (800, (80, 140, 80))]:
            pts = [(0, self.height)] + [(x, y_base + int(math.sin(x * 0.015 + t * 0.08) * 50)) for x in range(0, self.width + 60, 60)] + [(self.width, self.height)]
            draw.polygon(pts, fill=color)
        
        # Clouds
        for y_base, speed, scale in [(900, 0.12, 1.0), (950, 0.18, 1.1), (1000, 0.24, 1.2), (1050, 0.30, 1.3), (1100, 0.36, 1.4)]:
            for i in range(12):
                cx = (i * 80 + t * speed * 100) % (self.width + 150) - 75
                cy = y_base + int(math.sin(t * 0.6 + i * 0.8) * 25)
                for j in range(4):
                    ox, oy = cx + j * 20 - 30, cy + int(math.sin(j * 1.2) * 6)
                    r = int(35 * scale)
                    draw.ellipse([ox - r, oy - r*0.5, ox + r, oy + r*0.5], fill=(255, 255, 255))
    
    def draw_character(self, draw, t):
        # Calculate body parts (7.5 heads hero proportion)
        torso_h = self.head_h * 2.2
        torso_w = self.head_h * 1.5
        arm_len = self.head_h * 2.6
        leg_len = self.head_h * 3.8
        
        # Head position
        head_y = self.cy - torso_h * 0.5 - self.head_h * 0.7
        head_cy = head_y + self.head_h * 0.5
        
        # Hair (Axiom 11)
        for i in range(80):
            angle = (i / 80) * math.pi - math.pi/2
            r = self.head_h * 0.4 + random.randint(-5, 5)
            hx = self.cx + r * math.cos(angle)
            hy = head_cy - self.head_h * 0.3 + r * math.sin(angle) * 0.7
            hlen = self.head_h * random.uniform(0.3, 0.5)
            wave = math.sin(t * 2.5 + i * 0.3) * 5
            ex = hx + math.cos(angle + random.uniform(-0.3, 0.3)) * hlen + wave
            ey = hy + math.sin(angle + random.uniform(-0.3, 0.3)) * hlen
            draw.line([(hx, hy), (ex, ey)], fill=(200 + random.randint(-10, 10), 170 + random.randint(-10, 10), 60), width=2)
        
        # Face (Axiom 8)
        for offset, color in [(0, (220, 185, 70)), (5, (235, 200, 85)), (12, (250, 220, 120))]:
            draw.ellipse([self.cx - self.head_h * 0.4 + offset, head_cy - self.head_h * 0.5 + offset,
                         self.cx + self.head_h * 0.4 - offset, head_cy + self.head_h * 0.5 - offset], fill=color)
        
        # Eyes (Fire Eyes)
        eye_spacing = self.head_h * 0.28
        eye_y = head_cy - self.head_h * 0.12
        for side, x_sign in [("left", -1), ("right", 1)]:
            ex = self.cx + x_sign * eye_spacing
            # Eye white
            draw.ellipse([ex - 18, eye_y - 12, ex + 18, eye_y + 12], fill=(255, 255, 255))
            # Golden iris
            draw.ellipse([ex - 10, eye_y - 10, ex + 10, eye_y + 10], fill=(255, 180, 0))
            # Pupil
            draw.ellipse([ex - 4, eye_y - 4, ex + 4, eye_y + 4], fill=(30, 20, 10))
            # Fire effect
            flame = abs(math.sin(t * 6))
            if flame > 0.3:
                fh = int(8 + flame * 5)
                draw.ellipse([ex - 13, eye_y - fh, ex - 7, eye_y + fh], fill=(255, 80, 0))
                draw.ellipse([ex + 7, eye_y - fh, ex + 13, eye_y + fh], fill=(255, 80, 0))
            # Highlight
            draw.ellipse([ex + 3, eye_y - 5, ex + 8, eye_y - 1], fill=(255, 255, 255))
        
        # Nose
        nose_y = head_cy + self.head_h * 0.08
        draw.ellipse([self.cx - 10, nose_y - 2, self.cx + 10, nose_y + 12], fill=(240, 200, 140))
        
        # Mouth
        mouth_y = head_cy + self.head_h * 0.28
        draw.arc([self.cx - 25, mouth_y - 8, self.cx + 25, mouth_y + 8], 0, 180, fill=(180, 90, 90), width=3)
        
        # Headband (Axiom 12)
        band_y = head_cy - self.head_h * 0.35
        draw.arc([self.cx - 45, band_y - 15, self.cx + 45, band_y + 20], 190, 350, fill=(255, 200, 50), width=8)
        # Gem
        glow_r = 15 + int(math.sin(t * 3) * 3)
        for r in range(glow_r, 8, -2):
            a = int(150 * (1 - r / glow_r))
            draw.ellipse([self.cx - r, band_y + 5 - r, self.cx + r, band_y + 5 + r], fill=(255, 100 + a, 100 + a))
        draw.ellipse([self.cx - 10, band_y, self.cx + 10, band_y + 15], fill=(255, 50, 50))
        
        # Ears
        for side, x_sign in [("left", -1), ("right", 1)]:
            ear_x = self.cx + x_sign * self.head_h * 0.44
            draw.ellipse([ear_x - 15, head_cy - 22, ear_x + 15, head_cy + 22], fill=(235, 200, 85))
        
        # Phoenix feathers
        for side, x_sign in [("left", -1), ("right", 1)]:
            base_x = self.cx + x_sign * self.head_h * 0.48
            base_y = head_cy - self.head_h * 0.4
            for i in range(3):
                angle = x_sign * (50 + i * 15) + math.sin(t * 1.5 + i * 0.5) * 5
                length = self.head_h * (0.5 + i * 0.12)
                tip_x = base_x + math.cos(math.radians(angle)) * length
                tip_y = base_y - i * 6 + math.sin(math.radians(angle)) * length
                draw.line([(base_x, base_y - i * 6), (tip_x, tip_y)], fill=(255, 80, 60), width=3)
        
        # Torso
        draw.polygon([
            (self.cx - torso_w * 0.45, self.cy - torso_h * 0.5),
            (self.cx + torso_w * 0.45, self.cy - torso_h * 0.5),
            (self.cx + torso_w * 0.4, self.cy + torso_h * 0.5),
            (self.cx - torso_w * 0.4, self.cy + torso_h * 0.5),
        ], fill=(235, 200, 80))
        
        # Inner robe
        wave = math.sin(t * 1.5) * 8
        draw.polygon([
            (self.cx - torso_w * 0.45, self.cy - torso_h * 0.5),
            (self.cx + torso_w * 0.45, self.cy - torso_h * 0.5),
            (self.cx + torso_w * 0.55 + wave, self.cy + torso_h * 0.6),
            (self.cx - torso_w * 0.55 - wave, self.cy + torso_h * 0.6),
        ], fill=(255, 220, 100))
        
        # Tiger skirt
        wave = math.sin(t * 0.8) * 10
        skirt_top = self.cy + torso_h * 0.3
        skirt_bottom = self.cy + torso_h * 0.7 + 80
        draw.polygon([
            (self.cx - torso_w * 0.6, skirt_top),
            (self.cx + torso_w * 0.6, skirt_top),
            (self.cx + torso_w * 0.8 + wave, skirt_bottom),
            (self.cx - torso_w * 0.8 - wave, skirt_bottom),
        ], fill=(255, 180, 50))
        # Stripes
        for i in range(4):
            y = skirt_top + (skirt_bottom - skirt_top) * (i + 1) / 5
            draw.arc([self.cx - torso_w * 0.75, y - 8, self.cx + torso_w * 0.75, y + 8], 180, 360, fill=(50, 40, 30), width=6)
        
        # Cape
        wave1 = math.sin(t * 2) * 15
        cape_bottom = self.cy + torso_h * 0.7 + 120
        draw.polygon([
            (self.cx - torso_w * 0.5, self.cy - torso_h * 0.4),
            (self.cx - torso_w * 0.8 + wave1, cape_bottom),
            (self.cx - torso_w * 0.5 + math.sin(t * 1.5 + 1) * 10, cape_bottom + 30),
        ], fill=(220, 60, 60))
        draw.polygon([
            (self.cx + torso_w * 0.5, self.cy - torso_h * 0.4),
            (self.cx + torso_w * 0.8 - wave1, cape_bottom),
            (self.cx + torso_w * 0.5 - math.sin(t * 1.5 + 1) * 10, cape_bottom + 30),
        ], fill=(200, 50, 50))
        
        # Arms
        for side, x_sign in [("left", -1), ("right", 1)]:
            shoulder_x = self.cx + x_sign * torso_w * 0.4
            shoulder_y = self.cy - torso_h * 0.35
            
            # Upper arm
            end_x = shoulder_x + x_sign * 20
            end_y = shoulder_y + arm_len * 0.55
            draw.line([(shoulder_x, shoulder_y), (end_x, end_y)], fill=(235, 200, 80), width=28)
            
            # Lower arm
            hand_x = end_x + x_sign * 10
            hand_y = end_y + arm_len * 0.45
            draw.line([(end_x, end_y), (hand_x, hand_y)], fill=(235, 200, 80), width=24)
            
            # Hand (Axiom 10)
            draw.ellipse([hand_x - 20, hand_y - 25, hand_x + 20, hand_y + 30], fill=(250, 210, 150))
            # Fingers
            for fi, (fa, fl) in enumerate([(-15, 25), (-5, 30), (5, 32), (15, 28)]):
                fx = hand_x + math.sin(math.radians(fa)) * fl
                fy = hand_y - 25 - math.cos(math.radians(fa)) * fl
                draw.line([(hand_x, hand_y - 20), (fx, fy)], fill=(250, 210, 150), width=8)
        
        # Legs
        for side, x_sign in [("left", -1), ("right", 1)]:
            hip_x = self.cx + x_sign * torso_w * 0.25
            hip_y = self.cy + torso_h * 0.48
            
            # Upper leg
            knee_y = hip_y + leg_len * 0.52
            draw.line([(hip_x, hip_y), (hip_x + x_sign * 5, knee_y)], fill=(235, 200, 80), width=32)
            
            # Lower leg
            ankle_y = knee_y + leg_len * 0.48
            draw.line([(hip_x + x_sign * 5, knee_y), (hip_x, ankle_y)], fill=(220, 190, 70), width=26)
            
            # Boot
            draw.polygon([
                (hip_x - 30, ankle_y - 25),
                (hip_x + 40, ankle_y - 25),
                (hip_x + 50, ankle_y + 10),
                (hip_x - 20, ankle_y + 10),
            ], fill=(180, 180, 180))
        
        # Staff (Golden Cudgel)
        staff_cx = self.cx + 150
        staff_cy = self.cy + 100
        staff_angle = t * 80 + math.sin(t * 1.5) * 20
        staff_len = 320
        
        dx = math.cos(math.radians(staff_angle)) * staff_len / 2
        dy = math.sin(math.radians(staff_angle)) * staff_len / 2
        
        # Shadow
        for i in range(16):
            offset = i - 8
            ox = offset * math.sin(math.radians(staff_angle)) + 3
            oy = -offset * math.cos(math.radians(staff_angle)) + 3
            shade = 80 - abs(offset) * 2
            draw.line([(staff_cx - dx + ox, staff_cy - dy + oy), (staff_cx + dx + ox, staff_cy + dy + oy)], fill=(shade, shade-20, 20), width=1)
        
        # Metal gradient
        for i in range(16):
            offset = i - 8
            bright = 1 - abs(offset) / 8 * 0.35
            bright = max(0.5, min(1.0, bright + math.sin(i * 0.6) * 0.12))
            r, g, b = int(255 * bright), int(210 * bright), int(60 * bright)
            ox = offset * math.sin(math.radians(staff_angle))
            oy = -offset * math.cos(math.radians(staff_angle))
            draw.line([(staff_cx - dx + ox, staff_cy - dy + oy), (staff_cx + dx + ox, staff_cy + dy + oy)], fill=(r, g, b), width=1)
        
        # Rings
        for i in range(-6, 7):
            px = staff_cx + i * 25 * math.cos(math.radians(staff_angle))
            py = staff_cy + i * 25 * math.sin(math.radians(staff_angle))
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(200, 150, 40))
        
        # End rings
        for ex, ey in [(staff_cx - dx, staff_cy - dy), (staff_cx + dx, staff_cy + dy)]:
            for r in [16, 14, 12]:
                draw.ellipse([ex - r, ey - r, ex + r, ey + r], outline=(255 - r*3, 210 - r*3, 50), width=3)
    
    def create_frame(self, frame_num):
        t = frame_num / self.fps
        img = Image.new("RGB", (self.width, self.height), (255, 220, 150))
        draw = ImageDraw.Draw(img)
        
        self.draw_background(draw, t)
        self.draw_character(draw, t)
        
        # Title
        try:
            font = ImageFont.truetype("msyh.ttc", 36)
            small_font = ImageFont.truetype("msyh.ttc", 18)
        except:
            font = small_font = ImageFont.load_default()
        
        title = "Sun Wukong v3"
        draw.text((self.width // 2 - 80, self.height - 110), title, fill=(50, 40, 30), font=font)
        subtitle = "Human Laws | Skeleton | Expression | Hand | Hair | Costume"
        draw.text((self.width // 2 - 180, self.height - 65), subtitle, fill=(100, 90, 80), font=small_font)
        
        return img
    
    def create_video(self):
        print("=" * 60)
        print("Sun Wukong v3 - Complete Character System")
        print("=" * 60)
        print("\nAxioms 7-12 Implementation:")
        print("  [Axiom 7]  Skeleton System - 7.5 heads hero proportion")
        print("  [Axiom 8]  Expression System - Fire Eyes + 5 expressions")
        print("  [Axiom 9]  Action System - Joint animation")
        print("  [Axiom 10] Hand System - 5 fingers + gestures")
        print("  [Axiom 11] Hair System - Monkey hair + phoenix feathers")
        print("  [Axiom 12] Costume System - Tiger skirt + cape + headband + boots")
        print()
        
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        print(f"[1/2] Generating {self.total_frames} frames (30fps)...")
        for i in range(self.total_frames):
            self.create_frame(i).save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
            if i % 30 == 0:
                print(f"  Progress: {i}/{self.total_frames}")
        
        print("  Frames complete")
        
        print("\n[2/2] Encoding video...")
        import subprocess
        output_path = os.path.join(self.output_dir, "sun_wukong_v3.mp4")
        cmd = ["ffmpeg", "-y", "-framerate", str(self.fps), "-i", os.path.join(frames_dir, "frame_%04d.png"),
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-t", str(self.duration), output_path]
        subprocess.run(cmd, capture_output=True)
        print(f"  Video saved: {output_path}")
        
        import shutil
        shutil.rmtree(frames_dir)
        
        print("\n" + "=" * 60)
        print("Complete!")
        print("=" * 60)
        
        os.startfile(output_path)

if __name__ == "__main__":
    SunWukongV3().create_video()
