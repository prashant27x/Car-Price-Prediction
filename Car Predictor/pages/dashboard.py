"""
=============================================================================
CAR AI — Main Home Dashboard View
Module: pages/dashboard.py
=============================================================================
Features:
- Personalized greeting header with live user name
- 4 Large KPI Statistic Cards (Total Predictions, Avg Price, Compared, Saved)
- 4 Interactive Quick-Action Cards with hover effects
- Recent valuation activity preview
=============================================================================
"""

import customtkinter as ctk
from datetime import datetime
from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD, BG_CARD_HOVER, BG_INPUT,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SUCCESS, WARNING, INFO,
    FONT_PAGE_TITLE, FONT_SECTION_TITLE, FONT_CARD_TITLE,
    FONT_BIG_NUMBER, FONT_STAT_NUMBER, FONT_BODY, FONT_BODY_BOLD,
    FONT_SMALL, FONT_BUTTON
)
from database.database import get_user_dashboard_stats
from config.india_tax_config import format_inr
from auth.auth_manager import AuthManager


class DashboardPage(ctk.CTkScrollableFrame):
    """
    Primary Home Dashboard View.
    """

    def __init__(self, master, on_navigate_page):
        super().__init__(master, fg_color=BG_DARK)
        self.on_navigate_page = on_navigate_page
        self._build_ui()

    def refresh_data(self):
        """Refreshes live user stats and recent activity."""
        user_id = AuthManager.get_user_id()
        user_name = AuthManager.get_user_name()
        stats = get_user_dashboard_stats(user_id)

        # Update Greeting
        hr = datetime.now().hour
        greeting = "Good Morning" if hr < 12 else ("Good Afternoon" if hr < 17 else "Good Evening")
        self.greeting_lbl.configure(text=f"{greeting}, {user_name} 👋")

        # Update KPI Cards
        self.kpi_total_lbl.configure(text=str(stats["total_predictions"]))
        avg_val = stats["avg_predicted_price"]
        self.kpi_avg_lbl.configure(text=format_inr(avg_val) if avg_val > 0 else "₹ 0")
        self.kpi_cmp_lbl.configure(text=str(stats["cars_compared"]))
        self.kpi_saved_lbl.configure(text=str(stats["saved_cars"]))

        # Update Recent
        recent = stats.get("recent_prediction")
        if recent:
            self.recent_box.pack(fill="x", padx=30, pady=(15, 25))
            self.recent_text_lbl.configure(
                text=f"Latest: {recent['brand']} {recent['model']} ({recent['year']}) — Valuation: {format_inr(recent['predicted_price'])} on {recent['prediction_date']}"
            )
        else:
            self.recent_box.pack_forget()

    def _build_ui(self):
        """Constructs dashboard elements."""
        self.grid_columnconfigure(0, weight=1)

        # ---------------- 1. HERO GREETING BANNER ----------------
        banner = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color="#1E293B")
        banner.pack(fill="x", padx=30, pady=(25, 20))
        banner.grid_columnconfigure(0, weight=1)

        hr = datetime.now().hour
        greeting = "Good Morning" if hr < 12 else ("Good Afternoon" if hr < 17 else "Good Evening")
        user_name = AuthManager.get_user_name()

        self.greeting_lbl = ctk.CTkLabel(
            banner,
            text=f"{greeting}, {user_name} 👋",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        self.greeting_lbl.pack(fill="x", padx=25, pady=(20, 4))

        subtitle = ctk.CTkLabel(
            banner,
            text="Let's find the real market value of your car with high-accuracy AI valuation models.",
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            anchor="w"
        )
        subtitle.pack(fill="x", padx=25, pady=(0, 20))

        # ---------------- 2. KPI STATISTIC CARDS ROW ----------------
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=30, pady=(0, 20))
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="kpi")

        user_id = AuthManager.get_user_id()
        stats = get_user_dashboard_stats(user_id)

        # Card 1: Total Predictions
        self.kpi_total_lbl = self._create_kpi_card(
            stats_frame,
            col=0,
            icon="📈",
            title="Total Predictions",
            val_text=str(stats["total_predictions"]),
            accent_color=ACCENT_PRIMARY
        )

        # Card 2: Average Predicted Price
        avg_val = stats["avg_predicted_price"]
        self.kpi_avg_lbl = self._create_kpi_card(
            stats_frame,
            col=1,
            icon="🏷️",
            title="Average Predicted Price",
            val_text=format_inr(avg_val) if avg_val > 0 else "₹ 0",
            accent_color=SUCCESS
        )

        # Card 3: Cars Compared
        self.kpi_cmp_lbl = self._create_kpi_card(
            stats_frame,
            col=2,
            icon="⚖️",
            title="Cars Compared",
            val_text=str(stats["cars_compared"]),
            accent_color=WARNING
        )

        # Card 4: Saved Cars
        self.kpi_saved_lbl = self._create_kpi_card(
            stats_frame,
            col=3,
            icon="⭐",
            title="Saved Cars",
            val_text=str(stats["saved_cars"]),
            accent_color=ACCENT_SECONDARY
        )

        # ---------------- 3. RECENT ACTIVITY BANNER ----------------
        self.recent_box = ctk.CTkFrame(self, fg_color="#1E2A44", corner_radius=10, border_width=1, border_color="#2D3B55")
        self.recent_text_lbl = ctk.CTkLabel(
            self.recent_box,
            text="",
            font=FONT_SMALL,
            text_color=ACCENT_PRIMARY
        )
        self.recent_text_lbl.pack(padx=20, pady=10)
        recent = stats.get("recent_prediction")
        if recent:
            self.recent_box.pack(fill="x", padx=30, pady=(0, 20))
            self.recent_text_lbl.configure(
                text=f"📌 Latest: {recent['brand']} {recent['model']} ({recent['year']}) — Valuation: {format_inr(recent['predicted_price'])} on {recent['prediction_date']}"
            )
        else:
            self.recent_box.pack_forget()

        # ---------------- 4. QUICK ACTION CARDS SECTION ----------------
        sec_title = ctk.CTkLabel(
            self,
            text="Explore Core Valuation Modules",
            font=FONT_SECTION_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        sec_title.pack(fill="x", padx=30, pady=(10, 15))

        actions_grid = ctk.CTkFrame(self, fg_color="transparent")
        actions_grid.pack(fill="x", padx=30, pady=(0, 30))
        actions_grid.grid_columnconfigure((0, 1), weight=1, uniform="actions")

        # Action 1: Predict Car Price
        self._create_action_card(
            actions_grid,
            row=0,
            col=0,
            icon="🚗",
            title="Predict Car Price",
            desc="Estimate your car's market value in seconds using our Gradient Boosting ML model.",
            btn_text="START PREDICTION",
            btn_color=ACCENT_PRIMARY,
            nav_target="Predict"
        )

        # Action 2: Analytics
        self._create_action_card(
            actions_grid,
            row=0,
            col=1,
            icon="📊",
            title="Market Analytics",
            desc="Explore interactive car price trends, depreciation curves, and brand equity charts.",
            btn_text="VIEW ANALYTICS",
            btn_color=INFO,
            nav_target="Analytics"
        )

        # Action 3: Compare Cars
        self._create_action_card(
            actions_grid,
            row=1,
            col=0,
            icon="⚖️",
            title="Compare Cars",
            desc="Evaluate two cars side-by-side to discover the better-value purchase with AI verdicts.",
            btn_text="COMPARE VEHICLES",
            btn_color=WARNING,
            nav_target="Compare"
        )

        # Action 4: EMI & Loan Calculator
        self._create_action_card(
            actions_grid,
            row=1,
            col=1,
            icon="💰",
            title="Auto Loan & EMI Calculator",
            desc="Calculate your monthly installment, total interest payable, and amortization schedule.",
            btn_text="CALCULATE EMI",
            btn_color=SUCCESS,
            nav_target="EMI"
        )

    def _create_kpi_card(self, parent, col, icon, title, val_text, accent_color) -> ctk.CTkLabel:
        """Creates a single large KPI statistic card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color="#1E293B"
        )
        card.grid(row=0, column=col, sticky="nsew", padx=6, pady=5)
        card.grid_columnconfigure(0, weight=1)

        # Header Row (Icon + Title)
        h_frame = ctk.CTkFrame(card, fg_color="transparent")
        h_frame.pack(fill="x", padx=18, pady=(16, 6))

        ctk.CTkLabel(h_frame, text=icon, font=ctk.CTkFont(size=20)).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(h_frame, text=title, font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(side="left")

        # Value Label
        val_lbl = ctk.CTkLabel(
            card,
            text=val_text,
            font=FONT_STAT_NUMBER,
            text_color=accent_color,
            anchor="w"
        )
        val_lbl.pack(fill="x", padx=18, pady=(0, 16))
        return val_lbl

    def _create_action_card(self, parent, row, col, icon, title, desc, btn_text, btn_color, nav_target):
        """Creates an interactive action card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color="#1E293B"
        )
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
        card.grid_columnconfigure(0, weight=1)

        # Top icon + title
        top_frame = ctk.CTkFrame(card, fg_color="transparent")
        top_frame.pack(fill="x", padx=20, pady=(20, 6))

        ctk.CTkLabel(top_frame, text=icon, font=ctk.CTkFont(size=24)).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(top_frame, text=title, font=FONT_CARD_TITLE, text_color=TEXT_PRIMARY).pack(side="left")

        # Description
        ctk.CTkLabel(
            card,
            text=desc,
            font=FONT_SMALL,
            text_color=TEXT_SECONDARY,
            justify="left",
            wraplength=380,
            anchor="w"
        ).pack(fill="x", padx=20, pady=(0, 18))

        # CTA Button
        btn = ctk.CTkButton(
            card,
            text=btn_text,
            font=FONT_BUTTON,
            height=40,
            command=lambda: self.on_navigate_page(nav_target),
            fg_color=btn_color,
            hover_color="#00B4D8" if btn_color == ACCENT_PRIMARY else None,
            text_color="#0B1020" if btn_color in [ACCENT_PRIMARY, SUCCESS, WARNING, INFO] else "#FFFFFF"
        )
        btn.pack(fill="x", padx=20, pady=(0, 20))
