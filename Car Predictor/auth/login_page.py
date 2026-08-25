"""
=============================================================================
CAR AI — Premium Login Screen
Module: auth/login_page.py
=============================================================================
Modern login interface featuring:
- Segoe UI large typography
- Password masking with toggle eye button
- Remember me option
- Error and success alert styling
- Seamless navigation hooks for Registration & Password Reset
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
from database.database import authenticate_user
from auth.auth_manager import AuthManager


class LoginPage(ctk.CTkFrame):
    """
    Modern card-based Login view.
    """

    def __init__(self, master, on_login_success, on_navigate_register, on_navigate_forgot):
        super().__init__(master, fg_color=BG_DARK)
        self.on_login_success = on_login_success
        self.on_navigate_register = on_navigate_register
        self.on_navigate_forgot = on_navigate_forgot
        self.show_password = False

        self._build_ui()

    def _build_ui(self):
        """Constructs the centered modern login card."""
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Centered Container Card
        card = ctk.CTkFrame(
            self,
            width=460,
            corner_radius=16,
            fg_color=BG_CARD,
            border_width=1,
            border_color="#1E293B"
        )
        card.grid(row=0, column=0, padx=20, pady=20)
        card.grid_columnconfigure(0, weight=1)

        # Logo Badge
        logo_lbl = ctk.CTkLabel(
            card,
            text="⚡ CAR AI",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=ACCENT_PRIMARY
        )
        logo_lbl.pack(pady=(35, 5))

        # Main Heading
        heading_lbl = ctk.CTkLabel(
            card,
            text="WELCOME BACK",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY
        )
        heading_lbl.pack(pady=(0, 2))

        # Subtitle
        sub_lbl = ctk.CTkLabel(
            card,
            text="AI-Powered Indian Car Valuation",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=TEXT_SECONDARY
        )
        sub_lbl.pack(pady=(0, 25))

        # Form Inputs Frame
        form_frame = ctk.CTkFrame(card, fg_color="transparent")
        form_frame.pack(fill="x", padx=40, pady=0)
        form_frame.grid_columnconfigure(0, weight=1)

        # 1. Username / Email Entry
        ctk.CTkLabel(
            form_frame,
            text="Username or Email",
            font=FONT_BODY_BOLD,
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 4))

        self.user_entry = ctk.CTkEntry(
            form_frame,
            height=44,
            placeholder_text="Enter your username or email",
            fg_color=BG_INPUT,
            border_color="#2D3B55",
            text_color=TEXT_PRIMARY,
            font=FONT_BODY
        )
        self.user_entry.pack(fill="x", pady=(0, 16))
        self.user_entry.insert(0, "prashant")  # Default demo prefill

        # 2. Password Entry with Eye Toggle
        ctk.CTkLabel(
            form_frame,
            text="Password",
            font=FONT_BODY_BOLD,
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 4))

        pw_container = ctk.CTkFrame(form_frame, fg_color="transparent")
        pw_container.pack(fill="x", pady=(0, 10))
        pw_container.grid_columnconfigure(0, weight=1)

        self.pw_entry = ctk.CTkEntry(
            pw_container,
            height=44,
            placeholder_text="Enter your password",
            show="•",
            fg_color=BG_INPUT,
            border_color="#2D3B55",
            text_color=TEXT_PRIMARY,
            font=FONT_BODY
        )
        self.pw_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.pw_entry.insert(0, "Demo@1234")  # Default demo password prefill
        self.pw_entry.bind("<Return>", lambda e: self._handle_login())

        self.eye_btn = ctk.CTkButton(
            pw_container,
            text="👁️",
            width=44,
            height=44,
            command=self._toggle_password_visibility,
            fg_color="#1E293B",
            hover_color="#334155",
            font=ctk.CTkFont(size=14)
        )
        self.eye_btn.grid(row=0, column=1)

        # Options Row (Remember Me & Forgot Password)
        opt_row = ctk.CTkFrame(form_frame, fg_color="transparent")
        opt_row.pack(fill="x", pady=(5, 15))

        self.remember_var = ctk.BooleanVar(value=True)
        remember_cb = ctk.CTkCheckBox(
            opt_row,
            text="Remember me",
            variable=self.remember_var,
            font=FONT_SMALL,
            text_color=TEXT_SECONDARY,
            checkbox_height=18,
            checkbox_width=18,
            border_color="#38BDF8",
            fg_color=ACCENT_PRIMARY
        )
        remember_cb.pack(side="left")

        forgot_btn = ctk.CTkButton(
            opt_row,
            text="Forgot Password?",
            font=FONT_SMALL,
            text_color=ACCENT_PRIMARY,
            fg_color="transparent",
            hover_color=BG_CARD,
            width=100,
            command=self.on_navigate_forgot
        )
        forgot_btn.pack(side="right")

        # Status / Error Alert Label
        self.status_lbl = ctk.CTkLabel(
            form_frame,
            text="",
            font=FONT_SMALL,
            text_color=DANGER
        )
        self.status_lbl.pack(fill="x", pady=(0, 10))

        # 3. Main Login Button
        self.login_btn = ctk.CTkButton(
            form_frame,
            text="LOGIN TO CAR AI",
            font=FONT_BUTTON,
            height=46,
            command=self._handle_login,
            fg_color=ACCENT_PRIMARY,
            hover_color="#00B4D8",
            text_color="#0B1020"
        )
        self.login_btn.pack(fill="x", pady=(0, 15))

        # 4. Create Account Link
        reg_row = ctk.CTkFrame(card, fg_color="transparent")
        reg_row.pack(pady=(0, 30))

        ctk.CTkLabel(
            reg_row,
            text="Don't have an account?",
            font=FONT_SMALL,
            text_color=TEXT_SECONDARY
        ).pack(side="left", padx=4)

        reg_link = ctk.CTkButton(
            reg_row,
            text="Create Account",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=ACCENT_PRIMARY,
            fg_color="transparent",
            hover_color=BG_CARD,
            width=90,
            command=self.on_navigate_register
        )
        reg_link.pack(side="left")

    def _toggle_password_visibility(self):
        """Toggles between masked and unmasked password text."""
        self.show_password = not self.show_password
        if self.show_password:
            self.pw_entry.configure(show="")
            self.eye_btn.configure(text="🔒")
        else:
            self.pw_entry.configure(show="•")
            self.eye_btn.configure(text="👁️")

    def _handle_login(self):
        """Validates inputs and authenticates against SQLite."""
        username = self.user_entry.get().strip()
        password = self.pw_entry.get().strip()

        if not username:
            self._show_error("Please enter your username or email.")
            return

        if not password:
            self._show_error("Please enter your password.")
            return

        ok, msg, user_dict = authenticate_user(username, password)
        if ok:
            AuthManager.set_user(user_dict)
            self.status_lbl.configure(text="✅ Login successful! Redirecting...", text_color=SUCCESS)
            self.after(300, lambda: self.on_login_success(user_dict))
        else:
            self._show_error(msg)

    def _show_error(self, message: str):
        """Displays error feedback banner."""
        self.status_lbl.configure(text=f"⚠️ {message}", text_color=DANGER)
