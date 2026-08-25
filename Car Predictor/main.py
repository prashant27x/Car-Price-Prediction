"""
=============================================================================
CAR AI — Premium Indian Car Price Valuation & Ownership Platform
Module: main.py (Master Desktop Application Controller)
=============================================================================
Application Flow:
  Splash Screen (2.5s) → Login Screen → Authenticated Master Shell
  Master Shell features a persistent 240px Navigation Sidebar with 9 modern views:
  1. 🏠 Dashboard (KPI Cards, Live Stats & Quick Actions)
  2. 🚗 Predict Price (Multi-card Valuation Input Form)
  3. 📑 Valuation Results (Dedicated Valuation Breakdown & AI Insights)
  4. 📊 Analytics (8 Matplotlib / Seaborn Market Visualizations)
  5. ⚖️ Compare Cars (2-Car Evaluator & AI Value Verdict)
  6. 🏛️ Tax Calculator (11+ State RTO, GST, and Insurance Engine)
  7. 💰 EMI Calculator (Auto Loan Financing & Amortization)
  8. 📜 My Predictions (SQLite Searchable History Logger)
  9. 👤 My Profile (Profile Editor & Security Info)
 10. ⚙️ Settings (Theme, Formatting, Data Management & About CAR AI)
=============================================================================
"""

import os
import sys
import customtkinter as ctk
from tkinter import messagebox

# Set UTF-8 encoding if possible
try:
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# Design & Theme Tokens
from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD, BG_INPUT,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SUCCESS, WARNING, DANGER, INFO,
    FONT_PAGE_TITLE, FONT_SECTION_TITLE, FONT_CARD_TITLE,
    FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_SMALL_BOLD, FONT_BUTTON,
    APP_NAME, APP_TAGLINE, APP_FOOTER, APP_VERSION
)

# Database & Authentication
from database.database import init_db
from auth.auth_manager import AuthManager
from auth.login_page import LoginPage
from auth.register_page import RegisterPage
from auth.forgot_password import ForgotPasswordPage

# Pages
from pages.splash_screen import SplashScreen
from pages.dashboard import DashboardPage
from pages.prediction import PredictionPage
from pages.results import ResultsPage
from pages.analytics import AnalyticsPage
from pages.compare import ComparePage
from pages.tax_calculator import TaxCalculatorPage
from pages.emi_calculator import EMICalculatorPage
from pages.history import HistoryPage
from pages.profile import ProfilePage
from pages.settings import SettingsPage

from prediction import get_model_metadata

# CustomTkinter Defaults
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class CarAIApplication(ctk.CTk):
    """
    Main Application Controller for CAR AI.
    """

    def __init__(self):
        super().__init__()

        # Window Configuration
        self.title("CAR AI — Smart. Fast. Indian. | AI Car Price Valuation System")
        self.geometry("1400x900")
        self.minsize(1120, 720)
        self.configure(fg_color=BG_DARK)

        # Initialize SQLite Database
        init_db()

        # Navigation State
        self.current_page_name = None
        self.nav_buttons = {}

        # Root Container Frame (Holds either Splash, Auth, or Master Dashboard Shell)
        self.root_container = ctk.CTkFrame(self, fg_color="transparent")
        self.root_container.pack(fill="both", expand=True)
        self.root_container.grid_rowconfigure(0, weight=1)
        self.root_container.grid_columnconfigure(0, weight=1)

        # Start with Splash Screen
        self._show_splash_screen()

    # =========================================================================
    # 1. SPLASH & AUTHENTICATION FLOW
    # =========================================================================
    def _clear_root_container(self):
        """Removes all children from root container."""
        for w in self.root_container.winfo_children():
            w.destroy()

    def _show_splash_screen(self):
        """Renders 2.5s animated startup presentation."""
        self._clear_root_container()
        splash = SplashScreen(self.root_container, on_finish=self._show_login_screen)
        splash.grid(row=0, column=0, sticky="nsew")

    def _show_login_screen(self):
        """Displays Login Card View."""
        self._clear_root_container()
        login_view = LoginPage(
            self.root_container,
            on_login_success=self._on_login_success,
            on_navigate_register=self._show_register_screen,
            on_navigate_forgot=self._show_forgot_password_screen
        )
        login_view.grid(row=0, column=0, sticky="nsew")

    def _show_register_screen(self):
        """Displays Registration Card View."""
        self._clear_root_container()
        reg_view = RegisterPage(
            self.root_container,
            on_register_success=self._show_login_screen,
            on_navigate_login=self._show_login_screen
        )
        reg_view.grid(row=0, column=0, sticky="nsew")

    def _show_forgot_password_screen(self):
        """Displays Password Recovery Card View."""
        self._clear_root_container()
        forgot_view = ForgotPasswordPage(
            self.root_container,
            on_reset_success=self._show_login_screen,
            on_navigate_login=self._show_login_screen
        )
        forgot_view.grid(row=0, column=0, sticky="nsew")

    def _on_login_success(self, user_dict: dict):
        """Callback when user authenticates successfully."""
        self._build_master_shell()
        self.navigate_to("Dashboard")

    # =========================================================================
    # 2. MASTER APPLICATION SHELL (Sidebar + Content Viewport)
    # =========================================================================
    def _build_master_shell(self):
        """Builds persistent 240px sidebar and main content layout."""
        self._clear_root_container()

        # Master Shell Grid: Column 0 = Sidebar, Column 1 = Content
        self.root_container.grid_columnconfigure(0, weight=0, minsize=240)
        self.root_container.grid_columnconfigure(1, weight=1)
        self.root_container.grid_rowconfigure(0, weight=1)

        # ---------------- 240px LEFT NAVIGATION SIDEBAR ----------------
        self.sidebar_frame = ctk.CTkFrame(
            self.root_container,
            width=240,
            corner_radius=0,
            fg_color=BG_SECONDARY,
            border_width=0
        )
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_propagate(False)
        self.sidebar_frame.grid_columnconfigure(0, weight=1)
        self.sidebar_frame.grid_rowconfigure(1, weight=1)

        # Top Branding Section
        brand_box = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        brand_box.grid(row=0, column=0, sticky="ew", padx=20, pady=(25, 20))

        title_lbl = ctk.CTkLabel(
            brand_box,
            text=f"⚡ {APP_NAME}",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=ACCENT_PRIMARY,
            anchor="w"
        )
        title_lbl.pack(fill="x")

        tag_lbl = ctk.CTkLabel(
            brand_box,
            text=APP_TAGLINE,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="normal"),
            text_color=TEXT_MUTED,
            anchor="w"
        )
        tag_lbl.pack(fill="x", pady=(2, 0))

        # Middle: Scrollable Menu Buttons
        menu_scroll = ctk.CTkScrollableFrame(self.sidebar_frame, fg_color="transparent")
        menu_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=0)
        menu_scroll.grid_columnconfigure(0, weight=1)

        self.nav_items = [
            ("Dashboard", "🏠  Dashboard"),
            ("Predict", "🚗  Predict Price"),
            ("Analytics", "📊  Analytics"),
            ("Compare", "⚖️  Compare Cars"),
            ("Tax", "🏛️  Tax Calculator"),
            ("EMI", "💰  EMI Calculator"),
            ("History", "📜  My Predictions"),
            ("Profile", "👤  My Profile"),
            ("Settings", "⚙️  Settings")
        ]

        self.nav_buttons = {}
        for idx, (key, label) in enumerate(self.nav_items):
            btn = ctk.CTkButton(
                menu_scroll,
                text=label,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                height=42,
                anchor="w",
                command=lambda k=key: self.navigate_to(k),
                fg_color="transparent",
                hover_color="#1E2A44",
                text_color=TEXT_SECONDARY,
                corner_radius=8
            )
            btn.pack(fill="x", pady=3)
            self.nav_buttons[key] = btn

        # Bottom Sidebar Profile & Logout
        bottom_box = ctk.CTkFrame(self.sidebar_frame, fg_color="#0D1322", corner_radius=10)
        bottom_box.grid(row=2, column=0, sticky="ew", padx=15, pady=(10, 20))
        bottom_box.grid_columnconfigure(0, weight=1)

        # User profile pill
        user_name = AuthManager.get_user_name()
        self.sidebar_user_lbl = ctk.CTkLabel(
            bottom_box,
            text=f"👤 {user_name}",
            font=FONT_SMALL_BOLD,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        self.sidebar_user_lbl.pack(fill="x", padx=12, pady=(10, 4))

        # Logout CTA Button
        logout_btn = ctk.CTkButton(
            bottom_box,
            text="🚪 Logout",
            font=FONT_SMALL_BOLD,
            height=32,
            command=self._handle_logout,
            fg_color="#1E293B",
            hover_color="#334155",
            text_color=DANGER,
            corner_radius=6
        )
        logout_btn.pack(fill="x", padx=10, pady=(4, 10))

        # ---------------- RIGHT MAIN CONTENT VIEWPORT ----------------
        self.main_content_frame = ctk.CTkFrame(self.root_container, fg_color=BG_DARK, corner_radius=0)
        self.main_content_frame.grid(row=0, column=1, sticky="nsew")
        self.main_content_frame.grid_rowconfigure(1, weight=1)
        self.main_content_frame.grid_columnconfigure(0, weight=1)

        # Top Header Bar of Dashboard
        top_header = ctk.CTkFrame(self.main_content_frame, height=55, fg_color=BG_SECONDARY, corner_radius=0)
        top_header.grid(row=0, column=0, sticky="ew")
        top_header.grid_columnconfigure(1, weight=1)

        # Breadcrumb Label
        self.breadcrumb_lbl = ctk.CTkLabel(
            top_header,
            text="CAR AI  /  Dashboard",
            font=FONT_BODY_BOLD,
            text_color=TEXT_SECONDARY
        )
        self.breadcrumb_lbl.grid(row=0, column=0, sticky="w", padx=25, pady=12)

        # Right Header Pill (Active Model & Version)
        meta = get_model_metadata()
        best_m = meta.get("best_model", "Gradient Boosting")
        best_r2 = meta.get("best_r2", 0.967)

        pill_frame = ctk.CTkFrame(top_header, fg_color="transparent")
        pill_frame.grid(row=0, column=1, sticky="e", padx=25, pady=12)

        ctk.CTkLabel(
            pill_frame,
            text=f"● Active AI: {best_m.replace(' Regressor', '')} (R²: {best_r2:.3f})",
            font=FONT_SMALL_BOLD,
            text_color=SUCCESS,
            fg_color="#172033",
            corner_radius=12,
            padx=12,
            pady=4
        ).pack(side="left", padx=5)

        # Page Container (holds swapped active page)
        self.page_container = ctk.CTkFrame(self.main_content_frame, fg_color="transparent")
        self.page_container.grid(row=1, column=0, sticky="nsew")
        self.page_container.grid_rowconfigure(0, weight=1)
        self.page_container.grid_columnconfigure(0, weight=1)

        # Instantiate all sub-pages
        self.pages = {}
        self.pages["Dashboard"] = DashboardPage(self.page_container, on_navigate_page=self.navigate_to)
        self.pages["Predict"] = PredictionPage(self.page_container, on_prediction_complete=self._on_prediction_complete)
        self.pages["Results"] = ResultsPage(self.page_container, on_navigate_page=self.navigate_to)
        self.pages["Analytics"] = AnalyticsPage(self.page_container)
        self.pages["Compare"] = ComparePage(self.page_container)
        self.pages["Tax"] = TaxCalculatorPage(self.page_container)
        self.pages["EMI"] = EMICalculatorPage(self.page_container)
        self.pages["History"] = HistoryPage(self.page_container)
        self.pages["Profile"] = ProfilePage(self.page_container, on_profile_updated=self._on_profile_updated)
        self.pages["Settings"] = SettingsPage(self.page_container)

    # =========================================================================
    # 3. PAGE NAVIGATION & SWITCHING
    # =========================================================================
    def navigate_to(self, page_key: str):
        """Switches active page in the viewport with active-button highlighting."""
        if page_key not in self.pages:
            return

        # Hide all pages
        for name, page in self.pages.items():
            page.grid_forget()

        # Mount target page
        target = self.pages[page_key]
        target.grid(row=0, column=0, sticky="nsew")
        self.current_page_name = page_key

        # Update Breadcrumb
        self.breadcrumb_lbl.configure(text=f"CAR AI  /  {page_key}")

        # Update Active Sidebar Highlight
        for k, btn in self.nav_buttons.items():
            if k == page_key:
                btn.configure(
                    fg_color="#1E2A44",
                    text_color=ACCENT_PRIMARY
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=TEXT_SECONDARY
                )

        # Refresh page data if applicable
        if hasattr(target, "refresh_data"):
            target.refresh_data()
        elif hasattr(target, "refresh_history"):
            target.refresh_history()
        elif hasattr(target, "refresh_profile"):
            target.refresh_profile()

    def _on_prediction_complete(self, result_dict: dict):
        """Navigates to dedicated Results Page on successful valuation."""
        results_page = self.pages["Results"]
        results_page.set_result(result_dict)
        self.navigate_to("Results")

    def _on_profile_updated(self):
        """Updates sidebar user name pill when profile is changed."""
        user_name = AuthManager.get_user_name()
        if hasattr(self, "sidebar_user_lbl"):
            self.sidebar_user_lbl.configure(text=f"👤 {user_name}")

    def _handle_logout(self):
        """Prompts confirmation, clears session and returns to login view."""
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to log out of CAR AI?"):
            AuthManager.logout()
            self._show_login_screen()


def main():
    """Application Launch Entry Point."""
    app = CarAIApplication()
    app.mainloop()


if __name__ == "__main__":
    main()
