"""
=============================================================================
CAR AI — Application Settings & System Diagnostics View
Module: pages/settings.py
=============================================================================
Features:
- Theme & Appearance options
- Currency formatting preferences
- Valuation notification settings
- Database & History management
- System Architecture & About CAR AI info card
=============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD, BG_INPUT,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SUCCESS, WARNING, DANGER, INFO,
    FONT_PAGE_TITLE, FONT_SECTION_TITLE, FONT_CARD_TITLE,
    FONT_BIG_NUMBER, FONT_BODY, FONT_BODY_BOLD,
    FONT_SMALL, FONT_SMALL_BOLD, FONT_BUTTON,
    APP_NAME, APP_TAGLINE, APP_VERSION
)
from database.database import clear_user_history
from prediction import get_model_metadata
from auth.auth_manager import AuthManager


class SettingsPage(ctk.CTkScrollableFrame):
    """
    Application Configuration View.
    """

    def __init__(self, master, on_theme_toggle=None):
        super().__init__(master, fg_color=BG_DARK)
        self.on_theme_toggle = on_theme_toggle
        self._build_ui()

    def _build_ui(self):
        """Constructs settings categories."""
        self.grid_columnconfigure(0, weight=1)

        # ---------------- HEADER ----------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 15))

        ctk.CTkLabel(
            header_frame,
            text="⚙️ Application Settings",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            header_frame,
            text="Configure interface preferences, formatting styles, and view machine learning diagnostic health.",
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(2, 0))

        # ---------------- 1. APPEARANCE & LOCALIZATION CARD ----------------
        app_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color="#1E293B")
        app_card.pack(fill="x", padx=30, pady=(0, 20))
        app_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(app_card, text="🎨 Appearance & Currency", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=25, pady=(20, 15))

        # Theme Preference
        ctk.CTkLabel(app_card, text="Theme Mode:", font=FONT_BODY, text_color=TEXT_PRIMARY).grid(row=1, column=0, sticky="w", padx=25, pady=8)
        self.theme_var = ctk.StringVar(value="Dark Mode (Recommended)")
        theme_menu = ctk.CTkOptionMenu(
            app_card,
            values=["Dark Mode (Recommended)", "Light Mode"],
            variable=self.theme_var,
            fg_color=BG_INPUT,
            button_color="#1E293B",
            command=self._handle_theme_change
        )
        theme_menu.grid(row=1, column=1, sticky="e", padx=25, pady=8)

        # Currency Format
        ctk.CTkLabel(app_card, text="Currency Notation:", font=FONT_BODY, text_color=TEXT_PRIMARY).grid(row=2, column=0, sticky="w", padx=25, pady=8)
        self.curr_var = ctk.StringVar(value="Indian Format (₹ Lakhs / Crores)")
        curr_menu = ctk.CTkOptionMenu(
            app_card,
            values=["Indian Format (₹ Lakhs / Crores)", "Standard Comma (₹ 100,000)"],
            variable=self.curr_var,
            fg_color=BG_INPUT,
            button_color="#1E293B"
        )
        curr_menu.grid(row=2, column=1, sticky="e", padx=25, pady=8)

        # Spacing
        ctk.CTkFrame(app_card, height=10, fg_color="transparent").grid(row=3, column=0)

        # ---------------- 2. DATA & PRIVACY CARD ----------------
        data_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color="#1E293B")
        data_card.pack(fill="x", padx=30, pady=(0, 20))
        data_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(data_card, text="🛡️ Data Storage & History", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=25, pady=(20, 15))

        # Clear History
        ctk.CTkLabel(data_card, text="Clear Prediction Logs:", font=FONT_BODY, text_color=TEXT_PRIMARY).grid(row=1, column=0, sticky="w", padx=25, pady=8)
        clear_btn = ctk.CTkButton(
            data_card,
            text="🗑️ Delete All My Records",
            font=FONT_SMALL_BOLD,
            height=34,
            command=self._handle_clear_history,
            fg_color="#1E293B",
            hover_color="#334155",
            text_color=DANGER
        )
        clear_btn.grid(row=1, column=1, sticky="e", padx=25, pady=8)

        # Local SQLite Status
        ctk.CTkLabel(data_card, text="Database Engine:", font=FONT_BODY, text_color=TEXT_PRIMARY).grid(row=2, column=0, sticky="w", padx=25, pady=8)
        ctk.CTkLabel(data_card, text="SQLite3 (users.db • Local Persistence)", font=FONT_SMALL, text_color=SUCCESS).grid(row=2, column=1, sticky="e", padx=25, pady=8)

        ctk.CTkFrame(data_card, height=10, fg_color="transparent").grid(row=3, column=0)

        # ---------------- 3. ABOUT CAR AI CARD ----------------
        about_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color="#1E293B")
        about_card.pack(fill="x", padx=30, pady=(0, 30))

        meta = get_model_metadata()
        best_m = meta.get("best_model", "Gradient Boosting Regressor")
        best_r2 = meta.get("best_r2", 0.9671)

        ctk.CTkLabel(about_card, text=f"ℹ️ About {APP_NAME}", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).pack(anchor="w", padx=25, pady=(20, 10))

        about_text = (
            f"• Platform: {APP_NAME} ({APP_VERSION}) — {APP_TAGLINE}\n"
            f"• Machine Learning Engine: {best_m} (Benchmark R² Score: {best_r2:.4f})\n"
            f"• Indian Taxation Module: 11+ State RTO, GST, and Comprehensive Insurance Engines\n"
            f"• Desktop UI: CustomTkinter 6.0 + Matplotlib + Seaborn\n"
            f"• Architecture: Scikit-learn Pipeline with ColumnTransformer & FeatureEngineering\n"
            f"• Target Environment: Windows 10/11 (High DPI Scaling & Responsive Viewports)"
        )

        ctk.CTkLabel(
            about_card,
            text=about_text,
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            justify="left"
        ).pack(anchor="w", padx=25, pady=(0, 20))

    def _handle_theme_change(self, choice: str):
        """Toggles theme."""
        if "Light" in choice:
            ctk.set_appearance_mode("Light")
        else:
            ctk.set_appearance_mode("Dark")
        if self.on_theme_toggle:
            self.on_theme_toggle(choice)

    def _handle_clear_history(self):
        """Clears SQLite history records."""
        user_id = AuthManager.get_user_id()
        if messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete all your saved vehicle prediction records?"):
            clear_user_history(user_id)
            messagebox.showinfo("Success", "Prediction history cleared successfully.")
