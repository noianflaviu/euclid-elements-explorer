"""Interactive Master/Detail desktop GUI for Euclid's Elements Explorer (Book I)."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional, Tuple

from src.gui.geometry_renderer import GeometryCanvasRenderer
from src.gui.tree_renderer import DependencyTreeRenderer, NodeHitbox
from src.services.explorer_service import EuclidExplorerService
from src.services.models import ConstructionInputError
from src.services.validator import ConstructionValidator


class EuclidElementsApp:
    """Presentation layer (Tier 3) implementing Master/Detail proof navigation and animation."""

    BG_DARK = "#0f172a"
    BG_PANEL = "#1e293b"
    BG_CANVAS = "#020617"
    FG_TEXT = "#f8fafc"
    FG_MUTED = "#94a3b8"
    ACCENT = "#38bdf8"
    SUCCESS = "#4ade80"
    DANGER = "#f87171"

    def __init__(self, root: tk.Tk) -> None:
        """Initialize the Master/Detail window, explorer service, and playback state."""
        self._root = root
        self._root.title("Euclid's Elements Explorer — Book I (Master / Detail)")
        self._root.geometry("1280x820")
        self._root.minsize(1060, 680)
        self._root.configure(bg=self.BG_DARK)

        self._service = EuclidExplorerService(initial_proof_id="I.1")
        self._hitboxes: Dict[str, NodeHitbox] = {}
        self._playing = False
        self._after_id: Optional[str] = None
        self._list_ids: List[str] = []

        self._search_var = tk.StringVar(value="")
        self._cat_var = tk.StringVar(value="all")
        self._ax_var = tk.StringVar(value="-1.5")
        self._ay_var = tk.StringVar(value="-0.5")
        self._bx_var = tk.StringVar(value="1.5")
        self._by_var = tk.StringVar(value="-0.5")
        self._delay_var = tk.IntVar(value=1100)

        self._title_var = tk.StringVar(value="")
        self._stmt_var = tk.StringVar(value="")
        self._deps_var = tk.StringVar(value="")
        self._step_info_var = tk.StringVar(value="")
        self._status_var = tk.StringVar(value="Ready. Click any proof node on the left tree or press Play.")

        self._configure_styles()
        self._build_layout()
        self._root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._root.after(80, self._refresh_all)

    def _configure_styles(self) -> None:
        """Apply cohesive dark ttk styling using the cross-platform clam theme."""
        style = ttk.Style(self._root)
        style.theme_use("clam")
        style.configure("TFrame", background=self.BG_DARK)
        style.configure("Panel.TFrame", background=self.BG_PANEL)
        style.configure("TLabelframe", background=self.BG_PANEL, foreground=self.ACCENT, bordercolor="#334155")
        style.configure("TLabelframe.Label", background=self.BG_PANEL, foreground=self.ACCENT, font=("Helvetica", 10, "bold"))
        style.configure("TLabel", background=self.BG_PANEL, foreground=self.FG_TEXT)
        style.configure("TButton", background="#334155", foreground=self.FG_TEXT, padding=5, borderwidth=0)
        style.map("TButton", background=[("active", "#475569")])
        style.configure("Accent.TButton", background="#0284c7", foreground="#ffffff", padding=5, font=("Helvetica", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#0369a1")])
        style.configure("TRadiobutton", background=self.BG_PANEL, foreground=self.FG_TEXT)
        style.map("TRadiobutton", background=[("active", self.BG_PANEL)])

    def _build_layout(self) -> None:
        """Build the split Master View (left DAG + catalog) and Detail View (right canvas)."""
        main = ttk.Frame(self._root)
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # LEFT: Master View
        master = ttk.Frame(main, style="Panel.TFrame", width=455)
        master.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        master.pack_propagate(False)

        tk.Label(master, text="EUCLID'S ELEMENTS (BOOK I)", bg=self.BG_PANEL, fg=self.ACCENT, font=("Helvetica", 13, "bold")).pack(anchor="w", padx=12, pady=(10, 0))
        tk.Label(master, text="Master View — Proof Dependency DAG & Catalog", bg=self.BG_PANEL, fg=self.FG_MUTED, font=("Helvetica", 9)).pack(anchor="w", padx=12, pady=(0, 6))

        filter_box = ttk.LabelFrame(master, text="Search & Category Filter")
        filter_box.pack(fill=tk.X, padx=10, pady=3)
        s_row = ttk.Frame(filter_box, style="Panel.TFrame")
        s_row.pack(fill=tk.X, padx=8, pady=4)
        ttk.Label(s_row, text="Search:").pack(side=tk.LEFT)
        s_entry = ttk.Entry(s_row, textvariable=self._search_var)
        s_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))
        self._search_var.trace_add("write", lambda *_: self._refresh_master())

        c_row = ttk.Frame(filter_box, style="Panel.TFrame")
        c_row.pack(fill=tk.X, padx=8, pady=(0, 4))
        for lbl, val in (("All", "all"), ("Postulate", "postulate"), ("Common", "common_notion"), ("Prop", "proposition")):
            ttk.Radiobutton(c_row, text=lbl, variable=self._cat_var, value=val, command=self._refresh_master).pack(side=tk.LEFT, padx=(0, 6))

        tree_frame = ttk.LabelFrame(master, text="Dependency Tree (Click Node to Inspect)")
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=3)
        self._tree_canvas = tk.Canvas(tree_frame, bg=self.BG_CANVAS, highlightthickness=0)
        self._tree_canvas.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        self._tree_canvas.bind("<Configure>", lambda _e: self._draw_tree())
        self._tree_canvas.bind("<Button-1>", self._on_tree_click)

        list_frame = ttk.LabelFrame(master, text="Filtered Proofs List")
        list_frame.pack(fill=tk.X, padx=10, pady=(3, 8))
        self._proof_list = tk.Listbox(
            list_frame, height=6, bg=self.BG_CANVAS, fg=self.FG_TEXT,
            selectbackground="#0284c7", selectforeground="#ffffff",
            highlightthickness=0, borderwidth=0, font=("Helvetica", 9),
        )
        self._proof_list.pack(fill=tk.X, padx=6, pady=4)
        self._proof_list.bind("<<ListboxSelect>>", self._on_list_select)

        # RIGHT: Detail View
        detail = ttk.Frame(main)
        detail.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        header = ttk.Frame(detail, style="Panel.TFrame")
        header.pack(fill=tk.X, pady=(0, 6))
        tk.Label(header, textvariable=self._title_var, bg=self.BG_PANEL, fg=self.SUCCESS, font=("Helvetica", 13, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(header, textvariable=self._stmt_var, bg=self.BG_PANEL, fg=self.FG_TEXT, wraplength=740, justify=tk.LEFT, font=("Helvetica", 10)).pack(anchor="w", padx=12, pady=1)
        tk.Label(header, textvariable=self._deps_var, bg=self.BG_PANEL, fg=self.FG_MUTED, wraplength=740, justify=tk.LEFT, font=("Courier", 9)).pack(anchor="w", padx=12, pady=(2, 8))

        self._geo_canvas = tk.Canvas(detail, bg=self.BG_CANVAS, highlightthickness=1, highlightbackground="#334155")
        self._geo_canvas.pack(fill=tk.BOTH, expand=True, pady=(0, 6))
        self._geo_canvas.bind("<Configure>", lambda _e: self._draw_geometry())

        step_panel = ttk.Frame(detail, style="Panel.TFrame")
        step_panel.pack(fill=tk.X, pady=(0, 6))
        tk.Label(step_panel, textvariable=self._step_info_var, bg=self.BG_PANEL, fg=self.FG_TEXT, wraplength=740, justify=tk.LEFT, font=("Helvetica", 10)).pack(anchor="w", padx=12, pady=6)

        ctrl_panel = ttk.Frame(detail, style="Panel.TFrame")
        ctrl_panel.pack(fill=tk.X)
        play_row = ttk.Frame(ctrl_panel, style="Panel.TFrame")
        play_row.pack(fill=tk.X, padx=10, pady=(6, 4))
        self._play_btn = ttk.Button(play_row, text="Play Animation", style="Accent.TButton", command=self._toggle_play)
        self._play_btn.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(play_row, text="< Prev", command=self._prev_step).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(play_row, text="Next >", command=self._next_step).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(play_row, text="Reset", command=self._reset_steps).pack(side=tk.LEFT, padx=(0, 12))
        ttk.Label(play_row, text="Delay (ms):").pack(side=tk.LEFT)
        ttk.Scale(play_row, from_=250, to=2500, variable=self._delay_var, length=130).pack(side=tk.LEFT, padx=6)
        ttk.Button(play_row, text="Export Report", command=self._export_report).pack(side=tk.RIGHT)

        pts_row = ttk.Frame(ctrl_panel, style="Panel.TFrame")
        pts_row.pack(fill=tk.X, padx=10, pady=(2, 4))
        for lbl, var in (("A.x:", self._ax_var), ("A.y:", self._ay_var), ("B.x:", self._bx_var), ("B.y:", self._by_var)):
            ttk.Label(pts_row, text=lbl).pack(side=tk.LEFT, padx=(0, 3))
            e = ttk.Entry(pts_row, textvariable=var, width=6)
            e.pack(side=tk.LEFT, padx=(0, 8))
            e.bind("<Return>", lambda _e: self._apply_base_points())
        ttk.Button(pts_row, text="Apply Base Segment AB", command=self._apply_base_points).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(pts_row, text="Tilt Preset", command=self._apply_tilted_preset).pack(side=tk.LEFT)

        self._status_lbl = tk.Label(ctrl_panel, textvariable=self._status_var, bg=self.BG_PANEL, fg=self.SUCCESS, anchor="w", font=("Helvetica", 9))
        self._status_lbl.pack(fill=tk.X, padx=12, pady=(2, 6))

    def _set_status(self, message: str, is_error: bool = False) -> None:
        """Display a success or validation error status message without crashing."""
        self._status_var.set(message)
        self._status_lbl.configure(fg=self.DANGER if is_error else self.SUCCESS)

    def _stop_playback(self) -> None:
        """Stop automatic step playback and reset the Play button text."""
        self._playing = False
        if self._after_id is not None:
            self._root.after_cancel(self._after_id)
            self._after_id = None
        self._play_btn.configure(text="Play Animation")

    def _refresh_all(self) -> None:
        """Refresh both Master View (DAG + list) and Detail View (header + canvas)."""
        self._refresh_master()
        self._refresh_detail()

    def _refresh_master(self) -> None:
        """Update the filtered proof listbox and redraw the Master DAG tree."""
        nodes = self._service.search_nodes(self._search_var.get(), self._cat_var.get())
        self._list_ids = [n.node_id for n in nodes]
        self._proof_list.delete(0, tk.END)
        for idx, n in enumerate(nodes):
            self._proof_list.insert(tk.END, f"[{n.node_id}] {n.title}")
            if n.node_id == self._service.selected_id:
                self._proof_list.selection_set(idx)
        self._draw_tree()

    def _draw_tree(self) -> None:
        """Redraw the Master dependency tree canvas and cache node hitboxes."""
        visible_ids = set(self._list_ids) if self._list_ids else set()
        self._hitboxes = DependencyTreeRenderer.draw_tree(self._tree_canvas, self._service, visible_ids)

    def _refresh_detail(self) -> None:
        """Update proof metadata header, step explanation text, and geometric canvas."""
        d = self._service.active_detail
        step = self._service.current_step()
        self._title_var.set(f"{d.node.title}  ({d.node.category.replace('_', ' ').title()})")
        self._stmt_var.set(d.node.statement)
        prereqs = ", ".join(d.prerequisites) if d.prerequisites else "None (Root Axiom)"
        deps = ", ".join(d.dependents) if d.dependents else "None (Leaf Proposition)"
        self._deps_var.set(f"Direct Prerequisites: {prereqs}   |   Used By: {deps}")
        self._step_info_var.set(
            f"Step {step.step_number} of {self._service.total_steps()}  [{step.reference}]:  {step.explanation}"
        )
        self._draw_geometry()

    def _draw_geometry(self) -> None:
        """Redraw the 2D Euclidean ruler-and-compass canvas."""
        GeometryCanvasRenderer.draw_step(
            self._geo_canvas,
            self._service.active_detail,
            self._service.current_step(),
            self._service.step_index,
        )

    def _select_proof(self, node_id: str) -> None:
        """Select a proof by ID, stop ongoing playback, and refresh both panes."""
        self._stop_playback()
        self._service.select_proof(node_id)
        self._set_status(f"Selected {node_id}: {self._service.active_detail.node.title}")
        self._refresh_all()

    def _on_tree_click(self, event: tk.Event) -> None:
        """Detect clicks on DAG tree nodes and load the clicked proof in Detail View."""
        for nid, (x0, y0, x1, y1) in self._hitboxes.items():
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                self._select_proof(nid)
                return

    def _on_list_select(self, _event: tk.Event) -> None:
        """Load the proof chosen from the filtered catalog listbox."""
        sel = self._proof_list.curselection()
        if not sel:
            return
        nid = self._list_ids[sel[0]]
        if nid != self._service.selected_id:
            self._select_proof(nid)

    def _toggle_play(self) -> None:
        """Start or pause step-by-step animated construction playback."""
        if self._playing:
            self._stop_playback()
            self._set_status("Animation paused.")
            return
        if self._service.is_at_last_step():
            self._service.reset_steps()
            self._refresh_detail()
        self._playing = True
        self._play_btn.configure(text="Pause Animation")
        self._set_status("Playing construction step by step...")
        self._schedule_next_step()

    def _schedule_next_step(self) -> None:
        """Schedule the next animation frame according to the validated delay slider."""
        delay = ConstructionValidator.validate_delay_ms(int(self._delay_var.get()))
        self._after_id = self._root.after(delay, self._animation_tick)

    def _animation_tick(self) -> None:
        """Advance one step during automatic playback and stop at the final step."""
        if not self._playing:
            return
        if self._service.is_at_last_step():
            self._stop_playback()
            self._set_status("Construction complete (Q.E.D.).")
            return
        self._service.next_step()
        self._refresh_detail()
        if self._service.is_at_last_step():
            self._stop_playback()
            self._set_status("Construction complete (Q.E.D.).")
        else:
            self._schedule_next_step()

    def _next_step(self) -> None:
        """Advance manually to the next construction step."""
        self._stop_playback()
        self._service.next_step()
        self._refresh_detail()

    def _prev_step(self) -> None:
        """Step backward manually to the previous construction step."""
        self._stop_playback()
        self._service.prev_step()
        self._refresh_detail()

    def _reset_steps(self) -> None:
        """Reset the active construction back to step 1."""
        self._stop_playback()
        self._service.reset_steps()
        self._set_status("Reset to Step 1.")
        self._refresh_detail()

    def _apply_base_points(self) -> None:
        """Validate user-typed coordinates (A, B) and recompute the Euclidean construction."""
        try:
            a, b = ConstructionValidator.parse_base_points(
                self._ax_var.get(), self._ay_var.get(), self._bx_var.get(), self._by_var.get()
            )
        except ConstructionInputError as exc:
            self._set_status(f"Invalid coordinates: {exc}", is_error=True)
            messagebox.showerror("Coordinate Validation Error", str(exc))
            return

        self._service.update_base_points(a, b)
        self._set_status(f"Updated base segment AB: A=({a.x:.2f}, {a.y:.2f}), B=({b.x:.2f}, {b.y:.2f})")
        self._refresh_detail()

    def _apply_tilted_preset(self) -> None:
        """Load an oblique segment AB preset to prove constructions are rotation-invariant."""
        self._ax_var.set("-1.8")
        self._ay_var.set("-1.0")
        self._bx_var.set("1.4")
        self._by_var.set("0.6")
        self._apply_base_points()

    def _export_report(self) -> None:
        """Export the active proof's dependency tree and steps to a text file."""
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(self._service.export_proof_report())
            self._set_status(f"Exported proof report to {path}")
        except OSError as exc:
            self._set_status(f"Export failed: {exc}", is_error=True)
            messagebox.showerror("Export Error", str(exc))

    def _on_close(self) -> None:
        """Cancel pending animation timers cleanly before destroying the window."""
        self._stop_playback()
        self._root.destroy()


def launch_app() -> None:
    """Create the root Tkinter window and run Euclid's Elements Explorer."""
    root = tk.Tk()
    EuclidElementsApp(root)
    root.mainloop()


if __name__ == "__main__":
    launch_app()
