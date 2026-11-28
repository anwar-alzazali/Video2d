"""Lapisan kompatibilitas untuk pemanggil backend lama.

Implementasi rendering aktif berada di skia_backend.
"""

from video2d.rendering.skia_backend import RenderError, render_scene

__all__ = ["RenderError", "render_scene"]
