"""
=============================================================================
CAR AI — Registration Screen
Module: auth/register_page.py
=============================================================================
Modern user registration interface with:
- Full Name, Username, Email, Password, Confirm Password validation
- Minimum 8-character password constraint check
- Duplicate username / email detection
- Direct routing to login on success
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
from database.database import register_user


class RegisterPage(ctk.CTkFrame):
    """
    User Registration Card View.
    """

    def __init__(self, master, on_register_success, on_navigate_login):
        super().__init__(master, fg_color=BG_DARK)
        self.on_register_success = on_register_success
        self.on_navigate_login = on_navigate_login
        self.show_password = False

        self._build_ui()

    def _build_ui(self):
        """Builds registration card."""
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(
            self,
            width=500,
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
        ).pack(pady=(25, 4))

        ctk.CTkLabel(
            card,
            text="CREATE ACCOUNT",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY
        ).pack(pady=(0, 2))

        ctk.CTkLabel(
            card,
            text="Join the next-generation automobile valuation system",
            font=FONT_SMALL,
            text_color=TEXT_SECONDARY
        ).pack(pady=(0, 15))

        # Form
        form_frame = ctk.CTkFrame(card, fg_color="transparent")
        form_frame.pack(fill="x", padx=40, pady=0)
        form_frame.grid_columnconfigure(0, weight=1)

        # 1. Full Name
        ctk.CTkLabel(form_frame, text="Full Name", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 2))
        self.name_entry = ctk.CTkEntry(form_frame, height=40, placeholder_text="e.g. Ramesh Kumar", fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.name_entry.pack(fill="x", pady=(0, 10))

        # 2. Username
        ctk.CTkLabel(form_frame, text="Username", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 2))
        self.user_entry = ctk.CTkEntry(form_frame, height=40, placeholder_text="Choose a unique username", fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.user_entry.pack(fill="x", pady=(0, 10))

        # 3. Email Address
        ctk.CTkLabel(form_frame, text="Email Address", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 2))
        self.email_entry = ctk.CTkEntry(form_frame, height=40, placeholder_text="name@example.com", fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.email_entry.pack(fill="x", pady=(0, 10))

        # 4. Password
        ctk.CTkLabel(form_frame, text="Password (min 8 characters)", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 2))
        self.pw_entry = ctk.CTkEntry(form_frame, height=40, placeholder_text="Create a strong password", show="•", fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.pw_entry.pack(fill="x", pady=(0, 10))

        # 5. Confirm Password
        ctk.CTkLabel(form_frame, text="Confirm Password", font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY, anchor="w").pack(fill="x", pady=(0, 2))
        self.confirm_pw_entry = ctk.CTkEntry(form_frame, height=40, placeholder_text="Re-enter your password", show="•", fg_color=BG_INPUT, border_color="#2D3B55", text_color=TEXT_PRIMARY)
        self.confirm_pw_entry.pack(fill="x", pady=(0, 10))

        # Alert label
        self.status_lbl = ctk.CTkLabel(form_frame, text="", font=FONT_SMALL, text_color=DANGER)
        self.status_lbl.pack(fill="x", pady=(0, 10))

        # Submit CTA
        self.submit_btn = ctk.CTkButton(
            form_frame,
            text="CREATE MY ACCOUNT",
            font=FONT_BUTTON,
            height=44,
            command=self._handle_register,
            fg_color=ACCENT_PRIMARY,
            hover_color="#00B4D8",
            text_color="#0B1020"
        )
        self.submit_btn.pack(fill="x", pady=(0, 12))

        # Footer Link to Login
        foot_row = ctk.CTkFrame(card, fg_color="transparent")
        foot_row.pack(pady=(0, 25))

        ctk.CTkLabel(foot_row, text="Already have an account?", font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(side="left", padx=4)
        login_link = ctk.CTkButton(
            foot_row,
            text="Login here",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=ACCENT_PRIMARY,
            fg_color="transparent",
            hover_color=BG_CARD,
            width=80,
            command=self.on_navigate_login
        )
        login_link.pack(side="left")

    def _handle_register(self):
        """Validates inputs and registers user."""
        name = self.name_entry.get().strip()
        username = self.user_entry.get().strip()
        email = self.email_entry.get().strip()
        pw = self.pw_entry.get().strip()
        cpw = self.confirm_pw_entry.get().strip()

        if not name or not username or not email or not pw:
            self._show_error("All fields are required.")
            return

        if "@" not in email or "." not in email:
            self._show_error("Please enter a valid email address.")
            return

        if len(pw) < 8:
            self._show_error("Password must be at least 8 characters long.")
            return

        if pw != cpw:
            self._show_error("Passwords do not match. Please verify.")
            return

        ok, msg, user_dict = register_user(name, username, email, pw)
        if ok:
            self.status_lbl.configure(text=f"✅ {msg} Redirecting to login...", text_color=SUCCESS)
            self.after(1000, self.on_navigate_login)
        else:
            self._show_error(msg)

    def _show_error(self, message: str):
        """Displays error message."""
        self.status_lbl.configure(text=f"⚠️ {message}", text_color=DANGER)
