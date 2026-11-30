"""
GUI application for Mini-Courier Planner using CustomTkinter.

Modern dashboard design with left sidebar navigation, stat cards,
styled tables, and multiple screens for each step of the planning pipeline.
"""

import sys
import os
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk

from core.models import PlanResult
from core.datasets import small_dataset, generate_dataset
from core.planner import plan_trip

# ═══════════════════════════════════════════════════════════════ palette
BG             = "#F0F2F5"
BG_CARD        = "#FFFFFF"
BG_SIDEBAR     = "#0F172A"
BG_SIDEBAR_HV  = "#1E293B"
BG_SIDEBAR_ACT = "#2563EB"
ACCENT         = "#2563EB"
ACCENT_HOVER   = "#1D4ED8"
ACCENT_LIGHT   = "#EFF6FF"
ACCENT_MUTED   = "#DBEAFE"
TEXT_PRIMARY    = "#0F172A"
TEXT_SECONDARY  = "#475569"
TEXT_TERTIARY   = "#94A3B8"
TEXT_ON_DARK    = "#E2E8F0"
TEXT_SIDEBAR_DIM = "#64748B"
WHITE           = "#FFFFFF"
GREEN           = "#16A34A"
GREEN_BG        = "#F0FDF4"
GREEN_BORDER    = "#BBF7D0"
RED             = "#DC2626"
RED_BG          = "#FEF2F2"
RED_BORDER      = "#FECACA"
AMBER           = "#D97706"
AMBER_BG        = "#FFFBEB"
PURPLE          = "#7C3AED"
PURPLE_BG       = "#F5F3FF"
BORDER          = "#E2E8F0"
BORDER_LIGHT    = "#F1F5F9"
TABLE_STRIPE    = "#F8FAFC"
SHADOW          = "#CBD5E1"

FONT_FAMILY     = "Segoe UI"
MONO_FAMILY     = "Consolas"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ═══════════════════════════════════════════════════════════════ icons
ICO = {
    "parcels":     "📦",
    "priority":    "🔀",
    "packing":     "🎒",
    "paths":       "📍",
    "route":       "🚚",
    "performance": "📊",
    "lookup":      "🔍",
}


class CourierApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Mini-Courier Planner")
        self.geometry("1360x860")
        self.minsize(1100, 720)
        self.configure(fg_color=BG)

        self.result: PlanResult = None
        self.nodes = None
        self.parcels = None
        self.edges = None
        self.graph = None
        self._active_btn = None

        self._build_layout()
        self._show_screen("parcels")

    # ══════════════════════════════════════════════════════════ layout
    def _build_layout(self):
        # Main horizontal container
        main = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        main.pack(fill="both", expand=True)

        # ── Sidebar ──
        sidebar = ctk.CTkFrame(main, width=260, fg_color=BG_SIDEBAR, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo / brand
        logo_frame = ctk.CTkFrame(sidebar, fg_color="transparent", height=72)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)

        ctk.CTkLabel(
            logo_frame, text="🚚  Mini-Courier",
            font=ctk.CTkFont(family=FONT_FAMILY, size=20, weight="bold"),
            text_color=WHITE
        ).pack(side="left", padx=20, pady=20)

        # Thin accent line
        ctk.CTkFrame(sidebar, fg_color=ACCENT, height=2, corner_radius=0).pack(fill="x", padx=16)

        # ── Controls section ──
        ctrl_label = ctk.CTkLabel(sidebar, text="CONTROLS",
                                  font=ctk.CTkFont(family=FONT_FAMILY, size=10, weight="bold"),
                                  text_color=TEXT_SIDEBAR_DIM)
        ctrl_label.pack(anchor="w", padx=20, pady=(20, 8))

        # Dataset picker
        self.dataset_var = ctk.StringVar(value="Small (15 parcels)")
        datasets = ["Small (15 parcels)", "Random 50", "Random 100", "Random 200"]
        self.dataset_menu = ctk.CTkOptionMenu(
            sidebar, variable=self.dataset_var, values=datasets,
            fg_color=BG_SIDEBAR_HV, button_color="#334155", button_hover_color="#475569",
            dropdown_fg_color=WHITE, dropdown_text_color=TEXT_PRIMARY,
            text_color=TEXT_ON_DARK, width=220, height=34, corner_radius=8,
            font=ctk.CTkFont(family=FONT_FAMILY, size=12)
        )
        self.dataset_menu.pack(padx=20, pady=(0, 8))

        # Capacity
        cap_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        cap_frame.pack(fill="x", padx=20, pady=(0, 4))
        ctk.CTkLabel(cap_frame, text="Capacity (kg)", text_color=TEXT_SIDEBAR_DIM,
                     font=ctk.CTkFont(family=FONT_FAMILY, size=11)).pack(anchor="w")
        self.cap_var = ctk.StringVar(value="40")
        self.cap_entry = ctk.CTkEntry(
            sidebar, textvariable=self.cap_var, width=220, height=34,
            fg_color=BG_SIDEBAR_HV, text_color=WHITE,
            border_color="#334155", border_width=1, corner_radius=8,
            font=ctk.CTkFont(family=FONT_FAMILY, size=12),
            placeholder_text="e.g. 40",
            placeholder_text_color=TEXT_SIDEBAR_DIM,
        )
        self.cap_entry.pack(padx=20, pady=(0, 12))

        # Plan button
        self.plan_btn = ctk.CTkButton(
            sidebar, text="▶  Plan Trip", command=self._plan_trip,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            text_color=WHITE, font=ctk.CTkFont(family=FONT_FAMILY, size=14, weight="bold"),
            height=42, width=220, corner_radius=10
        )
        self.plan_btn.pack(padx=20, pady=(0, 20))

        # Divider
        ctk.CTkFrame(sidebar, fg_color="#1E293B", height=1).pack(fill="x", padx=16, pady=4)

        # ── Navigation ──
        nav_label = ctk.CTkLabel(sidebar, text="SCREENS",
                                 font=ctk.CTkFont(family=FONT_FAMILY, size=10, weight="bold"),
                                 text_color=TEXT_SIDEBAR_DIM)
        nav_label.pack(anchor="w", padx=20, pady=(12, 6))

        screens = [
            ("Parcels",          "parcels"),
            ("Prioritization",   "priority"),
            ("Packing Plan",     "packing"),
            ("Shortest Paths",   "paths"),
            ("Route",            "route"),
            ("Performance",      "performance"),
            ("Lookup",           "lookup"),
        ]
        self._nav_btns = {}
        for label, key in screens:
            icon = ICO.get(key, "")
            btn = ctk.CTkButton(
                sidebar, text=f"  {icon}   {label}",
                command=lambda k=key: self._show_screen(k),
                fg_color="transparent", text_color=TEXT_ON_DARK,
                hover_color=BG_SIDEBAR_HV, anchor="w",
                font=ctk.CTkFont(family=FONT_FAMILY, size=13),
                height=38, corner_radius=8
            )
            btn.pack(padx=12, pady=1, fill="x")
            self._nav_btns[key] = btn

        # Version tag at bottom
        ctk.CTkLabel(sidebar, text="DAA Capstone • Himalaya",
                     text_color=TEXT_SIDEBAR_DIM,
                     font=ctk.CTkFont(family=FONT_FAMILY, size=10)
                     ).pack(side="bottom", pady=16)

        # ── Content area ──
        right = ctk.CTkFrame(main, fg_color=BG, corner_radius=0)
        right.pack(side="left", fill="both", expand=True)

        # Top bar with status
        self.top_bar = ctk.CTkFrame(right, fg_color=BG_CARD, corner_radius=0, height=52)
        self.top_bar.pack(fill="x")
        self.top_bar.pack_propagate(False)

        self.screen_title_var = ctk.StringVar(value="📦  All Parcels")
        ctk.CTkLabel(
            self.top_bar, textvariable=self.screen_title_var,
            font=ctk.CTkFont(family=FONT_FAMILY, size=18, weight="bold"),
            text_color=TEXT_PRIMARY
        ).pack(side="left", padx=24, pady=12)

        self.status_var = ctk.StringVar(value="Load a dataset and click Plan Trip to begin.")
        self.status_lbl = ctk.CTkLabel(
            self.top_bar, textvariable=self.status_var,
            font=ctk.CTkFont(family=FONT_FAMILY, size=11),
            text_color=TEXT_TERTIARY
        )
        self.status_lbl.pack(side="right", padx=24, pady=12)

        # Thin border under top bar
        ctk.CTkFrame(right, fg_color=BORDER, height=1, corner_radius=0).pack(fill="x")

        # Scrollable content
        self.content = ctk.CTkScrollableFrame(right, fg_color=BG, corner_radius=0)
        self.content.pack(fill="both", expand=True)

        self.current_screen = None

    # ══════════════════════════════════════════════════════════ helpers
    def _set_active_nav(self, key):
        for k, btn in self._nav_btns.items():
            if k == key:
                btn.configure(fg_color=BG_SIDEBAR_ACT, text_color=WHITE)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_ON_DARK)

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _card(self, parent, **pack_kw):
        """A white rounded card with subtle shadow effect."""
        # Outer shadow frame
        outer = ctk.CTkFrame(parent, fg_color=BG, corner_radius=14)
        outer.pack(fill="both", expand=True, padx=16, pady=8, **pack_kw)
        # Inner card
        card = ctk.CTkFrame(outer, fg_color=BG_CARD, corner_radius=12,
                            border_color=BORDER, border_width=1)
        card.pack(fill="both", expand=True, padx=1, pady=1)
        return card

    def _stat_card(self, parent, icon, label, value, color=ACCENT):
        """A compact stat tile (icon + label + big number)."""
        frame = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=12,
                             border_color=BORDER, border_width=1, height=90)
        frame.pack(side="left", fill="both", expand=True, padx=6, pady=0)
        frame.pack_propagate(False)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=12)

        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.pack(fill="x")
        ctk.CTkLabel(top, text=icon, font=ctk.CTkFont(size=18)).pack(side="left")
        ctk.CTkLabel(top, text=f"  {label}",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=11),
                     text_color=TEXT_SECONDARY).pack(side="left")

        ctk.CTkLabel(inner, text=str(value),
                     font=ctk.CTkFont(family=FONT_FAMILY, size=24, weight="bold"),
                     text_color=color, anchor="w").pack(anchor="w", pady=(4, 0))
        return frame

    def _section_badge(self, parent, text, bg=ACCENT_LIGHT, fg=ACCENT):
        """Small colored badge / section header."""
        badge = ctk.CTkFrame(parent, fg_color=bg, corner_radius=6)
        badge.pack(anchor="w", padx=16, pady=(16, 6))
        ctk.CTkLabel(badge, text=f"  {text}  ",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=11, weight="bold"),
                     text_color=fg).pack(padx=8, pady=4)

    def _build_table(self, parent, headers, rows, highlight_col=None):
        """Render a styled table with alternating rows — all cells left-aligned."""
        table = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=0)
        table.pack(fill="x", padx=12, pady=(4, 8))

        num_cols = len(headers)
        # All columns share a uniform group so they get equal width,
        # and every label is sticky="w" for consistent left alignment.
        for c in range(num_cols):
            table.grid_columnconfigure(c, weight=1, uniform="col")

        # Header row — place labels directly in the table grid
        for col, h in enumerate(headers):
            lbl = ctk.CTkLabel(table, text=h,
                               font=ctk.CTkFont(family=FONT_FAMILY, size=12, weight="bold"),
                               text_color=ACCENT, fg_color=ACCENT_LIGHT,
                               anchor="w")
            lbl.grid(row=0, column=col, padx=0, pady=0, sticky="ew")
            # Inner padding via the label's own padx
            lbl.configure(padx=12, pady=8)

        # Data rows
        for r, row_data in enumerate(rows, 1):
            row_bg = TABLE_STRIPE if r % 2 == 0 else BG_CARD
            for col, val in enumerate(row_data):
                tc = ACCENT if (highlight_col is not None and col == highlight_col) else TEXT_PRIMARY
                lbl = ctk.CTkLabel(table, text=str(val),
                                   font=ctk.CTkFont(family=FONT_FAMILY, size=12),
                                   text_color=tc, fg_color=row_bg,
                                   anchor="w")
                lbl.grid(row=r, column=col, padx=0, pady=0, sticky="ew")
                lbl.configure(padx=12, pady=6)

        # Bottom border
        border = ctk.CTkFrame(table, fg_color=BORDER, height=1, corner_radius=0)
        border.grid(row=len(rows) + 1, column=0, columnspan=num_cols, sticky="ew")

        return table

    def _load_dataset(self):
        choice = self.dataset_var.get()
        if choice.startswith("Small"):
            self.nodes, self.parcels, self.edges = small_dataset()
        elif "50" in choice:
            self.nodes, self.parcels, self.edges = generate_dataset(50)
        elif "100" in choice:
            self.nodes, self.parcels, self.edges = generate_dataset(100)
        elif "200" in choice:
            self.nodes, self.parcels, self.edges = generate_dataset(200)
        else:
            self.nodes, self.parcels, self.edges = small_dataset()

    def _plan_trip(self):
        self._load_dataset()
        try:
            cap = int(self.cap_var.get())
        except ValueError:
            cap = 40
            self.cap_var.set("40")

        from core.graph import Graph
        self.graph = Graph(self.nodes)
        for u, v in self.edges:
            self.graph.add_edge(u, v)

        self.result = plan_trip(self.nodes, self.parcels, self.edges, capacity=cap)

        status = (f"✅  Value: {self.result.total_value}  •  "
                  f"Weight: {self.result.total_weight}/{self.result.capacity} kg  •  "
                  f"Distance: {self.result.nn_distance:.1f} km  •  "
                  f"Stops: {len(self.result.stops)}")
        self.status_var.set(status)
        self._show_screen(self.current_screen or "parcels")

    def _show_screen(self, screen):
        self.current_screen = screen
        self._set_active_nav(screen)
        self._clear_content()

        titles = {
            "parcels": "📦  All Parcels",
            "priority": "🔀  Prioritization",
            "packing": "🎒  Packing Plan",
            "paths": "📍  Shortest Paths",
            "route": "🚚  Delivery Route",
            "performance": "📊  Performance",
            "lookup": "🔍  Parcel Lookup",
        }
        self.screen_title_var.set(titles.get(screen, screen.title()))

        getattr(self, f"_screen_{screen}", lambda: None)()

    # ══════════════════════════════════════════════════════════ screens

    def _screen_parcels(self):
        if self.parcels is None:
            self._load_dataset()

        # Stat row
        stats = ctk.CTkFrame(self.content, fg_color="transparent")
        stats.pack(fill="x", padx=16, pady=(12, 4))

        total = len(self.parcels)
        total_wt = sum(p.weight_kg for p in self.parcels)
        total_val = sum(p.value() for p in self.parcels)
        avg_pri = sum(p.priority for p in self.parcels) / total if total else 0

        self._stat_card(stats, "📦", "Total Parcels", total, ACCENT)
        self._stat_card(stats, "⚖️", "Total Weight", f"{total_wt} kg", TEXT_PRIMARY)
        self._stat_card(stats, "💎", "Total Value", total_val, PURPLE)
        self._stat_card(stats, "⭐", "Avg Priority", f"{avg_pri:.1f}", AMBER)

        # Table
        card = self._card(self.content)
        headers = ["ID", "Destination", "Weight (kg)", "Priority", "Deadline (h)", "Value"]
        rows = []
        for p in self.parcels:
            rows.append([p.id, str(p.dest), f"{p.weight_kg}", str(p.priority),
                         f"{p.deadline_hours}", str(p.value())])
        self._build_table(card, headers, rows)

    def _screen_priority(self):
        if self.result is None:
            self._empty_state("Run Plan Trip first to see sorted parcels.")
            return

        # Before sort
        self._section_badge(self.content, "BEFORE SORT — Original Order", AMBER_BG, AMBER)
        card1 = self._card(self.content)
        headers = ["ID", "Destination", "Weight", "Priority", "Deadline", "Value"]
        rows1 = [[p.id, str(p.dest), f"{p.weight_kg} kg", str(p.priority),
                   f"{p.deadline_hours}h", str(p.value())] for p in self.parcels]
        self._build_table(card1, headers, rows1)

        # After sort
        self._section_badge(self.content, "AFTER MERGE SORT — Deadline ↑, Priority ↓", GREEN_BG, GREEN)
        card2 = self._card(self.content)
        rows2 = [[p.id, str(p.dest), f"{p.weight_kg} kg", str(p.priority),
                   f"{p.deadline_hours}h", str(p.value())] for p in self.result.sorted_parcels]
        self._build_table(card2, headers, rows2, highlight_col=3)

    def _screen_packing(self):
        if self.result is None:
            self._empty_state("Run Plan Trip first to see the packing plan.")
            return

        # Stat cards
        stats = ctk.CTkFrame(self.content, fg_color="transparent")
        stats.pack(fill="x", padx=16, pady=(12, 4))

        pct = int(100 * self.result.total_weight / self.result.capacity) if self.result.capacity > 0 else 0
        self._stat_card(stats, "💎", "Total Value", self.result.total_value, ACCENT)
        self._stat_card(stats, "⚖️", "Weight Used", f"{self.result.total_weight}/{self.result.capacity} kg", TEXT_PRIMARY)
        self._stat_card(stats, "📈", "Utilization", f"{pct}%", GREEN if pct >= 70 else AMBER)
        self._stat_card(stats, "📦", "Loaded", f"{len(self.result.chosen_parcels)}/{len(self.result.chosen_parcels) + len(self.result.not_loaded)}", ACCENT)

        # Capacity bar
        bar_card = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=12,
                                border_color=BORDER, border_width=1)
        bar_card.pack(fill="x", padx=22, pady=8)

        bar_inner = ctk.CTkFrame(bar_card, fg_color="transparent")
        bar_inner.pack(fill="x", padx=20, pady=14)

        ctk.CTkLabel(bar_inner, text="Capacity",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=12, weight="bold"),
                     text_color=TEXT_SECONDARY).pack(anchor="w")

        bar = ctk.CTkProgressBar(bar_inner, height=20,
                                  progress_color=GREEN if pct <= 90 else RED,
                                  fg_color=BORDER_LIGHT, corner_radius=10)
        bar.set(min(pct / 100, 1.0))
        bar.pack(fill="x", pady=(6, 2))

        ctk.CTkLabel(bar_inner, text=f"{self.result.total_weight} kg / {self.result.capacity} kg  ({pct}%)",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=11),
                     text_color=TEXT_TERTIARY).pack(anchor="e")

        # Loaded parcels
        self._section_badge(self.content, f"LOADED — {len(self.result.chosen_parcels)} parcels", GREEN_BG, GREEN)
        card_loaded = self._card(self.content)
        headers = ["ID", "Destination", "Weight", "Value"]
        rows_loaded = [[p.id, str(p.dest), f"{p.weight_kg} kg", str(p.value())]
                       for p in self.result.chosen_parcels]
        self._build_table(card_loaded, headers, rows_loaded)

        # Not loaded
        if self.result.not_loaded:
            self._section_badge(self.content, f"NOT LOADED — {len(self.result.not_loaded)} parcels", RED_BG, RED)
            card_not = self._card(self.content)
            rows_not = [[p.id, str(p.dest), f"{p.weight_kg} kg", str(p.value())]
                        for p in self.result.not_loaded]
            self._build_table(card_not, headers, rows_not)

        # DP backtrack steps
        self._section_badge(self.content, "DP BACKTRACK STEPS", PURPLE_BG, PURPLE)
        dp_card = self._card(self.content)
        dp_frame = ctk.CTkFrame(dp_card, fg_color=BG_CARD, corner_radius=0)
        dp_frame.pack(fill="x", padx=12, pady=12)
        for i, step in enumerate(self.result.dp_steps):
            bg = TABLE_STRIPE if i % 2 == 0 else BG_CARD
            row = ctk.CTkFrame(dp_frame, fg_color=bg, height=28)
            row.pack(fill="x")
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"  {step}",
                         font=ctk.CTkFont(family=MONO_FAMILY, size=11),
                         text_color=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=12, pady=2)

    def _screen_paths(self):
        if self.result is None:
            self._empty_state("Run Plan Trip first to see shortest paths.")
            return

        nodes_dict = {n.index: n for n in self.nodes}

        # Stop selector
        pick_card = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=12,
                                  border_color=BORDER, border_width=1)
        pick_card.pack(fill="x", padx=22, pady=(12, 8))

        pick_inner = ctk.CTkFrame(pick_card, fg_color="transparent")
        pick_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(pick_inner, text="Select destination:",
                     text_color=TEXT_SECONDARY,
                     font=ctk.CTkFont(family=FONT_FAMILY, size=13)).pack(side="left")

        stop_names = [f"{s}: {nodes_dict[s].name}" if s in nodes_dict else f"{s}: Node {s}"
                      for s in self.result.stops]

        self.path_var = ctk.StringVar(value=stop_names[0] if stop_names else "")
        menu = ctk.CTkOptionMenu(
            pick_inner, variable=self.path_var, values=stop_names,
            fg_color=ACCENT, button_color=ACCENT_HOVER,
            button_hover_color=BG_SIDEBAR,
            dropdown_fg_color=WHITE, dropdown_text_color=TEXT_PRIMARY,
            text_color=WHITE, corner_radius=8, height=34,
            font=ctk.CTkFont(family=FONT_FAMILY, size=12),
            command=lambda _: self._update_path_display()
        )
        menu.pack(side="left", padx=12)

        # Display area
        card = self._card(self.content)
        self.path_display = ctk.CTkFrame(card, fg_color=BG_CARD, corner_radius=0)
        self.path_display.pack(fill="both", expand=True, padx=4, pady=4)
        self._update_path_display()

    def _update_path_display(self):
        for w in self.path_display.winfo_children():
            w.destroy()

        val = self.path_var.get()
        if not val:
            return
        stop = int(val.split(":")[0])

        depot_dist = self.result.dist_matrix[0]
        depot_prev = self.result.prev_matrix[0]
        path, trace = self.graph.backtrack_path(depot_prev, stop)

        nodes_dict = {n.index: n for n in self.nodes}
        name = nodes_dict[stop].name if stop in nodes_dict else f"Node {stop}"

        # Path info card
        info = ctk.CTkFrame(self.path_display, fg_color=ACCENT_LIGHT, corner_radius=10)
        info.pack(fill="x", padx=12, pady=(12, 8))

        info_inner = ctk.CTkFrame(info, fg_color="transparent")
        info_inner.pack(fill="x", padx=16, pady=14)

        ctk.CTkLabel(info_inner,
                     text=f"Depot  →  {name} (node {stop})",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=16, weight="bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w")

        dist_row = ctk.CTkFrame(info_inner, fg_color="transparent")
        dist_row.pack(anchor="w", pady=(6, 0))
        ctk.CTkLabel(dist_row, text=f"{depot_dist[stop]:.2f} km",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=22, weight="bold"),
                     text_color=ACCENT).pack(side="left")

        ctk.CTkLabel(info_inner,
                     text=f"Path: {' → '.join(str(n) for n in path)}",
                     text_color=TEXT_SECONDARY,
                     font=ctk.CTkFont(family=FONT_FAMILY, size=12)).pack(anchor="w", pady=(6, 0))

        ctk.CTkLabel(info_inner,
                     text=f"Backtrack: {trace}",
                     text_color=TEXT_TERTIARY,
                     font=ctk.CTkFont(family=MONO_FAMILY, size=11)).pack(anchor="w", pady=(2, 0))

        # dist[] table
        self._section_badge(self.path_display, "DIJKSTRA dist[] FROM DEPOT")
        table_frame = ctk.CTkFrame(self.path_display, fg_color=BG_CARD, corner_radius=0)
        table_frame.pack(fill="x", padx=12, pady=(0, 8))

        headers = ["Node", "Name", "Distance (km)"]
        rows = []
        for v in sorted(depot_dist.keys()):
            vname = nodes_dict[v].name if v in nodes_dict else f"Node {v}"
            rows.append([str(v), vname, f"{depot_dist[v]:.2f}"])
        self._build_table(self.path_display, headers, rows, highlight_col=2)

        # Map
        self._draw_path_map(path)

    def _draw_path_map(self, path):
        try:
            import tkintermapview
            nodes_dict = {n.index: n for n in self.nodes}

            map_frame = ctk.CTkFrame(self.path_display, fg_color=BG_CARD,
                                      corner_radius=12, border_color=BORDER, border_width=1)
            map_frame.pack(fill="both", expand=True, padx=12, pady=10)

            map_widget = tkintermapview.TkinterMapView(map_frame, width=600, height=320,
                                                        corner_radius=10)
            map_widget.pack(fill="both", expand=True, padx=4, pady=4)

            lats = [nodes_dict[n].lat for n in path if n in nodes_dict]
            lons = [nodes_dict[n].lon for n in path if n in nodes_dict]
            if lats and lons:
                map_widget.set_position((min(lats) + max(lats)) / 2,
                                        (min(lons) + max(lons)) / 2)
                map_widget.set_zoom(12)

            coords = []
            for n in path:
                if n in nodes_dict:
                    node = nodes_dict[n]
                    map_widget.set_marker(node.lat, node.lon, text=f"{n}: {node.name}")
                    coords.append((node.lat, node.lon))
            if len(coords) >= 2:
                map_widget.set_path(coords)

        except Exception:
            self._draw_path_fallback(path)

    def _draw_path_fallback(self, path):
        try:
            import matplotlib
            matplotlib.use("TkAgg")
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

            nodes_dict = {n.index: n for n in self.nodes}
            fig = Figure(figsize=(6, 3.5), dpi=100)
            fig.patch.set_facecolor(BG_CARD)
            ax = fig.add_subplot(111)
            ax.set_facecolor(BG)
            ax.tick_params(colors=TEXT_SECONDARY, labelsize=8)
            for spine in ax.spines.values():
                spine.set_color(BORDER)

            for n in self.nodes:
                color = RED if n.index == 0 else ACCENT
                ax.plot(n.lon, n.lat, 'o', color=color, markersize=8, zorder=5)
                ax.annotate(f" {n.index}", (n.lon, n.lat), color=TEXT_PRIMARY,
                           fontsize=8, ha='left', va='bottom')

            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                if u in nodes_dict and v in nodes_dict:
                    ax.plot([nodes_dict[u].lon, nodes_dict[v].lon],
                           [nodes_dict[u].lat, nodes_dict[v].lat],
                           '-', color=ACCENT, linewidth=2.5, zorder=3)

            ax.set_xlabel("Longitude", color=TEXT_SECONDARY, fontsize=9)
            ax.set_ylabel("Latitude", color=TEXT_SECONDARY, fontsize=9)
            ax.set_title("Path Map", color=TEXT_PRIMARY, fontweight='bold', fontsize=12)
            ax.grid(True, alpha=0.1)
            fig.tight_layout()

            canvas = FigureCanvasTkAgg(fig, master=self.path_display)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=8)
        except Exception:
            ctk.CTkLabel(self.path_display,
                         text="Map unavailable — install tkintermapview or matplotlib",
                         text_color=TEXT_TERTIARY).pack(pady=20)

    def _screen_route(self):
        if self.result is None:
            self._empty_state("Run Plan Trip first to see the delivery route.")
            return

        nodes_dict = {n.index: n for n in self.nodes}

        # Stat cards
        stats = ctk.CTkFrame(self.content, fg_color="transparent")
        stats.pack(fill="x", padx=16, pady=(12, 4))

        self._stat_card(stats, "🚚", "NN Distance", f"{self.result.nn_distance:.1f} km", ACCENT)
        self._stat_card(stats, "📍", "Stops", len(self.result.stops), TEXT_PRIMARY)

        if self.result.optimal_tour is not None:
            self._stat_card(stats, "🏆", "Optimal", f"{self.result.optimal_distance:.1f} km", GREEN)
            ratio = self.result.nn_distance / self.result.optimal_distance if self.result.optimal_distance > 0 else 1
            self._stat_card(stats, "📐", "NN / Optimal", f"{ratio:.3f}", AMBER)
        else:
            self._stat_card(stats, "🏆", "Optimal", "N/A (too many)", TEXT_TERTIARY)
            self._stat_card(stats, "🔢", "Legs", len(self.result.leg_distances), PURPLE)

        # Tour display
        self._section_badge(self.content, "NEAREST-NEIGHBOUR TOUR")
        tour_card = self._card(self.content)
        tour_inner = ctk.CTkFrame(tour_card, fg_color="transparent")
        tour_inner.pack(fill="x", padx=16, pady=14)

        # Build visual tour path
        tour_parts = []
        for n in self.result.nn_tour:
            name = nodes_dict[n].name if n in nodes_dict else f"Node {n}"
            tour_parts.append(f"{name} ({n})")
        tour_text = "  →  ".join(tour_parts)

        ctk.CTkLabel(tour_inner, text=tour_text, wraplength=850, anchor="w",
                     text_color=TEXT_PRIMARY,
                     font=ctk.CTkFont(family=FONT_FAMILY, size=12)).pack(anchor="w")

        # Leg distances table
        self._section_badge(self.content, "LEG DISTANCES")
        leg_card = self._card(self.content)
        headers = ["Leg", "From", "To", "Distance (km)"]
        rows = []
        for i, leg_d in enumerate(self.result.leg_distances):
            src = self.result.nn_tour[i]
            dst = self.result.nn_tour[i + 1]
            src_name = nodes_dict[src].name if src in nodes_dict else f"Node {src}"
            dst_name = nodes_dict[dst].name if dst in nodes_dict else f"Node {dst}"
            rows.append([f"Leg {i + 1}", src_name, dst_name, f"{leg_d:.2f}"])
        self._build_table(leg_card, headers, rows, highlight_col=3)

        # Optimal tour (if available)
        if self.result.optimal_tour is not None:
            self._section_badge(self.content, "BRUTE-FORCE OPTIMAL TOUR", GREEN_BG, GREEN)
            opt_card = self._card(self.content)
            opt_inner = ctk.CTkFrame(opt_card, fg_color="transparent")
            opt_inner.pack(fill="x", padx=16, pady=14)

            opt_parts = []
            for n in self.result.optimal_tour:
                name = nodes_dict[n].name if n in nodes_dict else f"Node {n}"
                opt_parts.append(f"{name} ({n})")

            ctk.CTkLabel(opt_inner, text="  →  ".join(opt_parts),
                         wraplength=850, anchor="w", text_color=TEXT_PRIMARY,
                         font=ctk.CTkFont(family=FONT_FAMILY, size=12)).pack(anchor="w")
            ctk.CTkLabel(opt_inner, text=f"Distance: {self.result.optimal_distance:.2f} km",
                         font=ctk.CTkFont(family=FONT_FAMILY, size=14, weight="bold"),
                         text_color=GREEN).pack(anchor="w", pady=(4, 0))

        # Route map
        self._draw_route_map()

    def _draw_route_map(self):
        try:
            import tkintermapview
            nodes_dict = {n.index: n for n in self.nodes}

            map_card = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=12,
                                     border_color=BORDER, border_width=1)
            map_card.pack(fill="both", expand=True, padx=22, pady=10)

            map_widget = tkintermapview.TkinterMapView(map_card, width=700, height=380,
                                                        corner_radius=10)
            map_widget.pack(fill="both", expand=True, padx=4, pady=4)

            lats = [nodes_dict[n].lat for n in self.result.nn_tour if n in nodes_dict]
            lons = [nodes_dict[n].lon for n in self.result.nn_tour if n in nodes_dict]
            if lats and lons:
                map_widget.set_position((min(lats) + max(lats)) / 2,
                                        (min(lons) + max(lons)) / 2)
                map_widget.set_zoom(12)

            depot = nodes_dict[0]
            map_widget.set_marker(depot.lat, depot.lon, text="🏠 DEPOT")

            for i, stop in enumerate(self.result.nn_tour[1:-1], 1):
                if stop in nodes_dict:
                    node = nodes_dict[stop]
                    map_widget.set_marker(node.lat, node.lon,
                                          text=f"#{i}: {node.name}")

            coords = []
            for n in self.result.nn_tour_expanded:
                if n in nodes_dict:
                    node = nodes_dict[n]
                    coords.append((node.lat, node.lon))
            if len(coords) >= 2:
                map_widget.set_path(coords)

        except Exception:
            self._draw_route_fallback()

    def _draw_route_fallback(self):
        try:
            import matplotlib
            matplotlib.use("TkAgg")
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

            nodes_dict = {n.index: n for n in self.nodes}
            fig = Figure(figsize=(7, 4), dpi=100)
            fig.patch.set_facecolor(BG_CARD)
            ax = fig.add_subplot(111)
            ax.set_facecolor(BG)
            ax.tick_params(colors=TEXT_SECONDARY, labelsize=8)
            for spine in ax.spines.values():
                spine.set_color(BORDER)

            for n in self.nodes:
                color = RED if n.index == 0 else (GREEN if n.index in self.result.stops else TEXT_TERTIARY)
                size = 12 if n.index == 0 else 8
                ax.plot(n.lon, n.lat, 'o', color=color, markersize=size, zorder=5)
                ax.annotate(f" {n.index}: {n.name[:12]}", (n.lon, n.lat),
                           color=TEXT_PRIMARY, fontsize=7)

            for i in range(len(self.result.nn_tour) - 1):
                u = self.result.nn_tour[i]
                v = self.result.nn_tour[i + 1]
                if u in nodes_dict and v in nodes_dict:
                    ax.annotate("", xy=(nodes_dict[v].lon, nodes_dict[v].lat),
                               xytext=(nodes_dict[u].lon, nodes_dict[u].lat),
                               arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2))

            ax.set_xlabel("Longitude", color=TEXT_SECONDARY, fontsize=9)
            ax.set_ylabel("Latitude", color=TEXT_SECONDARY, fontsize=9)
            ax.set_title("Delivery Route", color=TEXT_PRIMARY, fontweight='bold', fontsize=12)
            ax.grid(True, alpha=0.1)
            fig.tight_layout()

            map_card = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=12,
                                     border_color=BORDER, border_width=1)
            map_card.pack(fill="both", expand=True, padx=22, pady=10)
            canvas = FigureCanvasTkAgg(fig, master=map_card)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)
        except Exception:
            ctk.CTkLabel(self.content,
                         text="Map unavailable — install matplotlib",
                         text_color=TEXT_TERTIARY).pack(pady=20)

    def _screen_performance(self):
        # Controls card
        ctrl_card = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=12,
                                  border_color=BORDER, border_width=1)
        ctrl_card.pack(fill="x", padx=22, pady=(12, 8))

        ctrl_inner = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=20, pady=14)

        self.perf_status = ctk.CTkLabel(ctrl_inner, text="Click Run Benchmarks to start timing experiments.",
                                         text_color=TEXT_SECONDARY,
                                         font=ctk.CTkFont(family=FONT_FAMILY, size=13))
        self.perf_status.pack(side="left")

        self.log_toggle_var = ctk.StringVar(value="linear")
        self.log_toggle = ctk.CTkSegmentedButton(
            ctrl_inner, values=["linear", "log"],
            variable=self.log_toggle_var,
            command=self._toggle_chart_scale,
            selected_color=ACCENT, selected_hover_color=ACCENT_HOVER,
            unselected_color=ACCENT_LIGHT, unselected_hover_color=ACCENT_MUTED,
            text_color=WHITE, text_color_disabled=TEXT_TERTIARY,
            font=ctk.CTkFont(family=FONT_FAMILY, size=12),
            corner_radius=8
        )
        self.log_toggle.pack(side="right", padx=(12, 0))

        self.run_bench_btn = ctk.CTkButton(
            ctrl_inner, text="▶  Run Benchmarks",
            command=self._run_benchmarks_bg,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            text_color=WHITE, height=36, corner_radius=8,
            font=ctk.CTkFont(family=FONT_FAMILY, size=13, weight="bold")
        )
        self.run_bench_btn.pack(side="right")

        # Chart + summary container
        self.chart_container = ctk.CTkFrame(self.content, fg_color="transparent")
        self.chart_container.pack(fill="both", expand=True, padx=16, pady=8)

        self.bench_results = None

    def _run_benchmarks_bg(self):
        self.run_bench_btn.configure(state="disabled", text="⏳  Running...")
        self.perf_status.configure(text="Running benchmarks...")

        def worker():
            from core.benchmark import run_benchmarks, save_csv, save_charts, scalability_summary
            results = run_benchmarks(
                progress_callback=lambda cur, tot, msg: self.after(
                    0, lambda m=msg: self.perf_status.configure(text=m))
            )
            save_csv(results)
            save_charts(results)
            self.bench_results = results
            self.after(0, lambda: self._show_bench_results(results, scalability_summary()))

        threading.Thread(target=worker, daemon=True).start()

    def _show_bench_results(self, results, summary):
        self.perf_status.configure(text="✅  Benchmarks complete — charts saved to output/")
        self.run_bench_btn.configure(state="normal", text="▶  Run Benchmarks")
        self._display_chart()

        # Summary card
        summary_card = ctk.CTkFrame(self.chart_container, fg_color=BG_CARD,
                                     corner_radius=12, border_color=BORDER, border_width=1)
        summary_card.pack(fill="x", padx=6, pady=8)

        self._section_badge(summary_card, "SCALABILITY SUMMARY", PURPLE_BG, PURPLE)
        ctk.CTkLabel(summary_card, text=summary, justify="left",
                     font=ctk.CTkFont(family=MONO_FAMILY, size=11),
                     text_color=TEXT_PRIMARY, wraplength=800, anchor="w").pack(padx=20, pady=(4, 16))

    def _toggle_chart_scale(self, _=None):
        if self.bench_results:
            self._display_chart()

    def _display_chart(self):
        # Remove only chart widgets, keep summary
        for w in self.chart_container.winfo_children():
            if isinstance(w, ctk.CTkFrame) and hasattr(w, '_is_chart'):
                w.destroy()

        try:
            import matplotlib
            matplotlib.use("TkAgg")
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

            results = self.bench_results
            if not results:
                return

            ns = [r["n"] for r in results]
            scale = self.log_toggle_var.get()

            fig = Figure(figsize=(10, 4.2), dpi=100)
            fig.patch.set_facecolor(BG_CARD)

            ax1 = fig.add_subplot(121)
            ax2 = fig.add_subplot(122)

            for ax in [ax1, ax2]:
                ax.set_facecolor(BG)
                ax.tick_params(colors=TEXT_SECONDARY, labelsize=8)
                for spine in ax.spines.values():
                    spine.set_color(BORDER)
                ax.grid(True, alpha=0.1)

            # Sort chart
            ax1.plot(ns, [r["merge_sort_time"] for r in results], "o-",
                     label="Merge Sort", color=ACCENT, linewidth=2, markersize=5)
            ax1.plot(ns, [r["bubble_sort_time"] for r in results], "s-",
                     label="Bubble Sort", color=RED, linewidth=2, markersize=5)
            ax1.plot(ns, [r["insertion_sort_time"] for r in results], "^-",
                     label="Insertion Sort", color=AMBER, linewidth=2, markersize=5)
            ax1.set_xlabel("Input Size (n)", color=TEXT_SECONDARY, fontsize=9)
            ax1.set_ylabel("Time (seconds)", color=TEXT_SECONDARY, fontsize=9)
            ax1.set_title(f"Sorting — Runtime ({scale} scale)", color=TEXT_PRIMARY,
                          fontweight='bold', fontsize=11)
            ax1.legend(fontsize=8, framealpha=0.9)
            if scale == "log":
                ax1.set_yscale("log")

            # Search chart
            ax2.plot(ns, [r["linear_search_ops"] for r in results], "o-",
                     label="Linear Search", color=RED, linewidth=2, markersize=5)
            ax2.plot(ns, [r["binary_search_ops"] for r in results], "s-",
                     label="Binary Search", color=ACCENT, linewidth=2, markersize=5)
            ax2.set_xlabel("Input Size (n)", color=TEXT_SECONDARY, fontsize=9)
            ax2.set_ylabel("Comparisons", color=TEXT_SECONDARY, fontsize=9)
            ax2.set_title("Search — Comparisons", color=TEXT_PRIMARY,
                          fontweight='bold', fontsize=11)
            ax2.legend(fontsize=8, framealpha=0.9)

            fig.tight_layout(pad=2.0)

            chart_frame = ctk.CTkFrame(self.chart_container, fg_color=BG_CARD,
                                        corner_radius=12, border_color=BORDER, border_width=1)
            chart_frame._is_chart = True
            chart_frame.pack(fill="both", expand=True, padx=6, pady=(0, 4))

            canvas = FigureCanvasTkAgg(fig, master=chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)

        except Exception as e:
            ctk.CTkLabel(self.chart_container,
                         text=f"Charts require matplotlib: {e}",
                         text_color=TEXT_TERTIARY).pack(pady=20)

    def _screen_lookup(self):
        if self.parcels is None:
            self._load_dataset()

        # Search bar
        search_card = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=12,
                                    border_color=BORDER, border_width=1)
        search_card.pack(fill="x", padx=22, pady=(12, 8))

        search_inner = ctk.CTkFrame(search_card, fg_color="transparent")
        search_inner.pack(fill="x", padx=16, pady=14)

        ctk.CTkLabel(search_inner, text="🔍", font=ctk.CTkFont(size=18)).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(search_inner, text="Parcel ID:",
                     text_color=TEXT_SECONDARY,
                     font=ctk.CTkFont(family=FONT_FAMILY, size=13)).pack(side="left")

        self.search_var = ctk.StringVar(value="P05")
        entry = ctk.CTkEntry(search_inner, textvariable=self.search_var, width=140,
                              fg_color=BG, text_color=TEXT_PRIMARY,
                              border_color=ACCENT, border_width=1, corner_radius=8,
                              font=ctk.CTkFont(family=FONT_FAMILY, size=13))
        entry.pack(side="left", padx=12)
        entry.bind("<Return>", lambda e: self._do_lookup())

        ctk.CTkButton(search_inner, text="Search", command=self._do_lookup,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      text_color=WHITE, height=34, corner_radius=8,
                      font=ctk.CTkFont(family=FONT_FAMILY, size=13, weight="bold")
                      ).pack(side="left")

        # Results area
        card = self._card(self.content)
        self.lookup_display = ctk.CTkFrame(card, fg_color=BG_CARD, corner_radius=0)
        self.lookup_display.pack(fill="both", expand=True, padx=4, pady=4)

        # Auto-search
        self._do_lookup()

    def _do_lookup(self):
        for w in self.lookup_display.winfo_children():
            w.destroy()

        from core.search import linear_search, binary_search
        target = self.search_var.get().strip()

        # ── Linear Search ──
        self._section_badge(self.lookup_display, "LINEAR SEARCH  •  O(n)", RED_BG, RED)

        idx_l, trace_l, ops_l = linear_search(self.parcels, target)

        trace_frame_l = ctk.CTkFrame(self.lookup_display, fg_color=BG_CARD, corner_radius=0)
        trace_frame_l.pack(fill="x", padx=12, pady=(0, 4))
        for i, t in enumerate(trace_l):
            bg = TABLE_STRIPE if i % 2 == 0 else BG_CARD
            row = ctk.CTkFrame(trace_frame_l, fg_color=bg, height=24)
            row.pack(fill="x")
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"  {t}",
                         font=ctk.CTkFont(family=MONO_FAMILY, size=11),
                         text_color=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=12)

        result_text = f"Found at index {idx_l}" if idx_l is not None else "Not found"
        result_bg = GREEN_BG if idx_l is not None else RED_BG
        result_fg = GREEN if idx_l is not None else RED

        res_frame_l = ctk.CTkFrame(self.lookup_display, fg_color=result_bg, corner_radius=8)
        res_frame_l.pack(fill="x", padx=12, pady=(4, 12))
        ctk.CTkLabel(res_frame_l, text=f"  {result_text}  •  {ops_l} comparisons",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=13, weight="bold"),
                     text_color=result_fg).pack(anchor="w", padx=12, pady=8)

        # ── Binary Search ──
        self._section_badge(self.lookup_display, "BINARY SEARCH  •  O(log n)", ACCENT_LIGHT, ACCENT)

        idx_b, trace_b, ops_b = binary_search(self.parcels, target)

        trace_frame_b = ctk.CTkFrame(self.lookup_display, fg_color=BG_CARD, corner_radius=0)
        trace_frame_b.pack(fill="x", padx=12, pady=(0, 4))
        for i, t in enumerate(trace_b):
            bg = TABLE_STRIPE if i % 2 == 0 else BG_CARD
            row = ctk.CTkFrame(trace_frame_b, fg_color=bg, height=24)
            row.pack(fill="x")
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"  {t}",
                         font=ctk.CTkFont(family=MONO_FAMILY, size=11),
                         text_color=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=12)

        result_text_b = f"Found at index {idx_b} (sorted)" if idx_b is not None else "Not found"
        result_bg_b = GREEN_BG if idx_b is not None else RED_BG
        result_fg_b = GREEN if idx_b is not None else RED

        res_frame_b = ctk.CTkFrame(self.lookup_display, fg_color=result_bg_b, corner_radius=8)
        res_frame_b.pack(fill="x", padx=12, pady=(4, 12))
        ctk.CTkLabel(res_frame_b, text=f"  {result_text_b}  •  {ops_b} comparisons",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=13, weight="bold"),
                     text_color=result_fg_b).pack(anchor="w", padx=12, pady=8)

        # Comparison summary
        if ops_l > 0 and ops_b > 0:
            savings = int(100 * (1 - ops_b / ops_l))
            comp_card = ctk.CTkFrame(self.lookup_display, fg_color=PURPLE_BG, corner_radius=10)
            comp_card.pack(fill="x", padx=12, pady=(0, 8))
            ctk.CTkLabel(comp_card,
                         text=f"  Binary search used {savings}% fewer comparisons ({ops_b} vs {ops_l})",
                         font=ctk.CTkFont(family=FONT_FAMILY, size=12, weight="bold"),
                         text_color=PURPLE).pack(anchor="w", padx=12, pady=10)

    def _empty_state(self, message):
        """Show a friendly empty state with icon."""
        frame = ctk.CTkFrame(self.content, fg_color="transparent")
        frame.pack(expand=True)
        ctk.CTkLabel(frame, text="📋",
                     font=ctk.CTkFont(size=48)).pack(pady=(40, 8))
        ctk.CTkLabel(frame, text=message,
                     font=ctk.CTkFont(family=FONT_FAMILY, size=15),
                     text_color=TEXT_TERTIARY).pack()
        ctk.CTkLabel(frame, text="Select a dataset and click Plan Trip in the sidebar.",
                     font=ctk.CTkFont(family=FONT_FAMILY, size=12),
                     text_color=TEXT_TERTIARY).pack(pady=(4, 40))


if __name__ == "__main__":
    app = CourierApp()
    app.mainloop()
