"""
=============================================================================
CAR AI — User Profile & Account Management View
Module: pages/profile.py
=============================================================================
Features:
- Profile overview with live stats
- Profile information editor (Full Name, Email)
- Account creation timestamp & security status
=============================================================================
"""

import customtkinter as ctk
from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD, BG_INPUT,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SUCCESS, WARNING, DANGER, INFO,
    FONT_PAGE_TITLE, FONT_SECTION_TITLE, FONT_CARD_TITLE,
    FONT_BIG_NUMBER, FONT_BODY, FONT_BODY_BOLD,
    FONT_SMALL, FONT_SMALL_BOLD, FONT_BUTTON
)
from database.database import update_user_profile, get_user_dashboard_stats
from auth.auth_manager import AuthManager


class ProfilePage(ctk.CTkScrollableFrame):
    """
    User Profile View.
    """

    def __init__(self, master, on_profile_updated=None):
        super().__init__(master, fg_color=BG_DARK)
        self.on_profile_updated = on_profile_updated
        self._build_ui()

    def refresh_profile(self):
        """Reloads profile data from session."""
        user = AuthManager.get_user() or {}
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, user.get("full_name", "Prashant Sharma"))

        self.username_val_lbl.configure(text=f"@{user.get('username', 'prashant')}")

        self.email_entry.delete(0, "end")
        self.email_entry.insert(0, user.get("email", "prashant@car.ai"))

        self.created_val_lbl.configure(text=str(user.get("created_at", "2026-08-18 12:00:00"))[:10])

        user_id = AuthManager.get_user_id()
        stats = get_user_dashboard_stats(user_id)
        self.preds_val_lbl.configure(text=f"{stats['total_predictions']} Completed Valuations")

    def _build_ui(self):
        """Constructs profile view."""
        self.grid_columnconfigure(0, weight=1)

        # ---------------- HEADER ----------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 15))

        ctk.CTkLabel(
            header_frame,
            text="👤 My User Profile",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            header_frame,
            text="Manage your personal account credentials and view your valuation engagement statistics.",
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(2, 0))

        # ---------------- PROFILE CARD CONTAINER ----------------
        card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color="#1E293B")
        card.pack(fill="x", padx=30, pady=(0, 20))
        card.grid_columnconfigure((0, 1), weight=1)

        # Top Avatar & Name Banner
        avatar_frame = ctk.CTkFrame(card, fg_color="#1E2A44", corner_radius=12)
        avatar_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=25, pady=(25, 20))
        avatar_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(avatar_frame, text="👤", font=ctk.CTkFont(size=44)).grid(row=0, column=0, rowspan=2, padx=(20, 15), pady=18)

        user = AuthManager.get_user() or {}
        self.avatar_name_lbl = ctk.CTkLabel(
            avatar_frame,
            text=user.get("full_name", "Prashant Sharma"),
            font=FONT_SECTION_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        self.avatar_name_lbl.grid(row=0, column=1, sticky="w", pady=(18, 0))

        self.username_val_lbl = ctk.CTkLabel(
            avatar_frame,
            text=f"@{user.get('username', 'prashant')}",
            font=FONT_BODY,
            text_color=ACCENT_PRIMARY,
            anchor="w"
        )
        self.username_val_lbl.grid(row=1, column=1, sticky="w", pady=(0, 18))

        # Form Inputs Frame
        # 1. Full Name
        ctk.CTkLabel(card, text="Full Name", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY).grid(row=1, column=0, sticky="w", padx=25, pady=(5, 2))
        self.name_entry = ctk.CTkEntry(card, height=40, fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.name_entry.insert(0, user.get("full_name", "Prashant Sharma"))
        self.name_entry.grid(row=2, column=0, sticky="ew", padx=25, pady=(0, 15))

        # 2. Email
        ctk.CTkLabel(card, text="Email Address", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY).grid(row=1, column=1, sticky="w", padx=25, pady=(5, 2))
        self.email_entry = ctk.CTkEntry(card, height=40, fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.email_entry.insert(0, user.get("email", "prashant@car.ai"))
        self.email_entry.grid(row=2, column=1, sticky="ew", padx=25, pady=(0, 15))

        # 3. Account Created
        ctk.CTkLabel(card, text="Account Created", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY).grid(row=3, column=0, sticky="w", padx=25, pady=(5, 2))
        self.created_val_lbl = ctk.CTkLabel(card, text=str(user.get("created_at", "2026-08-18"))[:10], font=FONT_BODY, text_color=TEXT_SECONDARY, anchor="w")
        self.created_val_lbl.grid(row=4, column=0, sticky="w", padx=25, pady=(0, 15))

        # 4. Total Predictions
        ctk.CTkLabel(card, text="Valuation Activity", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY).grid(row=3, column=1, sticky="w", padx=25, pady=(5, 2))
        self.preds_val_lbl = ctk.CTkLabel(card, text="4 Completed Valuations", font=FONT_BODY, text_color=SUCCESS, anchor="w")
        self.preds_val_lbl.grid(row=4, column=1, sticky="w", padx=25, pady=(0, 15))

        # Alert feedback
        self.status_lbl = ctk.CTkLabel(card, text="", font=FONT_SMALL, text_color=SUCCESS)
        self.status_lbl.grid(row=5, column=0, columnspan=2, sticky="ew", padx=25, pady=(0, 10))

        # Save Button
        save_btn = ctk.CTkButton(
            card,
            text="💾 SAVE PROFILE CHANGES",
            font=FONT_BUTTON,
            height=44,
            command=self._handle_save_profile,
            fg_color=ACCENT_PRIMARY,
            hover_color="#00B4D8",
            text_color="#0B1020"
        )
        save_btn.grid(row=6, column=0, columnspan=2, sticky="ew", padx=25, pady=(0, 25))

        # Security Card
        sec_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color="#1E293B")
        sec_card.pack(fill="x", padx=30, pady=(0, 30))

        ctk.CTkLabel(sec_card, text="🔒 Account Security & Encryption", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).pack(anchor="w", padx=25, pady=(20, 8))
        ctk.CTkLabel(
            sec_card,
            text="• Password Storage: Salted PBKDF2 HMAC-SHA256 (100,000 Iterations)\n• Database: SQLite (Parametric SQL Sanitization)\n• Session Protection: Local Encrypted Storage",
            font=FONT_SMALL,
            text_color=TEXT_SECONDARY,
            justify="left"
        ).pack(anchor="w", padx=25, pady=(0, 20))

    def _handle_save_profile(self):
        """Saves edited profile to SQLite and updates AuthManager."""
        user_id = AuthManager.get_user_id()
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()

        if not name or not email or "@" not in email:
            self.status_lbl.configure(text="⚠️ Please enter a valid name and email.", text_color=DANGER)
            return

        ok, msg = update_user_profile(user_id, name, email)
        if ok:
            # Update active session dict
            user = AuthManager.get_user() or {}
            user["full_name"] = name
            user["email"] = email
            AuthManager.set_user(user)

            self.avatar_name_lbl.configure(text=name)
            self.status_lbl.configure(text=f"✅ {msg}", text_color=SUCCESS)
            if self.on_profile_updated:
                self.on_profile_updated()
        else:
            self.status_lbl.configure(text=f"⚠️ {msg}", text_color=DANGER)
