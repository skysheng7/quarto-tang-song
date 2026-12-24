"""Light a drawing as if it were carved in low relief.

A Relief collects shapes with a color and a height. It gives two files that are
stacked on the slide: a flat SVG whose colors come from the palette, and a
gray WebP that holds only the shadows and highlights, blended with "hard-light".
One WebP therefore works with every palette.

Needs numpy, scipy, Pillow and resvg-py. Only people who change the artwork
need these; making slides does not.
"""

import io
import math

import numpy as np
import resvg_py
from PIL import Image
from scipy import ndimage

SHADOW = (26, 18, 18)
SUN_AZIMUTH = math.radians(232)  # direction the light comes from: upper left
SUN_SLOPE = 0.95                 # height of the light: tangent of its angle


def noise(shape, scale, seed, stretch=(1, 1), octaves=4):
    """Smooth random texture between -1 and 1."""
    rng = np.random.default_rng(seed)
    total = np.zeros(shape, np.float32)
    for octave in range(octaves):
        size = scale / 2 ** octave
        cells = [max(2, int(n / (size * s)) + 3) for n, s in zip(shape, stretch)]
        grid = Image.fromarray(rng.uniform(-1, 1, cells).astype(np.float32))
        layer = np.asarray(grid.resize((shape[1], shape[0]), Image.BICUBIC))
        total += layer / 2 ** octave
    return total / np.abs(total).max()


class Relief:
    def __init__(self, width, height, scale=1.2, wrap=False, defs="", place=(1, 0, 0)):
        self.width, self.height, self.scale, self.wrap = width, height, scale, wrap
        shape = (round(height * scale), round(width * scale))
        self.surface = np.zeros(shape, np.float32)
        # `place` scales and moves the whole drawing: (scale, x, y).
        zoom, left, top = place
        self.place = f"translate({left} {top}) scale({zoom})"
        rows, columns = np.mgrid[: shape[0], : shape[1]].astype(np.float32) / scale
        self.x, self.y = (columns - left) / zoom, (rows - top) / zoom
        self.body, self.defs = "", defs

    def mask(self, markup, line=0):
        paint = f'fill="none" stroke="#000" stroke-width="{line}"' if line else 'fill="#000"'
        image = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}">'
            f'<defs>{self.defs}</defs><g transform="{self.place}" {paint} stroke-linecap="round" stroke-linejoin="round">{markup}</g></svg>'
        )
        data = resvg_py.svg_to_bytes(svg_string=image, width=self.surface.shape[1])
        alpha = np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"))[..., 3]
        rows, columns = np.flatnonzero(alpha.any(1)), np.flatnonzero(alpha.any(0))
        if not len(rows):
            return None, None
        box = np.s_[max(rows[0] - 1, 0) : rows[-1] + 2, max(columns[0] - 1, 0) : columns[-1] + 2]
        return alpha[box].astype(np.float32) / 255, box

    def add(self, markup, color, z=None, rise=None, edge=2, line=0, dome=0, texture=None, opacity=1, sink=False):
        """Add a shape.

        z: height of its top surface, as a number or a function of (x, y).
        rise: instead of z, how far it stands above (or is cut into) what is below.
        edge: how far the edge is rounded. dome: extra height towards the middle.
        sink: let the shape disappear where it is lower than what is below.
        """
        attributes = f'fill="none" stroke="{color}" stroke-width="{line}"' if line else f'fill="{color}"'
        faded = f' opacity="{opacity}"' if opacity != 1 else ""
        self.body += f'<g {attributes} stroke-linecap="round" stroke-linejoin="round"{faded}>{markup}</g>'
        cover, box = self.mask(markup, line)
        if cover is None:
            return
        inside = ndimage.distance_transform_edt(np.pad(cover > 0.5, 1, mode="edge"))[1:-1, 1:-1].astype(np.float32) / self.scale
        curve = 1 - np.clip(inside / max(edge, 0.1), 0, 1)
        profile = np.sqrt(1 - curve * curve)
        below = self.surface[box]
        if rise is not None:
            top = below + rise * profile
        else:
            level = z(self.x[box], self.y[box]) if callable(z) else z
            top = level - min(edge, 12) * 0.8 * (1 - profile)
            if dome:
                top = top + dome * np.sqrt(inside / max(inside.max(), 1e-3))
            if texture is not None:
                top = top + texture[box]
            if sink:
                top = np.maximum(top, below)
        self.surface[box] = below * (1 - cover) + top * cover

    def drawing(self):
        return f'<g transform="{self.place}">{self.body}</g>'

    def add_parts(self, parts, x, y, scale, z):
        """A building from drawing.py, standing on a surface of height z."""
        for part in parts:
            shape = f'<path transform="translate({x} {y}) scale({scale})" d="{part.d}"/>'
            color = f"{{{{sec-{part.color}}}}}"
            if part.line:
                self.add(shape, color, rise=part.z, edge=part.line * scale / 2, line=part.line)
            else:
                self.add(shape, color, z=z + part.z, edge=part.edge)

    def shift(self, array, dx, dy):
        """The array sampled at an offset, in pixels."""
        dx, dy = round(dx), round(dy)
        if self.wrap:
            array = np.roll(array, -dx, 1)
            dx = 0
        h, w = array.shape
        rows = np.clip(np.arange(h) + dy, 0, h - 1)
        columns = np.clip(np.arange(w) + dx, 0, w - 1)
        return array[rows][:, columns]

    def horizon(self, height, azimuth, reach):
        """Steepest slope that blocks light from this direction."""
        steepest = np.zeros_like(height)
        distance = 1.5
        while distance < reach * self.scale:
            other = self.shift(height, math.cos(azimuth) * distance, math.sin(azimuth) * distance)
            np.maximum(steepest, (other - height) / distance, out=steepest)
            distance *= 1.13
        return steepest

    def light(self):
        """Brightness of every pixel, where 1 is the flat, unshaded page."""
        height = ndimage.gaussian_filter(self.surface, 0.6) * self.scale
        gy, gx = np.gradient(height)
        length = np.sqrt(1 + gx * gx + gy * gy)
        sun = np.array([math.cos(SUN_AZIMUTH), math.sin(SUN_AZIMUTH), SUN_SLOPE])
        sun /= np.linalg.norm(sun)
        facing = np.clip((-gx * sun[0] - gy * sun[1] + sun[2]) / length, 0, None) / sun[2]

        lit = np.zeros_like(height)
        turns = np.linspace(-0.3, 0.3, 7)
        for turn in turns:  # a wide light source makes shadows softer with distance
            slope = self.horizon(height, SUN_AZIMUTH + turn, 150)
            lit += np.clip((SUN_SLOPE + 0.28 - slope) / 0.56, 0, 1)
        lit = ndimage.gaussian_filter(lit / len(turns), 1.6 * self.scale, mode=("nearest", "wrap" if self.wrap else "nearest"))
        sky = np.zeros_like(height)
        for azimuth in np.arange(12) * math.tau / 12:
            slope = self.horizon(height, azimuth, 60)
            sky += 1 / (1 + slope * slope)
        return 0.52 * facing * lit + 0.48 * sky / 12

    def shading(self, strength=1.0, grain=0.012):
        """An opaque picture for the hard-light blend: mid gray leaves a color as it is."""
        light = self.light() + noise(self.surface.shape, 3, 7, octaves=2) * grain
        dark = np.clip(1 - light, 0, 1)[..., None] * 0.9 * strength
        bright = np.clip(light - 1, 0, 1)[..., None] * 0.8 * strength
        # Shadows keep a little warmth instead of going to pure black.
        shadow = 1 - dark * (1 - np.array(SHADOW, np.float32) / 255)
        value = np.where(dark > 0, shadow / 2, 0.5 + bright / 2)
        return Image.fromarray((value * 255).round().astype(np.uint8), "RGB")


def print_layer(shading):
    """The same light and shadow for PDFs, which cannot blend: transparent black and white."""
    value = np.asarray(shading.convert("L")).astype(np.float32) / 255 * 2 - 1
    value[np.abs(value) < 0.012] = 0  # keep flat areas fully clear, so no edge shows
    color = np.where(value > 0, 255, 0)
    return Image.fromarray(np.dstack([color, np.abs(value) * 255]).round().astype(np.uint8), "LA")
