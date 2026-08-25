"""
=============================================================================
CAR AI — Valuation Results & AI Insights View
Module: pages/results.py
=============================================================================
Dedicated, high-impact results dashboard featuring:
- Hero Estimated Market Value card
- 4 Key KPI metrics (Price, Depreciation %, On-Road Price, Category)
- Graphical Price Range Bar with confidence bounds
- Dynamic AI Insight narrative
- State On-Road & Tax Breakdown
- Price Negotiation Assistant
- Quick links to EMI Calculator, Analytics, and Comparator
=============================================================================
"""

import customtkinter as ctk
from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD, BG_INPUT,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SUCCESS, WARNING, DANGER, INFO,
    FONT_PAGE_TITLE, FONT_SECTION_TITLE, FONT_CARD_TITLE,
    FONT_BIG_NUMBER, FONT_STAT_NUMBER, FONT_BODY, FONT_BODY_BOLD,
    FONT_SMALL, FONT_BUTTON
)
from config.india_tax_config import format_inr, TAX_DISCLAIMER


class ResultsPage(ctk.CTkScrollableFrame):
    """
    Comprehensive Valuation Results & Report Card.
    """

    def __init__(self, master, on_navigate_page):
        super().__init__(master, fg_color=BG_DARK)
        self.on_navigate_page = on_navigate_page
        self.current_result = None

        self._build_ui()

    def set_result(self, result_dict: dict):
        """Populates the view with a completed prediction dictionary."""
        self.current_result = result_dict
        self._render_report()

    def _build_ui(self):
        """Initial structure."""
        self.grid_columnconfigure(0, weight=1)

    def _render_report(self):
        """Renders all report cards based on active prediction result."""
        for w in self.winfo_children():
            w.destroy()

        if not self.current_result:
            ctk.CTkLabel(self, text="No valuation results available.", font=FONT_BODY).pack(pady=50)
            return

        res = self.current_result
        car = res.get("raw_car_data", {})
        price_val = res["predicted_used_price"]
        ex_showroom = res["ex_showroom_price"]
        onroad = res["on_road_breakdown"]
        neg_guide = res.get("negotiation_guide", {})

        # ---------------- TOP NAVIGATION BAR ----------------
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=30, pady=(20, 10))

        back_btn = ctk.CTkButton(
            top_bar,
            text="← New Prediction",
            font=FONT_SMALL,
            width=130,
            height=34,
            command=lambda: self.on_navigate_page("Predict"),
            fg_color=BG_CARD,
            hover_color="#2D3B55",
            text_color=ACCENT_PRIMARY
        )
        back_btn.pack(side="left")

        title_lbl = ctk.CTkLabel(
            top_bar,
            text=f"Valuation Report: {car.get('Brand', '')} {car.get('Model', '')} ({car.get('Year', '')})",
            font=FONT_CARD_TITLE,
            text_color=TEXT_PRIMARY
        )
        title_lbl.pack(side="left", padx=15)

        # ---------------- 1. HERO ESTIMATED MARKET VALUE CARD ----------------
        hero_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color="#1E293B")
        hero_card.pack(fill="x", padx=30, pady=(0, 15))
        hero_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            hero_card,
            text="ESTIMATED FAIR MARKET VALUE",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=TEXT_SECONDARY
        ).pack(pady=(25, 4))

        # Big Price Display
        ctk.CTkLabel(
            hero_card,
            text=f"{format_inr(price_val)}",
            font=ctk.CTkFont(family="Segoe UI", size=42, weight="bold"),
            text_color=ACCENT_PRIMARY
        ).pack(pady=(0, 2))

        ctk.CTkLabel(
            hero_card,
            text=f"({format_inr(price_val, in_lakhs_suffix=True)})",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=SUCCESS
        ).pack(pady=(0, 12))

        # Badges row
        badges_frame = ctk.CTkFrame(hero_card, fg_color="transparent")
        badges_frame.pack(pady=(0, 25))

        # Deal score badge
        deal = res.get("deal_evaluation", {})
        ctk.CTkLabel(
            badges_frame,
            text=deal.get("status", "Fair Value"),
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color=deal.get("badge_color", SUCCESS),
            text_color="#0B1020",
            corner_radius=8,
            padx=14,
            pady=4
        ).pack(side="left", padx=5)

        # Segment badge
        ctk.CTkLabel(
            badges_frame,
            text=f"🏷️ {res['price_segment'].upper()}",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color="#1E2A44",
            text_color=TEXT_PRIMARY,
            corner_radius=8,
            padx=14,
            pady=4
        ).pack(side="left", padx=5)

        # ---------------- 2. FOUR KEY METRIC CARDS ROW ----------------
        kpi_row = ctk.CTkFrame(self, fg_color="transparent")
        kpi_row.pack(fill="x", padx=30, pady=(0, 15))
        kpi_row.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="kpi")

        # Metric 1: Estimated Price
        self._create_metric_card(kpi_row, col=0, title="Estimated Price", value=format_inr(price_val), color=ACCENT_PRIMARY)

        # Metric 2: Estimated Depreciation
        self._create_metric_card(kpi_row, col=1, title="Estimated Depreciation", value=f"{res['depreciation_pct']}%", color=DANGER)

        # Metric 3: Estimated On-Road Price
        self._create_metric_card(kpi_row, col=2, title="Estimated On-Road Price", value=format_inr(onroad['total_on_road_price']), color=INFO)

        # Metric 4: Price Category
        cat_short = "MID RANGE" if "Mid" in res['price_segment'] else ("BUDGET" if "Budget" in res['price_segment'] else ("LUXURY" if "Luxury" in res['price_segment'] else "PREMIUM"))
        self._create_metric_card(kpi_row, col=3, title="Price Category", value=cat_short, color=WARNING)

        # ---------------- 3. PRICE RANGE CONFIDENCE BAR CARD ----------------
        range_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        range_card.pack(fill="x", padx=30, pady=(0, 15))

        ctk.CTkLabel(
            range_card,
            text="🎯 FAIR MARKET PRICE RANGE",
            font=FONT_CARD_TITLE,
            text_color=ACCENT_PRIMARY
        ).pack(anchor="w", padx=25, pady=(18, 6))

        # Visual Range Representation
        range_box = ctk.CTkFrame(range_card, fg_color=BG_INPUT, corner_radius=10)
        range_box.pack(fill="x", padx=25, pady=(0, 18))
        range_box.grid_columnconfigure(1, weight=1)

        p_min_str = format_inr(res['price_min'], in_lakhs_suffix=True)
        p_max_str = format_inr(res['price_max'], in_lakhs_suffix=True)

        ctk.CTkLabel(range_box, text=f"Low: {p_min_str}", font=FONT_BODY_BOLD, text_color=TEXT_SECONDARY).grid(row=0, column=0, padx=20, pady=15)

        # Center indicator bar
        bar_frame = ctk.CTkFrame(range_box, fg_color="transparent")
        bar_frame.grid(row=0, column=1, sticky="ew", padx=10)

        pbar = ctk.CTkProgressBar(bar_frame, height=12, corner_radius=6, progress_color=ACCENT_PRIMARY, fg_color="#1E293B")
        pbar.pack(fill="x")
        pbar.set(0.5)

        ctk.CTkLabel(bar_frame, text="▲ Fair Valuation Center", font=FONT_SMALL, text_color=ACCENT_PRIMARY).pack(pady=(4, 0))

        ctk.CTkLabel(range_box, text=f"High: {p_max_str}", font=FONT_BODY_BOLD, text_color=TEXT_SECONDARY).grid(row=0, column=2, padx=20, pady=15)

        # ---------------- 4. DYNAMIC AI INSIGHT CARD ----------------
        ai_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        ai_card.pack(fill="x", padx=30, pady=(0, 15))

        ctk.CTkLabel(
            ai_card,
            text="🧠 AI VALUATION INSIGHTS & DRIVERS",
            font=FONT_CARD_TITLE,
            text_color=ACCENT_PRIMARY
        ).pack(anchor="w", padx=25, pady=(18, 10))

        drivers = res.get("ai_explanation_drivers", [])
        for d in drivers:
            ctk.CTkLabel(
                ai_card,
                text=d,
                font=FONT_BODY,
                text_color=TEXT_PRIMARY,
                anchor="w",
                justify="left"
            ).pack(anchor="w", padx=30, pady=3)

        ctk.CTkFrame(ai_card, height=10, fg_color="transparent").pack()

        # ---------------- 5. TAX & ON-ROAD BREAKDOWN CARD ----------------
        tax_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        tax_card.pack(fill="x", padx=30, pady=(0, 15))

        ctk.CTkLabel(
            tax_card,
            text=f"🏛️ ESTIMATED ON-ROAD OWNERSHIP BREAKDOWN ({onroad.get('state', 'Delhi')})",
            font=FONT_CARD_TITLE,
            text_color=INFO
        ).pack(anchor="w", padx=25, pady=(18, 10))

        t_grid = ctk.CTkFrame(tax_card, fg_color="transparent")
        t_grid.pack(fill="x", padx=25, pady=(0, 15))
        t_grid.grid_columnconfigure((0, 1), weight=1)

        gst_details = onroad.get("gst_details", {})
        self._add_tax_row(t_grid, 0, "• Original Ex-Showroom Price", format_inr(onroad.get("ex_showroom_price", 0)))
        self._add_tax_row(t_grid, 1, f"• Embedded GST + Cess ({gst_details.get('total_tax_rate_percent', 0):.0f}%)", format_inr(gst_details.get("total_gst_cess", 0)))
        self._add_tax_row(t_grid, 2, "• State RTO / Road Registration Tax", format_inr(onroad.get("rto_tax", 0)), color=WARNING)
        self._add_tax_row(t_grid, 3, "• Comprehensive Insurance (1-Yr OD + 3-Yr TP)", format_inr(onroad.get("insurance", 0)))
        self._add_tax_row(t_grid, 4, "• FASTag & Mandatory Green Cess", format_inr(onroad.get("other_charges", 0)))

        # Divider
        ctk.CTkFrame(t_grid, height=1, fg_color="#2D3B55").grid(row=5, column=0, columnspan=2, sticky="ew", pady=8)
        self._add_tax_row(t_grid, 6, "ESTIMATED TOTAL ON-ROAD BENCHMARK", format_inr(onroad.get("total_on_road_price", 0)), is_bold=True, color=SUCCESS)

        # ---------------- 6. PRICE NEGOTIATION ASSISTANT ----------------
        neg_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        neg_card.pack(fill="x", padx=30, pady=(0, 15))

        ctk.CTkLabel(
            neg_card,
            text="🤝 PRICE NEGOTIATION ASSISTANT",
            font=FONT_CARD_TITLE,
            text_color=ACCENT_SECONDARY
        ).pack(anchor="w", padx=25, pady=(18, 10))

        n_grid = ctk.CTkFrame(neg_card, fg_color="transparent")
        n_grid.pack(fill="x", padx=25, pady=(0, 18))
        n_grid.grid_columnconfigure((0, 1, 2), weight=1, uniform="neg")

        self._create_metric_card(n_grid, col=0, title="Suggested Buying Target", value=neg_guide.get("suggested_range_str", ""), color=SUCCESS)
        self._create_metric_card(n_grid, col=1, title="Fair Market Value", value=format_inr(neg_guide.get("fair_market_value", 0)), color=ACCENT_PRIMARY)
        self._create_metric_card(n_grid, col=2, title="Max Recommended Ceiling", value=neg_guide.get("max_recommended_str", ""), color=DANGER)

        # ---------------- 7. ACTION BUTTONS ----------------
        btn_bar = ctk.CTkFrame(self, fg_color="transparent")
        btn_bar.pack(fill="x", padx=30, pady=(5, 30))
        btn_bar.grid_columnconfigure((0, 1, 2), weight=1, uniform="btngrid")

        emi_btn = ctk.CTkButton(
            btn_bar,
            text="💰 Calculate EMI for this Car",
            font=FONT_BUTTON,
            height=46,
            command=lambda: self.on_navigate_page("EMI"),
            fg_color=SUCCESS,
            text_color="#0B1020"
        )
        emi_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        cmp_btn = ctk.CTkButton(
            btn_bar,
            text="⚖️ Compare with Another Car",
            font=FONT_BUTTON,
            height=46,
            command=lambda: self.on_navigate_page("Compare"),
            fg_color=WARNING,
            text_color="#0B1020"
        )
        cmp_btn.grid(row=0, column=1, sticky="ew", padx=4)

        hist_btn = ctk.CTkButton(
            btn_bar,
            text="📜 View in Prediction History",
            font=FONT_BUTTON,
            height=46,
            command=lambda: self.on_navigate_page("History"),
            fg_color=INFO,
            text_color="#0B1020"
        )
        hist_btn.grid(row=0, column=2, sticky="ew", padx=(8, 0))

    def _create_metric_card(self, parent, col, title, value, color):
        """Helper for 4 metric boxes."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color="#1E293B")
        card.grid(row=0, column=col, sticky="nsew", padx=6, pady=4)

        ctk.CTkLabel(card, text=title, font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(padx=15, pady=(14, 2), anchor="w")
        ctk.CTkLabel(card, text=value, font=FONT_CARD_TITLE, text_color=color).pack(padx=15, pady=(0, 14), anchor="w")

    def _add_tax_row(self, parent, row, label, value, is_bold=False, color=TEXT_PRIMARY):
        """Helper for tax breakdown rows."""
        f = FONT_BODY_BOLD if is_bold else FONT_BODY
        ctk.CTkLabel(parent, text=label, font=f, text_color=TEXT_PRIMARY).grid(row=row, column=0, sticky="w", pady=3)
        ctk.CTkLabel(parent, text=value, font=f, text_color=color).grid(row=row, column=1, sticky="e", pady=3)
