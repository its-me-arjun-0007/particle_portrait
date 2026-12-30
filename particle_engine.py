"""
Particle Portrait Engine
Generates particle systems from images, with physics simulation and high-quality rendering.
"""

import numpy as np
import cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import math
import random


class ParticlePortraitEngine:
    def __init__(self, target_width=800, target_height=1000, num_particles=8000):
        self.target_width = target_width
        self.target_height = target_height
        self.num_particles = num_particles

    def process_image(self, image_input):
        """Processes an image and extracts particle targets, colors, and features."""
        if isinstance(image_input, str):
            img = cv2.imread(image_input)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        elif isinstance(image_input, np.ndarray):
            img = image_input
            if len(img.shape) == 3 and img.shape[2] == 4:
                img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
        elif isinstance(image_input, Image.Image):
            img = np.array(image_input.convert('RGB'))
        else:
            raise ValueError("Unsupported image format")

        # Resize to fit target dimensions preserving aspect ratio
        h, w = img.shape[:2]
        scale = min(self.target_width / w, self.target_height / h)
        nw, nh = int(w * scale), int(h * scale)
        img_resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)

        # Create padded target image centered on dark canvas
        canvas = np.zeros((self.target_height, self.target_width, 3), dtype=np.uint8)
        off_x = (self.target_width - nw) // 2
        off_y = (self.target_height - nh) // 2
        canvas[off_y:off_y+nh, off_x:off_x+nw] = img_resized

        # Extract features (edge detection + intensity sampling)
        gray = cv2.cvtColor(canvas, cv2.COLOR_RGB2GRAY)

        # Edge mask for detailed feature emphasis (eyes, hair, mouth, contours)
        edges = cv2.Canny(gray, 50, 150)
        edges = cv2.dilate(edges, np.ones((2,2), np.uint8), iterations=1)

        # Pixel intensity sampling for smooth gradient coverage
        intensity = gray.astype(float) / 255.0

        # Combine edge weight + brightness weight
        weight_map = (edges.astype(float) / 255.0) * 3.0 + intensity * 1.5 + 0.1
        weight_map /= weight_map.sum()

        # Sample points based on probability density
        indices = np.random.choice(
            self.target_height * self.target_width,
            size=self.num_particles,
            replace=False,
            p=weight_map.ravel()
        )

        py = indices // self.target_width
        px = indices % self.target_width

        # Extract target positions and colors
        target_positions = np.column_stack((px, py)).astype(np.float32)
        target_colors = canvas[py, px].astype(np.float32) / 255.0

        # Normalize depth (Z-coordinates created from luminosity for 3D effect)
        target_z = (255.0 - gray[py, px].astype(np.float32)) / 255.0 * 80.0 - 40.0

        return {
            'target_pos': target_positions,
            'target_z': target_z,
            'target_colors': target_colors,
            'canvas_shape': (self.target_height, self.target_width),
            'offset': (off_x, off_y),
            'scaled_size': (nw, nh)
        }

    def generate_animation_frames(self, processed_data, total_frames=180, message="Forever & Always"):
        """
        Generates a sequence of frames for the animated particle portrait.
        Sequence:
        Phase 1 (0-15%): Dark ambient, glowing floating seeds appear randomly
        Phase 2 (15-60%): Particles swirl organically and pull toward portrait structure
        Phase 3 (60-85%): Lock into place with crisp portrait definition and deep glow
        Phase 4 (85-100%): Full portrait with shimmering pulse & elegant text fade-in
        """
        target_pos = processed_data['target_pos']
        target_z = processed_data['target_z']
        target_colors = processed_data['target_colors']
        h, w = processed_data['canvas_shape']

        N = len(target_pos)

        # Initial random dispersed positions (Phase 1 start)
        cx, cy = w / 2, h / 2
        angles = np.random.uniform(0, 2 * np.pi, N)
        radii = np.random.uniform(100, max(w, h) * 0.9, N)

        start_x = cx + radii * np.cos(angles)
        start_y = cy + radii * np.sin(angles)
        start_z = np.random.uniform(-300, 300, N)

        start_pos = np.column_stack((start_x, start_y))

        # Per-particle noise offset for organic flow
        noise_phase = np.random.uniform(0, 100, N)
        noise_speed = np.random.uniform(0.5, 2.0, N)
        particle_sizes = np.random.uniform(1.2, 3.2, N)

        frames = []

        # Animation loop
        for frame_idx in range(total_frames):
            t = frame_idx / float(total_frames - 1)

            # Phase curves
            if t < 0.15:
                # Emergence & ambient drift
                progress = 0.0
                alpha_global = t / 0.15
                swirl_str = 1.0
            elif t < 0.60:
                # Organic movement & assembly
                u = (t - 0.15) / 0.45
                # Smooth ease-in-out curve
                progress = u * u * (3 - 2 * u)
                alpha_global = 1.0
                swirl_str = 1.0 - progress
            elif t < 0.85:
                # Crisp lock-in & subtle breathing
                progress = 1.0
                alpha_global = 1.0
                swirl_str = 0.05
            else:
                # Final showcase & text reveal
                progress = 1.0
                alpha_global = 1.0
                swirl_str = 0.02

            # Compute current positions
            curr_pos = (1 - progress) * start_pos + progress * target_pos
            curr_z = (1 - progress) * start_z + progress * target_z

            # Add organic swirling motion
            swirl_angle = (1 - progress) * 3.0 * np.sin(t * np.pi + noise_phase * 0.1)
            cos_a = np.cos(swirl_angle * swirl_str)
            sin_a = np.sin(swirl_angle * swirl_str)

            dx = curr_pos[:, 0] - cx
            dy = curr_pos[:, 1] - cy

            rx = cx + dx * cos_a - dy * sin_a
            ry = cy + dx * sin_a + dy * cos_a

            # Subtle micro-turbulence
            turb_x = np.sin(t * 10.0 * noise_speed + noise_phase) * 3.0 * (1.0 - progress * 0.8)
            turb_y = np.cos(t * 8.0 * noise_speed + noise_phase) * 3.0 * (1.0 - progress * 0.8)

            final_x = rx + turb_x
            final_y = ry + turb_y

            # Render frame onto dark canvas with glow
            frame_img = self._render_particle_canvas(
                final_x, final_y, curr_z, target_colors, particle_sizes,
                w, h, alpha_global, t, progress
            )

            # Overlay message in later frames
            if t > 0.70 and message:
                msg_alpha = min(1.0, (t - 0.70) / 0.15)
                frame_img = self._overlay_text(frame_img, message, msg_alpha)

            frames.append(frame_img)

        return frames

    def _render_particle_canvas(self, x, y, z, colors, sizes, w, h, alpha_global, t, progress):
        """Renders glowing particle composition with additive blending & depth effects."""
        canvas = np.zeros((h, w, 3), dtype=np.float32)

        # Sort by depth for correct depth ordering
        sort_idx = np.argsort(z)
        x_s, y_s, z_s = x[sort_idx], y[sort_idx], z[sort_idx]
        col_s = colors[sort_idx]
        size_s = sizes[sort_idx]

        # Draw base particle points and glow pass
        glow_layer = np.zeros((h, w, 3), dtype=np.float32)

        valid = (x_s >= 0) & (x_s < w) & (y_s >= 0) & (y_s < h)
        xv, yv, zv = x_s[valid], y_s[valid], z_s[valid]
        cv, sv = col_s[valid], size_s[valid]

        xi = xv.astype(int)
        yi = yv.astype(int)

        # Intensity pulse / shimmer
        shimmer = 0.85 + 0.3 * np.sin(t * 12.0 + zv * 0.05)
        bright_col = cv * shimmer[:, None] * alpha_global

        # Accumulate pixel colors
        np.add.at(canvas, (yi, xi), bright_col)

        # Add glow around bright areas using Gaussian blur
        canvas_uint8 = np.clip(canvas * 255.0, 0, 255).astype(np.uint8)

        # Dual-layer glow effect (sharp core + soft ambient halo)
        glow_soft = cv2.GaussianBlur(canvas_uint8, (15, 15), 5.0).astype(np.float32) / 255.0
        glow_intense = cv2.GaussianBlur(canvas_uint8, (5, 5), 1.5).astype(np.float32) / 255.0

        final_comp = canvas * 0.7 + glow_intense * 0.8 + glow_soft * 0.5

        # Add subtle cinematic vignette
        Y, X = np.ogrid[:h, :w]
        dist_from_center = np.sqrt((X - w/2)**2 + (Y - h/2)**2)
        max_dist = np.sqrt((w/2)**2 + (h/2)**2)
        vignette = 1.0 - 0.45 * (dist_from_center / max_dist)**1.8

        final_comp = final_comp * vignette[..., None]

        return np.clip(final_comp * 255.0, 0, 255).astype(np.uint8)

    def _overlay_text(self, image_np, text, alpha):
        """Overlays elegant glowing romantic message on bottom center."""
        pil_img = Image.fromarray(image_np)
        draw = ImageDraw.Draw(pil_img)
        w, h = pil_img.size

        try:
            # Try to load clean font, fallback to default
            font = ImageFont.truetype("arial.ttf", int(h * 0.038))
        except IOError:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), text, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        tx = (w - text_w) // 2
        ty = int(h * 0.90 - text_h // 2)

        # Text layer for glowing effect
        txt_layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        txt_draw = ImageDraw.Draw(txt_layer)

        alpha_int = int(alpha * 230)
        glow_alpha = int(alpha * 120)

        # Soft outer text glow
        txt_draw.text((tx, ty), text, font=font, fill=(255, 215, 180, glow_alpha))
        txt_blur = txt_layer.filter(ImageFilter.GaussianBlur(radius=4))

        # Main crisp text
        txt_draw_main = ImageDraw.Draw(txt_blur)
        txt_draw_main.text((tx, ty), text, font=font, fill=(255, 245, 235, alpha_int))

        res = Image.alpha_composite(pil_img.convert('RGBA'), txt_blur)
        return np.array(res.convert('RGB'))
