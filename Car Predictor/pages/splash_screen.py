"""
=============================================================================
CAR AI — Startup Splash Screen
Module: pages/splash_screen.py
=============================================================================
Animated startup presentation featuring:
- Hero branding typography ("CAR AI — Smart. Fast. Indian.")
- Progress loader animation with step-by-step diagnostic status
- Smooth automatic handover to Login Page
=============================================================================
"""

import customtkinter as ctk
from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    FONT_SPLASH_TITLE, FONT_PAGE_TITLE, FONT_BODY, FONT_SMALL
)


class SplashScreen(ctk.CTkFrame):
    """
    Animated application splash screen view.
    """

    def __init__(self, master, on_finish):
        super().__init__(master, fg_color=BG_DARK)
        self.on_finish = on_finish
        self.progress_val = 0.0

        self._build_ui()
        self._animate_progress()

    def _build_ui(self):
        """Builds hero splash presentation."""
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        center_card = ctk.CTkFrame(self, fg_color="transparent")
        center_card.grid(row=0, column=0)

        # Icon / Badge
        icon_lbl = ctk.CTkLabel(
            center_card,
            text="🚗 ⚡",
            font=ctk.CTkFont(family="Segoe UI", size=54)
        )
        icon_lbl.pack(pady=(0, 10))

        # Main Brand Title
        brand_lbl = ctk.CTkLabel(
            center_card,
            text="CAR AI",
            font=FONT_SPLASH_TITLE,
            text_color=ACCENT_PRIMARY
        )
        brand_lbl.pack(pady=(0, 4))

        # Subtitle
        sub_lbl = ctk.CTkLabel(
            center_card,
            text="Indian Car Price Prediction System",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=TEXT_PRIMARY
        )
        sub_lbl.pack(pady=(0, 4))

        # Tagline
        tag_lbl = ctk.CTkLabel(
            center_card,
            text="Smart. Fast. Indian.",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="normal"),
            text_color=ACCENT_SECONDARY
        )
        tag_lbl.pack(pady=(0, 35))

        # Animated Progress Bar
        self.pbar = ctk.CTkProgressBar(
            center_card,
            width=360,
            height=10,
            corner_radius=5,
            progress_color=ACCENT_PRIMARY,
            fg_color="#1E293B"
        )
        self.pbar.pack(pady=(0, 12))
        self.pbar.set(0)

        # Loading Status text
        self.status_lbl = ctk.CTkLabel(
            center_card,
            text="Initializing Machine Learning Pipeline...",
            font=FONT_SMALL,
            text_color=TEXT_SECONDARY
        )
        self.status_lbl.pack()

    def _animate_progress(self):
        """Simulates smooth progressive loading steps."""
        self.progress_val += 0.05
        self.pbar.set(self.progress_val)

        if self.progress_val < 0.35:
            self.status_lbl.configure(text="Loading Gradient Boosting & Tree Ensembles...")
        elif self.progress_val < 0.70:
            self.status_lbl.configure(text="Initializing State Tax & Ownership Engine...")
        elif self.progress_val < 0.95:
            self.status_lbl.configure(text="Connecting to SQLite Database...")
        else:
            self.status_lbl.configure(text="Ready!")

        if self.progress_val < 1.0:
            self.after(55, self._animate_progress)
        else:
            self.after(250, self.on_finish)
