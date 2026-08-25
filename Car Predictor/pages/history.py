"""
=============================================================================
CAR AI — Prediction History View
Module: pages/history.py
=============================================================================
Searchable SQLite history logger featuring:
- Search filter by Brand, Model, State, Fuel
- Multi-criteria sorting (Date, Price)
- Deletion of individual records and bulk history clearing
- Instant reload & statistics integration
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
    FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_SMALL_BOLD, FONT_BUTTON
)
from database.database import get_user_predictions, delete_prediction, clear_user_history
from config.india_tax_config import format_inr
from auth.auth_manager import AuthManager


class HistoryPage(ctk.CTkFrame):
    """
    User Valuation History View.
    """

    def __init__(self, master):
        super().__init__(master, fg_color=BG_DARK)
        self._build_ui()

    def refresh_history(self):
        """Reloads history records."""
        self._load_table()

    def _build_ui(self):
        """Constructs search bar, controls, and scrollable table."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ---------------- 1. HEADER ----------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=30, pady=(20, 10))
        header_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header_frame,
            text="📜 My Prediction History",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).grid(row=0, column=0, sticky="w")

        self.count_badge = ctk.CTkLabel(
            header_frame,
            text="0 Saved Records",
            font=FONT_SMALL_BOLD,
            text_color=ACCENT_PRIMARY,
            fg_color="#1E2A44",
            corner_radius=8,
            padx=12,
            pady=4
        )
        self.count_badge.grid(row=0, column=1, sticky="e")

        # ---------------- 2. SEARCH & CONTROLS TOOLBAR ----------------
        tool_bar = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        tool_bar.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 15))
        tool_bar.grid_columnconfigure(0, weight=1)

        # Search Entry
        self.search_entry = ctk.CTkEntry(
            tool_bar,
            height=38,
            placeholder_text="🔍 Search by Brand, Model, State, or Fuel...",
            fg_color=BG_INPUT,
            border_color="#2D3B55",
            font=FONT_BODY
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(15, 10), pady=12)
        self.search_entry.bind("<KeyRelease>", lambda e: self._load_table())

        # Sort Menu
        self.sort_options = {
            "Newest First": "date_desc",
            "Oldest First": "date_asc",
            "Highest Price": "price_desc",
            "Lowest Price": "price_asc"
        }
        self.sort_var = ctk.StringVar(value="Newest First")
        self.sort_menu = ctk.CTkOptionMenu(
            tool_bar,
            values=list(self.sort_options.keys()),
            variable=self.sort_var,
            width=150,
            height=38,
            command=lambda e: self._load_table(),
            fg_color=BG_INPUT,
            button_color="#1E293B"
        )
        self.sort_menu.grid(row=0, column=1, padx=6, pady=12)

        # Refresh button
        refresh_btn = ctk.CTkButton(
            tool_bar,
            text="🔄 Refresh",
            width=85,
            height=38,
            command=self._load_table,
            fg_color="#1E2A44",
            hover_color="#2D3B55",
            text_color=ACCENT_PRIMARY
        )
        refresh_btn.grid(row=0, column=2, padx=6, pady=12)

        # Clear All button
        clear_btn = ctk.CTkButton(
            tool_bar,
            text="🗑️ Clear All",
            width=90,
            height=38,
            command=self._handle_clear_all,
            fg_color="#1E293B",
            hover_color="#334155",
            text_color=DANGER
        )
        clear_btn.grid(row=0, column=3, padx=(6, 15), pady=12)

        # ---------------- 3. SCROLLABLE RECORDS CONTAINER ----------------
        self.table_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        self.table_card.grid(row=2, column=0, sticky="nsew", padx=30, pady=(0, 25))
        self.table_card.grid_columnconfigure(0, weight=1)
        self.table_card.grid_rowconfigure(1, weight=1)

        # Table Header
        t_header = ctk.CTkFrame(self.table_card, height=40, fg_color="#1E2A44", corner_radius=10)
        t_header.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 8))
        t_header.grid_columnconfigure(0, weight=2)
        t_header.grid_columnconfigure(1, weight=3)
        t_header.grid_columnconfigure(2, weight=1)
        t_header.grid_columnconfigure(3, weight=2)
        t_header.grid_columnconfigure(4, weight=2)
        t_header.grid_columnconfigure(5, weight=1)

        ctk.CTkLabel(t_header, text="Date & Time", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=0, sticky="w", padx=15, pady=8)
        ctk.CTkLabel(t_header, text="Vehicle (Make & Model)", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=1, sticky="w", padx=10, pady=8)
        ctk.CTkLabel(t_header, text="Year", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=2, sticky="w", padx=10, pady=8)
        ctk.CTkLabel(t_header, text="Estimated Resale", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=3, sticky="w", padx=10, pady=8)
        ctk.CTkLabel(t_header, text="New On-Road", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=4, sticky="w", padx=10, pady=8)
        ctk.CTkLabel(t_header, text="Action", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=5, sticky="e", padx=15, pady=8)

        # Scrollable Rows
        self.rows_scroll = ctk.CTkScrollableFrame(self.table_card, fg_color="transparent")
        self.rows_scroll.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        self.rows_scroll.grid_columnconfigure(0, weight=2)
        self.rows_scroll.grid_columnconfigure(1, weight=3)
        self.rows_scroll.grid_columnconfigure(2, weight=1)
        self.rows_scroll.grid_columnconfigure(3, weight=2)
        self.rows_scroll.grid_columnconfigure(4, weight=2)
        self.rows_scroll.grid_columnconfigure(5, weight=1)

        # Initial Load
        self._load_table()

    def _load_table(self):
        """Loads records from SQLite."""
        for w in self.rows_scroll.winfo_children():
            w.destroy()

        user_id = AuthManager.get_user_id()
        search = self.search_entry.get().strip()
        sort_key = self.sort_options.get(self.sort_var.get(), "date_desc")

        records = get_user_predictions(user_id=user_id, search_query=search, sort_by=sort_key)
        self.count_badge.configure(text=f"{len(records)} Saved Records")

        if not records:
            empty_lbl = ctk.CTkLabel(
                self.rows_scroll,
                text="No valuation records found. Run a prediction on the 'Predict' tab to save records.",
                font=FONT_BODY,
                text_color=TEXT_MUTED
            )
            empty_lbl.pack(pady=40)
            return

        for idx, rec in enumerate(records):
            r_id = rec["id"]
            row_frame = ctk.CTkFrame(
                self.rows_scroll,
                fg_color=BG_INPUT if idx % 2 == 0 else "transparent",
                corner_radius=8
            )
            row_frame.pack(fill="x", pady=2)
            row_frame.grid_columnconfigure(0, weight=2)
            row_frame.grid_columnconfigure(1, weight=3)
            row_frame.grid_columnconfigure(2, weight=1)
            row_frame.grid_columnconfigure(3, weight=2)
            row_frame.grid_columnconfigure(4, weight=2)
            row_frame.grid_columnconfigure(5, weight=1)

            # Date
            ctk.CTkLabel(row_frame, text=str(rec["prediction_date"])[:16], font=FONT_SMALL, text_color=TEXT_SECONDARY).grid(row=0, column=0, sticky="w", padx=15, pady=8)

            # Car
            car_str = f"{rec['brand']} {rec['model']}"
            ctk.CTkLabel(row_frame, text=car_str, font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY).grid(row=0, column=1, sticky="w", padx=10, pady=8)

            # Year
            ctk.CTkLabel(row_frame, text=str(rec["year"]), font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=0, column=2, sticky="w", padx=10, pady=8)

            # Estimated Price
            ctk.CTkLabel(row_frame, text=format_inr(rec["predicted_price"]), font=FONT_BODY_BOLD, text_color=SUCCESS).grid(row=0, column=3, sticky="w", padx=10, pady=8)

            # On-Road
            ctk.CTkLabel(row_frame, text=format_inr(rec["on_road_price"]), font=FONT_BODY, text_color=INFO).grid(row=0, column=4, sticky="w", padx=10, pady=8)

            # Delete button
            del_btn = ctk.CTkButton(
                row_frame,
                text="🗑️",
                width=34,
                height=30,
                command=lambda pid=r_id: self._handle_delete_single(pid),
                fg_color="transparent",
                hover_color="#334155",
                text_color=DANGER
            )
            del_btn.grid(row=0, column=5, sticky="e", padx=15, pady=8)

    def _handle_delete_single(self, prediction_id: int):
        """Deletes one record."""
        user_id = AuthManager.get_user_id()
        if delete_prediction(prediction_id, user_id=user_id):
            self._load_table()

    def _handle_clear_all(self):
        """Confirms and deletes all records."""
        user_id = AuthManager.get_user_id()
        if messagebox.askyesno("Confirm Clear", "Are you sure you want to delete all your saved prediction records?"):
            clear_user_history(user_id)
            self._load_table()
