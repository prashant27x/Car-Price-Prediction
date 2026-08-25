"""
=============================================================================
CAR AI — India On-Road Price & Statutory Tax Calculator View
Module: pages/tax_calculator.py
=============================================================================
Dedicated calculator for estimating Indian state-by-state on-road costs:
- Ex-Showroom base factory price decomposition
- Embedded GST + Compensation Cess
- State RTO / Road Registration Tax
- Comprehensive / OD + Third Party Insurance
- FASTag, Green / Municipal Cess & Smart Card fees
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
    FONT_SMALL, FONT_BUTTON
)
from config.india_tax_config import (
    AVAILABLE_STATES, DEFAULT_STATE,
    calculate_full_on_road_price, format_inr, TAX_DISCLAIMER
)


class TaxCalculatorPage(ctk.CTkScrollableFrame):
    """
    Dedicated Indian On-Road Cost Calculator View.
    """

    def __init__(self, master):
        super().__init__(master, fg_color=BG_DARK)
        self._build_ui()

    def _build_ui(self):
        """Constructs calculator input and breakdown cards."""
        self.grid_columnconfigure(0, weight=1)

        # ---------------- HEADER ----------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 15))

        ctk.CTkLabel(
            header_frame,
            text="🏛️ India On-Road Price & Tax Calculator",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            header_frame,
            text="Calculate comprehensive state-level RTO registration, GST, and insurance estimates across 11+ Indian states.",
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(2, 0))

        # ---------------- 2-COLUMN LAYOUT (Inputs vs Output) ----------------
        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(fill="x", padx=30, pady=0)
        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)

        # LEFT: Inputs Card
        in_card = ctk.CTkFrame(grid_frame, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        in_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=5)
        in_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(in_card, text="📝 Vehicle & State Parameters", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 15))

        # State
        ctk.CTkLabel(in_card, text="Registration State:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=1, column=0, sticky="w", padx=20, pady=8)
        self.state_var = ctk.StringVar(value="Delhi")
        self.state_menu = ctk.CTkOptionMenu(in_card, values=AVAILABLE_STATES, variable=self.state_var, command=lambda e: self._calculate_tax(), fg_color=BG_INPUT, button_color="#1E293B")
        self.state_menu.grid(row=1, column=1, sticky="ew", padx=20, pady=8)

        # Ex-Showroom Price
        ctk.CTkLabel(in_card, text="Ex-Showroom Price (₹):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=2, column=0, sticky="w", padx=20, pady=8)
        self.ex_entry = ctk.CTkEntry(in_card, height=38, placeholder_text="e.g. 1200000", fg_color=BG_INPUT, border_color="#2D3B55")
        self.ex_entry.insert(0, "1200000")
        self.ex_entry.grid(row=2, column=1, sticky="ew", padx=20, pady=8)
        self.ex_entry.bind("<KeyRelease>", lambda e: self._calculate_tax())

        # Fuel Type
        ctk.CTkLabel(in_card, text="Fuel Type:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=3, column=0, sticky="w", padx=20, pady=8)
        self.fuel_var = ctk.StringVar(value="Petrol")
        self.fuel_menu = ctk.CTkOptionMenu(in_card, values=["Petrol", "Diesel", "CNG", "Electric", "Hybrid"], variable=self.fuel_var, command=lambda e: self._calculate_tax(), fg_color=BG_INPUT, button_color="#1E293B")
        self.fuel_menu.grid(row=3, column=1, sticky="ew", padx=20, pady=8)

        # Engine CC
        ctk.CTkLabel(in_card, text="Engine Capacity (CC):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=4, column=0, sticky="w", padx=20, pady=8)
        self.cc_entry = ctk.CTkEntry(in_card, height=38, placeholder_text="e.g. 1497", fg_color=BG_INPUT, border_color="#2D3B55")
        self.cc_entry.insert(0, "1497")
        self.cc_entry.grid(row=4, column=1, sticky="ew", padx=20, pady=8)
        self.cc_entry.bind("<KeyRelease>", lambda e: self._calculate_tax())

        # Body Type
        ctk.CTkLabel(in_card, text="Body Category:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=5, column=0, sticky="w", padx=20, pady=8)
        self.body_var = ctk.StringVar(value="SUV")
        self.body_menu = ctk.CTkOptionMenu(in_card, values=["Hatchback", "Sedan", "SUV", "Compact SUV", "MUV", "Luxury Sedan", "Luxury SUV"], variable=self.body_var, command=lambda e: self._calculate_tax(), fg_color=BG_INPUT, button_color="#1E293B")
        self.body_menu.grid(row=5, column=1, sticky="ew", padx=20, pady=8)

        # Calculate Button
        calc_btn = ctk.CTkButton(
            in_card,
            text="⚡ RECALCULATE ON-ROAD PRICE",
            font=FONT_BUTTON,
            height=44,
            command=self._calculate_tax,
            fg_color=ACCENT_PRIMARY,
            hover_color="#00B4D8",
            text_color="#0B1020"
        )
        calc_btn.grid(row=6, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 25))

        # RIGHT: Breakdown Card
        self.out_card = ctk.CTkFrame(grid_frame, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        self.out_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=5)
        self.out_card.grid_columnconfigure(0, weight=1)

        # ---------------- DISCLAIMER BOX ----------------
        disc_box = ctk.CTkFrame(self, fg_color="#1E2A44", corner_radius=10, border_width=1, border_color="#2D3B55")
        disc_box.pack(fill="x", padx=30, pady=(20, 30))

        ctk.CTkLabel(
            disc_box,
            text=f"⚠️ Notice: {TAX_DISCLAIMER}",
            font=FONT_SMALL,
            text_color=TEXT_SECONDARY,
            wraplength=880,
            justify="left"
        ).pack(padx=20, pady=12)

        # Initial calculation
        self._calculate_tax()

    def _calculate_tax(self):
        """Recomputes on-road breakdown."""
        for w in self.out_card.winfo_children():
            w.destroy()

        try:
            ex_val = float(self.ex_entry.get().strip() or "0")
            cc_val = float(self.cc_entry.get().strip() or "1200")
            state = self.state_var.get()
            fuel = self.fuel_var.get()
            body = self.body_var.get()

            res = calculate_full_on_road_price(
                ex_showroom=ex_val,
                state=state,
                fuel_type=fuel,
                engine_cc=cc_val,
                body_type=body
            )

            # Header
            ctk.CTkLabel(self.out_card, text=f"📊 Cost Breakdown ({state})", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).pack(anchor="w", padx=20, pady=(20, 10))

            # Breakdown Table
            t_frame = ctk.CTkFrame(self.out_card, fg_color="transparent")
            t_frame.pack(fill="x", padx=20, pady=0)
            t_frame.grid_columnconfigure((0, 1), weight=1)

            gst_info = res.get("gst_details", {})
            self._row(t_frame, 0, "Ex-Showroom Price", format_inr(res["ex_showroom_price"]))
            self._row(t_frame, 1, f"Estimated GST ({gst_info.get('gst_rate_percent', 28):.0f}%)", format_inr(gst_info.get("gst_amount", 0)))
            self._row(t_frame, 2, f"Compensation Cess ({gst_info.get('cess_rate_percent', 0):.0f}%)", format_inr(gst_info.get("cess_amount", 0)))
            self._row(t_frame, 3, "State RTO / Road Registration Tax", format_inr(res["rto_tax"]), color=WARNING)
            self._row(t_frame, 4, "Estimated Comprehensive Insurance", format_inr(res["insurance"]))
            self._row(t_frame, 5, "FASTag & Smart Card Fees", format_inr(res["other_charges"]))

            # Total Banner
            ctk.CTkFrame(self.out_card, height=1, fg_color="#2D3B55").pack(fill="x", padx=20, pady=12)

            hero_box = ctk.CTkFrame(self.out_card, fg_color=BG_INPUT, corner_radius=10)
            hero_box.pack(fill="x", padx=20, pady=(0, 20))

            ctk.CTkLabel(hero_box, text="ESTIMATED ON-ROAD PRICE", font=FONT_SMALL_BOLD, text_color=TEXT_SECONDARY).pack(pady=(12, 2))
            ctk.CTkLabel(hero_box, text=format_inr(res["total_on_road_price"]), font=FONT_BIG_NUMBER, text_color=SUCCESS).pack(pady=(0, 2))
            ctk.CTkLabel(hero_box, text=f"({format_inr(res['total_on_road_price'], in_lakhs_suffix=True)})", font=FONT_BODY_BOLD, text_color=INFO).pack(pady=(0, 12))

        except Exception as e:
            ctk.CTkLabel(self.out_card, text=f"Calculation Error: {e}", font=FONT_SMALL, text_color=DANGER).pack(pady=40)

    def _row(self, parent, row, title, val, color=TEXT_PRIMARY):
        ctk.CTkLabel(parent, text=title, font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=row, column=0, sticky="w", pady=4)
        ctk.CTkLabel(parent, text=val, font=FONT_BODY_BOLD, text_color=color).grid(row=row, column=1, sticky="e", pady=4)
