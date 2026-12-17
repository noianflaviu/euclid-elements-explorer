"""Interactive DAG tree renderer for the Master View of Euclid's Elements."""

import tkinter as tk
from typing import Dict, Set, Tuple

from src.services.explorer_service import EuclidExplorerService

NodeHitbox = Tuple[float, float, float, float]


class DependencyTreeRenderer:
    """Draws the Book I dependency hierarchy as a clickable layered DAG."""

    CAT_COLORS = {
        "postulate": "#f59e0b",
        "common_notion": "#a78bfa",
        "proposition": "#38bdf8",
    }

    @classmethod
    def draw_tree(
        cls,
        canvas: tk.Canvas,
        service: EuclidExplorerService,
        visible_ids: Set[str],
    ) -> Dict[str, NodeHitbox]:
        """Render all DAG levels and edges, returning clickable hitboxes per node_id."""
        canvas.delete("all")
        w = max(320, canvas.winfo_width())
        h = max(360, canvas.winfo_height())

        levels = service.topological_levels()
        detail = service.active_detail
        selected = detail.node.node_id
        prereq_set = set(detail.prerequisites)
        ancestor_set = set(detail.ancestors)
        dep_set = set(detail.dependents)

        pad_x, pad_top, pad_bot = 24, 46, 26
        usable_h = max(120, h - pad_top - pad_bot)
        n_levels = max(1, len(levels))
        row_step = usable_h / max(1, n_levels - 1) if n_levels > 1 else 0.0

        node_w, node_h = 84, 34
        centers: Dict[str, Tuple[float, float]] = {}
        hitboxes: Dict[str, NodeHitbox] = {}

        for lvl_idx, nodes in enumerate(levels):
            y = pad_top + lvl_idx * row_step
            count = len(nodes)
            col_step = (w - 2 * pad_x) / max(1, count)
            for col_idx, node in enumerate(nodes):
                cx = pad_x + col_step * (col_idx + 0.5)
                centers[node.node_id] = (cx, y)
                hitboxes[node.node_id] = (
                    cx - node_w / 2,
                    y - node_h / 2,
                    cx + node_w / 2,
                    y + node_h / 2,
                )

        # Draw directed dependency edges first (underneath nodes)
        for node in service.graph.nodes():
            src_id = node.node_id
            sx, sy = centers[src_id]
            for dst_id in service.graph.dependents_of(src_id):
                dx, dy = centers[dst_id]
                if dst_id == selected and src_id in prereq_set:
                    color, width = "#facc15", 2.5
                elif src_id == selected and dst_id in dep_set:
                    color, width = "#4ade80", 2.2
                elif src_id in ancestor_set and dst_id in ancestor_set:
                    color, width = "#38bdf8", 1.6
                else:
                    color, width = "#334155", 1.0
                canvas.create_line(
                    sx,
                    sy + node_h / 2,
                    dx,
                    dy - node_h / 2,
                    fill=color,
                    width=width,
                    arrow=tk.LAST,
                    arrowshape=(7, 9, 3),
                )

        # Draw clickable nodes
        for node in service.graph.nodes():
            nid = node.node_id
            x0, y0, x1, y1 = hitboxes[nid]
            cx, cy = centers[nid]
            is_visible = nid in visible_ids
            cat_col = cls.CAT_COLORS.get(node.category, "#38bdf8")

            if nid == selected:
                fill, outline, text_col, bw = "#14532d", "#4ade80", "#ffffff", 3
            elif not is_visible:
                fill, outline, text_col, bw = "#0f172a", "#1e293b", "#475569", 1
            elif nid in prereq_set:
                fill, outline, text_col, bw = "#422006", "#facc15", "#fef08a", 2
            elif nid in dep_set:
                fill, outline, text_col, bw = "#082f49", "#4ade80", "#bbf7d0", 2
            elif nid in ancestor_set:
                fill, outline, text_col, bw = "#172554", "#38bdf8", "#e0f2fe", 2
            else:
                fill, outline, text_col, bw = "#1e293b", cat_col, "#f8fafc", 1.5

            canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=bw)
            short_title = node.title.split(":", 1)[-1].strip()[:12]
            canvas.create_text(cx, cy - 6, text=nid, fill=text_col, font=("Helvetica", 9, "bold"))
            canvas.create_text(cx, cy + 8, text=short_title, fill=text_col, font=("Helvetica", 7))

        # Legend header
        canvas.create_text(
            12,
            12,
            anchor="nw",
            text="Click any node:  [Green=Selected]  [Yellow=Direct Prereq]  [Blue=Ancestor]",
            fill="#94a3b8",
            font=("Helvetica", 8),
        )
        return hitboxes
