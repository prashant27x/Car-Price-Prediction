"""
=============================================================================
CAR AI — Password Reset Screen
Module: auth/forgot_password.py
=============================================================================
Provides self-service password reset for local SQLite users with validation.
=============================================================================
"""

import customtkinter as ctk
from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD, BG_INPUT,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    DANGER, SUCCESS, FONT_PAGE_TITLE, FONT_SECTION_TITLE,
    FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_BUTTON
)
from database.database import reset_password


class ForgotPasswordPage(ctk.CTkFrame):
    """
    Password Recovery Card View.
    """

    def __init__(self, master, on_reset_success, on_navigate_login):
        super().__init__(master, fg_color=BG_DARK)
        self.on_reset_success = on_reset_success
        self.on_navigate_login = on_navigate_login

        self._build_ui()

    def _build_ui(self):
        """Constructs recovery card."""
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(
            self,
            width=480,
            corner_radius=16,
            fg_color=BG_CARD,
            border_width=1,
            border_color="#1E293B"
        )
        card.grid(row=0, column=0, padx=20, pady=20)
        card.grid_columnconfigure(0, weight=1)

        # Header
        ctk.CTkLabel(
            card,
            text="⚡ CAR AI",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=ACCENT_PRIMARY
        ).pack(pady=(30, 4))

        ctk.CTkLabel(
            card,
            text="RESET PASSWORD",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY
        ).pack(pady=(0, 2))

        ctk.CTkLabel(
            card,
            text="Enter your account credentials to set a new password",
            font=FONT_SMALL,
            text_color=TEXT_SECONDARY
        ).pack(pady=(0, 20))

        # Form
        form_frame = ctk.CTkFrame(card, fg_color="transparent")
        form_frame.pack(fill="x", padx=40, pady=0)
        form_frame.grid_columnconfigure(0, weight=1)

        # 1. Username / Email
        ctk.CTkLabel(form_frame, text="Username or Email", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 2))
        self.ident_entry = ctk.CTkEntry(form_frame, height=42, placeholder_text="Enter registered username or email", fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.ident_entry.pack(fill="x", pady=(0, 12))

        # 2. New Password
        ctk.CTkLabel(form_frame, text="New Password (min 8 chars)", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 2))
        self.new_pw_entry = ctk.CTkEntry(form_frame, height=42, placeholder_text="Enter new password", show="•", fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.new_pw_entry.pack(fill="x", pady=(0, 12))

        # 3. Confirm New Password
        ctk.CTkLabel(form_frame, text="Confirm New Password", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 2))
        self.confirm_pw_entry = ctk.CTkEntry(form_frame, height=42, placeholder_text="Re-enter new password", show="•", fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.confirm_pw_entry.pack(fill="x", pady=(0, 12))

        # Alert
        self.status_lbl = ctk.CTkLabel(form_frame, text="", font=FONT_SMALL, text_color=DANGER)
        self.status_lbl.pack(fill="x", pady=(0, 10))

        # Reset Button
        self.reset_btn = ctk.CTkButton(
            form_frame,
            text="UPDATE PASSWORD",
            font=FONT_BUTTON,
            height=44,
            command=self._handle_reset,
            fg_color=ACCENT_PRIMARY,
            hover_color="#00B4D8",
            text_color="#0B1020"
        )
        self.reset_btn.pack(fill="x", pady=(0, 15))

        # Back to Login
        back_btn = ctk.CTkButton(
            card,
            text="← Back to Login",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=ACCENT_PRIMARY,
            fg_color="transparent",
            hover_color=BG_CARD,
            command=self.on_navigate_login
        )
        back_btn.pack(pady=(0, 25))

    def _handle_reset(self):
        """Processes password reset."""
        ident = self.ident_entry.get().strip()
        pw = self.new_pw_entry.get().strip()
        cpw = self.confirm_pw_entry.get().strip()

        if not ident or not pw:
            self._show_error("Please fill in all fields.")
            return

        if len(pw) < 8:
            self._show_error("New password must be at least 8 characters long.")
            return

        if pw != cpw:
            self._show_error("Passwords do not match.")
            return

        ok, msg = reset_password(ident, pw)
        if ok:
            self.status_lbl.configure(text=f"✅ {msg}", text_color=SUCCESS)
            self.after(1200, self.on_navigate_login)
        else:
            self._show_error(msg)

    def _show_error(self, message: str):
        self.status_lbl.configure(text=f"⚠️ {message}", text_color=DANGER)
