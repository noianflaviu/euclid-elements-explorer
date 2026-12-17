"""2D ruler-and-compass canvas renderer for Euclid's Elements Detail View."""

import math
import tkinter as tk
from typing import Tuple

from src.maths_framework.geometry2d import Point2D
from src.services.models import ConstructionStep, ProofDetail


class GeometryCanvasRenderer:
    """Maps world Euclidean coordinates to viewport pixels and renders construction steps."""

    @staticmethod
    def _compute_bounds(detail: ProofDetail) -> Tuple[float, float, float, float]:
        """Compute a stable bounding box across all steps so the viewport never jumps."""
        xs = []
        ys = []
        for step in detail.steps:
            for p_draw in step.points:
                xs.append(p_draw.point.x)
                ys.append(p_draw.point.y)
            for s_draw in step.segments:
                xs.extend((s_draw.p1.x, s_draw.p2.x))
                ys.extend((s_draw.p1.y, s_draw.p2.y))
            for c_draw in step.circles:
                cx, cy, r = c_draw.circle.center.x, c_draw.circle.center.y, c_draw.circle.radius
                xs.extend((cx - r, cx + r))
                ys.extend((cy - r, cy + r))

        min_x, max_x = (min(xs), max(xs)) if xs else (-3.0, 3.0)
        min_y, max_y = (min(ys), max(ys)) if ys else (-3.0, 3.0)
        span_x = max(1.5, max_x - min_x)
        span_y = max(1.5, max_y - min_y)
        pad_x, pad_y = span_x * 0.14, span_y * 0.14
        return min_x - pad_x, max_x + pad_x, min_y - pad_y, max_y + pad_y

    @classmethod
    def draw_step(
        cls,
        canvas: tk.Canvas,
        detail: ProofDetail,
        step: ConstructionStep,
        step_index: int,
    ) -> None:
        """Render the Euclidean coordinate grid and all primitives of the active step."""
        canvas.delete("all")
        w = max(260, canvas.winfo_width())
        h = max(240, canvas.winfo_height())

        min_x, max_x, min_y, max_y = cls._compute_bounds(detail)
        pad = 36.0
        scale = min((w - 2 * pad) / (max_x - min_x), (h - 2 * pad) / (max_y - min_y))
        mid_wx = (min_x + max_x) / 2.0
        mid_wy = (min_y + max_y) / 2.0

        def to_px(pt: Point2D) -> Tuple[float, float]:
            return (
                w / 2.0 + (pt.x - mid_wx) * scale,
                h / 2.0 - (pt.y - mid_wy) * scale,
            )

        # Subtle background coordinate grid
        gx_start = math.floor(min_x)
        gx_end = math.ceil(max_x)
        gy_start = math.floor(min_y)
        gy_end = math.ceil(max_y)
        for gx in range(gx_start, gx_end + 1):
            px, _ = to_px(Point2D(gx, 0.0))
            col = "#334155" if gx == 0 else "#0f172a"
            canvas.create_line(px, 0, px, h, fill=col)
        for gy in range(gy_start, gy_end + 1):
            _, py = to_px(Point2D(0.0, gy))
            col = "#334155" if gy == 0 else "#0f172a"
            canvas.create_line(0, py, w, py, fill=col)

        # Compass circles
        for c_draw in step.circles:
            cx, cy = to_px(c_draw.circle.center)
            rad_px = c_draw.circle.radius * scale
            dash = (5, 4) if c_draw.dashed else ()
            canvas.create_oval(
                cx - rad_px,
                cy - rad_px,
                cx + rad_px,
                cy + rad_px,
                outline=c_draw.color,
                width=2 if not c_draw.dashed else 1.5,
                dash=dash,
            )

        # Straightedge segments
        for s_draw in step.segments:
            x1, y1 = to_px(s_draw.p1)
            x2, y2 = to_px(s_draw.p2)
            dash = (6, 4) if s_draw.dashed else ()
            canvas.create_line(
                x1, y1, x2, y2, fill=s_draw.color, width=s_draw.width, dash=dash, capstyle=tk.ROUND
            )

        # Labeled points
        for p_draw in step.points:
            px, py = to_px(p_draw.point)
            canvas.create_oval(px - 6, py - 6, px + 6, py + 6, fill=p_draw.color, outline="#020617", width=2)
            canvas.create_text(
                px + 12,
                py - 12,
                text=p_draw.label,
                fill=p_draw.color,
                font=("Helvetica", 11, "bold"),
            )

        # Top overlay banner
        total = len(detail.steps)
        canvas.create_text(
            14,
            12,
            anchor="nw",
            text=f"{detail.node.node_id} — Step {step_index + 1}/{total}: {step.title}  [{step.reference}]",
            fill="#f8fafc",
            font=("Helvetica", 10, "bold"),
        )
