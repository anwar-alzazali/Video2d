"""Antarmuka renderer Video2d; Skia menjadi backend produksi utama."""

from video2d.rendering.skia_backend import RenderError, render_scene

__all__ = ["RenderError", "render_scene"]
