"""
=============================================================================
CAR AI — Car Valuation & Price Prediction Input View
Module: pages/prediction.py
=============================================================================
Redesigned input view organized into distinct visual cards:
- CAR DETAILS
- USAGE
- CONDITION & SAFETY
- LOCATION & FINANCIAL BENCHMARK
Includes cascading brand/model selector, auto-suggestions, and SQLite history logging.
=============================================================================
"""

import customtkinter as ctk
from tkinter import messagebox
from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD, BG_INPUT,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SUCCESS, WARNING, DANGER,
    FONT_PAGE_TITLE, FONT_SECTION_TITLE, FONT_CARD_TITLE,
    FONT_BODY, FONT_BODY_BOLD, FONT_SMALL, FONT_BUTTON
)
from data_generator import BRAND_MODEL_CATALOG, STATES, VARIANTS, SERVICE_HISTORIES, ACCIDENT_HISTORIES, SUNROOFS
from config.india_tax_config import AVAILABLE_STATES, DEFAULT_STATE, format_inr
from preprocessing import CURRENT_VALUATION_YEAR
from prediction import predict_car_valuation
from database.database import save_prediction
from auth.auth_manager import AuthManager


class PredictionPage(ctk.CTkScrollableFrame):
    """
    Card-based Valuation Inputs Screen.
    """

    def __init__(self, master, on_prediction_complete):
        super().__init__(master, fg_color=BG_DARK)
        self.on_prediction_complete = on_prediction_complete

        self._build_ui()

    def _build_ui(self):
        """Builds all card sections."""
        self.grid_columnconfigure(0, weight=1)

        # ---------------- PAGE HEADER ----------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 15))

        title_lbl = ctk.CTkLabel(
            header_frame,
            text="Predict Your Car's Value",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        title_lbl.pack(fill="x")

        subtitle_lbl = ctk.CTkLabel(
            header_frame,
            text="Get an AI-powered estimated market price in seconds based on Indian automobile dynamics.",
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            anchor="w"
        )
        subtitle_lbl.pack(fill="x", pady=(2, 0))

        # ---------------- CARDS CONTAINER (2x2 Grid) ----------------
        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(fill="x", padx=30, pady=0)
        grid_frame.grid_columnconfigure((0, 1), weight=1, uniform="grid")

        # CARD 1: CAR DETAILS
        self._build_car_details_card(grid_frame, row=0, col=0)

        # CARD 2: USAGE & PERFORMANCE
        self._build_usage_card(grid_frame, row=0, col=1)

        # CARD 3: CONDITION & SAFETY
        self._build_condition_card(grid_frame, row=1, col=0)

        # CARD 4: LOCATION & FINANCIAL
        self._build_location_finance_card(grid_frame, row=1, col=1)

        # ---------------- ACTION BAR ----------------
        action_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        action_card.pack(fill="x", padx=30, pady=(20, 30))
        action_card.grid_columnconfigure(0, weight=3)
        action_card.grid_columnconfigure((1, 2), weight=1)

        self.predict_btn = ctk.CTkButton(
            action_card,
            text="⚡ PREDICT CAR PRICE",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            height=50,
            command=self._handle_prediction,
            fg_color=ACCENT_PRIMARY,
            hover_color="#00B4D8",
            text_color="#0B1020"
        )
        self.predict_btn.grid(row=0, column=0, sticky="ew", padx=(20, 10), pady=18)

        sample_btn = ctk.CTkButton(
            action_card,
            text="🎲 Auto Fill Sample",
            font=FONT_BUTTON,
            height=50,
            command=self._load_sample_car,
            fg_color="#1E2A44",
            hover_color="#2D3B55",
            text_color=TEXT_PRIMARY
        )
        sample_btn.grid(row=0, column=1, sticky="ew", padx=10, pady=18)

        reset_btn = ctk.CTkButton(
            action_card,
            text="🔄 Reset",
            font=FONT_BUTTON,
            height=50,
            command=self._reset_form,
            fg_color="#1E293B",
            hover_color="#334155",
            text_color=TEXT_SECONDARY
        )
        reset_btn.grid(row=0, column=2, sticky="ew", padx=(10, 20), pady=18)

    # -------------------------------------------------------------------------
    # CARD BUILDERS
    # -------------------------------------------------------------------------
    def _build_car_details_card(self, parent, row, col):
        """Card 1: Brand, Model, Variant, Year, CC, Fuel, Transmission, Body."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
        card.grid_columnconfigure(1, weight=1)

        # Title
        ctk.CTkLabel(card, text="🚗 1. CAR DETAILS", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(18, 12))

        # Brand
        ctk.CTkLabel(card, text="Brand / Make:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=1, column=0, sticky="w", padx=20, pady=6)
        self.brand_var = ctk.StringVar(value="Maruti Suzuki")
        self.brand_menu = ctk.CTkOptionMenu(
            card,
            values=list(BRAND_MODEL_CATALOG.keys()),
            variable=self.brand_var,
            command=self._on_brand_change,
            fg_color=BG_INPUT,
            button_color="#1E293B"
        )
        self.brand_menu.grid(row=1, column=1, sticky="ew", padx=20, pady=6)

        # Model
        ctk.CTkLabel(card, text="Model:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=2, column=0, sticky="w", padx=20, pady=6)
        self.model_var = ctk.StringVar(value="Swift")
        self.model_menu = ctk.CTkOptionMenu(
            card,
            values=list(BRAND_MODEL_CATALOG["Maruti Suzuki"].keys()),
            variable=self.model_var,
            command=self._on_model_change,
            fg_color=BG_INPUT,
            button_color="#1E293B"
        )
        self.model_menu.grid(row=2, column=1, sticky="ew", padx=20, pady=6)

        # Manufacturing Year
        ctk.CTkLabel(card, text="Manufacturing Year:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=3, column=0, sticky="w", padx=20, pady=6)
        years = [str(y) for y in range(CURRENT_VALUATION_YEAR, 2008, -1)]
        self.year_var = ctk.StringVar(value="2022")
        self.year_menu = ctk.CTkOptionMenu(card, values=years, variable=self.year_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.year_menu.grid(row=3, column=1, sticky="ew", padx=20, pady=6)

        # Variant
        ctk.CTkLabel(card, text="Variant Trim:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=4, column=0, sticky="w", padx=20, pady=6)
        self.variant_var = ctk.StringVar(value="Top")
        self.variant_menu = ctk.CTkOptionMenu(card, values=VARIANTS, variable=self.variant_var, command=self._auto_estimate_ex_showroom, fg_color=BG_INPUT, button_color="#1E293B")
        self.variant_menu.grid(row=4, column=1, sticky="ew", padx=20, pady=6)

        # Fuel Type
        ctk.CTkLabel(card, text="Fuel Type:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=5, column=0, sticky="w", padx=20, pady=6)
        self.fuel_var = ctk.StringVar(value="Petrol")
        self.fuel_menu = ctk.CTkOptionMenu(card, values=["Petrol", "Diesel", "CNG", "Electric", "Hybrid"], variable=self.fuel_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.fuel_menu.grid(row=5, column=1, sticky="ew", padx=20, pady=6)

        # Transmission
        ctk.CTkLabel(card, text="Transmission:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=6, column=0, sticky="w", padx=20, pady=6)
        self.trans_var = ctk.StringVar(value="Manual")
        self.trans_menu = ctk.CTkOptionMenu(card, values=["Manual", "Automatic"], variable=self.trans_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.trans_menu.grid(row=6, column=1, sticky="ew", padx=20, pady=6)

        # Body Type
        ctk.CTkLabel(card, text="Body Type:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=7, column=0, sticky="w", padx=20, pady=(6, 18))
        self.body_var = ctk.StringVar(value="Hatchback")
        self.body_menu = ctk.CTkOptionMenu(
            card,
            values=["Hatchback", "Sedan", "SUV", "Compact SUV", "MUV", "Luxury Sedan", "Luxury SUV"],
            variable=self.body_var,
            fg_color=BG_INPUT,
            button_color="#1E293B"
        )
        self.body_menu.grid(row=7, column=1, sticky="ew", padx=20, pady=(6, 18))

    def _build_usage_card(self, parent, row, col):
        """Card 2: Kilometers, Mileage, BHP, Engine CC, Owners, Seating."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
        card.grid_columnconfigure(1, weight=1)

        # Title
        ctk.CTkLabel(card, text="⚙️ 2. USAGE & SPECS", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(18, 12))

        # Kilometers Driven
        ctk.CTkLabel(card, text="Kilometers Driven:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=1, column=0, sticky="w", padx=20, pady=6)
        self.km_entry = ctk.CTkEntry(card, height=36, placeholder_text="e.g. 28000", fg_color=BG_INPUT, border_color="#2D3B55")
        self.km_entry.insert(0, "28000")
        self.km_entry.grid(row=1, column=1, sticky="ew", padx=20, pady=6)

        # Mileage kmpl
        ctk.CTkLabel(card, text="Mileage (kmpl):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=2, column=0, sticky="w", padx=20, pady=6)
        self.mileage_entry = ctk.CTkEntry(card, height=36, placeholder_text="e.g. 22.4", fg_color=BG_INPUT, border_color="#2D3B55")
        self.mileage_entry.insert(0, "22.4")
        self.mileage_entry.grid(row=2, column=1, sticky="ew", padx=20, pady=6)

        # Engine CC
        ctk.CTkLabel(card, text="Engine Capacity (CC):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=3, column=0, sticky="w", padx=20, pady=6)
        self.engine_entry = ctk.CTkEntry(card, height=36, placeholder_text="e.g. 1197", fg_color=BG_INPUT, border_color="#2D3B55")
        self.engine_entry.insert(0, "1197")
        self.engine_entry.grid(row=3, column=1, sticky="ew", padx=20, pady=6)

        # Power BHP
        ctk.CTkLabel(card, text="Max Power (BHP):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=4, column=0, sticky="w", padx=20, pady=6)
        self.bhp_entry = ctk.CTkEntry(card, height=36, placeholder_text="e.g. 88.5", fg_color=BG_INPUT, border_color="#2D3B55")
        self.bhp_entry.insert(0, "88.5")
        self.bhp_entry.grid(row=4, column=1, sticky="ew", padx=20, pady=6)

        # Number of Owners
        ctk.CTkLabel(card, text="Previous Owners:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=5, column=0, sticky="w", padx=20, pady=6)
        self.owners_var = ctk.StringVar(value="1")
        self.owners_menu = ctk.CTkOptionMenu(card, values=["1", "2", "3", "4"], variable=self.owners_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.owners_menu.grid(row=5, column=1, sticky="ew", padx=20, pady=6)

        # Seating Capacity
        ctk.CTkLabel(card, text="Seating Capacity:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=6, column=0, sticky="w", padx=20, pady=(6, 18))
        self.seats_var = ctk.StringVar(value="5")
        self.seats_menu = ctk.CTkOptionMenu(card, values=["4", "5", "6", "7", "8"], variable=self.seats_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.seats_menu.grid(row=6, column=1, sticky="ew", padx=20, pady=(6, 18))

    def _build_condition_card(self, parent, row, col):
        """Card 3: Service History, Accident History, Safety Rating, Airbags, Sunroof."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
        card.grid_columnconfigure(1, weight=1)

        # Title
        ctk.CTkLabel(card, text="🛡️ 3. CONDITION & SAFETY", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(18, 12))

        # Service History
        ctk.CTkLabel(card, text="Service History:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=1, column=0, sticky="w", padx=20, pady=6)
        self.service_var = ctk.StringVar(value="Authorized Dealer")
        self.service_menu = ctk.CTkOptionMenu(card, values=SERVICE_HISTORIES, variable=self.service_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.service_menu.grid(row=1, column=1, sticky="ew", padx=20, pady=6)

        # Accident History
        ctk.CTkLabel(card, text="Accident History:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=2, column=0, sticky="w", padx=20, pady=6)
        self.accident_var = ctk.StringVar(value="None")
        self.accident_menu = ctk.CTkOptionMenu(card, values=ACCIDENT_HISTORIES, variable=self.accident_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.accident_menu.grid(row=2, column=1, sticky="ew", padx=20, pady=6)

        # Safety Rating
        ctk.CTkLabel(card, text="NCAP Safety Rating:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=3, column=0, sticky="w", padx=20, pady=6)
        self.safety_var = ctk.StringVar(value="4")
        self.safety_menu = ctk.CTkOptionMenu(card, values=["1", "2", "3", "4", "5"], variable=self.safety_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.safety_menu.grid(row=3, column=1, sticky="ew", padx=20, pady=6)

        # Airbags
        ctk.CTkLabel(card, text="Airbags Count:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=4, column=0, sticky="w", padx=20, pady=6)
        self.airbags_var = ctk.StringVar(value="6")
        self.airbags_menu = ctk.CTkOptionMenu(card, values=["2", "4", "6", "7", "8", "10"], variable=self.airbags_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.airbags_menu.grid(row=4, column=1, sticky="ew", padx=20, pady=6)

        # Sunroof
        ctk.CTkLabel(card, text="Sunroof Type:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=5, column=0, sticky="w", padx=20, pady=(6, 18))
        self.sunroof_var = ctk.StringVar(value="None")
        self.sunroof_menu = ctk.CTkOptionMenu(card, values=SUNROOFS, variable=self.sunroof_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.sunroof_menu.grid(row=5, column=1, sticky="ew", padx=20, pady=(6, 18))

    def _build_location_finance_card(self, parent, row, col):
        """Card 4: State, Ex-Showroom with Auto-Estimate, Optional Asking Price."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
        card.grid_columnconfigure(1, weight=1)

        # Title
        ctk.CTkLabel(card, text="📍 4. LOCATION & FINANCIALS", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(18, 12))

        # State
        ctk.CTkLabel(card, text="Registration State:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=1, column=0, sticky="w", padx=20, pady=6)
        self.state_var = ctk.StringVar(value="Delhi")
        self.state_menu = ctk.CTkOptionMenu(card, values=AVAILABLE_STATES, variable=self.state_var, fg_color=BG_INPUT, button_color="#1E293B")
        self.state_menu.grid(row=1, column=1, sticky="ew", padx=20, pady=6)

        # Ex-Showroom Price + Auto Button
        ctk.CTkLabel(card, text="Original Ex-Showroom (₹):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=2, column=0, sticky="w", padx=20, pady=6)

        ex_box = ctk.CTkFrame(card, fg_color="transparent")
        ex_box.grid(row=2, column=1, sticky="ew", padx=20, pady=6)
        ex_box.grid_columnconfigure(0, weight=1)

        self.ex_showroom_entry = ctk.CTkEntry(ex_box, height=36, placeholder_text="e.g. 850000", fg_color=BG_INPUT, border_color="#2D3B55")
        self.ex_showroom_entry.insert(0, "850000")
        self.ex_showroom_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        auto_btn = ctk.CTkButton(
            ex_box,
            text="⚡ Auto",
            width=60,
            height=36,
            command=self._auto_estimate_ex_showroom,
            fg_color="#1E2A44",
            hover_color="#2D3B55",
            text_color=ACCENT_PRIMARY
        )
        auto_btn.grid(row=0, column=1)

        # Optional Seller Asking Price
        ctk.CTkLabel(card, text="Seller Asking Price (₹):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=3, column=0, sticky="w", padx=20, pady=6)
        self.asking_entry = ctk.CTkEntry(card, height=36, placeholder_text="e.g. 620000 (Optional for Deal Score)", fg_color=BG_INPUT, border_color="#2D3B55")
        self.asking_entry.grid(row=3, column=1, sticky="ew", padx=20, pady=6)

        # Info tip
        ctk.CTkLabel(
            card,
            text="💡 Tip: Entering the seller asking price enables the AI Deal Rating.",
            font=FONT_SMALL,
            text_color=TEXT_MUTED,
            anchor="w"
        ).grid(row=4, column=0, columnspan=2, sticky="w", padx=20, pady=(6, 18))

    # -------------------------------------------------------------------------
    # DYNAMIC LOGIC & AUTO-FILL
    # -------------------------------------------------------------------------
    def _on_brand_change(self, selected_brand: str):
        """Updates model dropdown and specs."""
        if selected_brand in BRAND_MODEL_CATALOG:
            models = list(BRAND_MODEL_CATALOG[selected_brand].keys())
            self.model_menu.configure(values=models)
            self.model_var.set(models[0])
            self._on_model_change(models[0])

    def _on_model_change(self, selected_model: str):
        """Autofills typical specs."""
        brand = self.brand_var.get()
        if brand in BRAND_MODEL_CATALOG and selected_model in BRAND_MODEL_CATALOG[brand]:
            info = BRAND_MODEL_CATALOG[brand][selected_model]
            self.body_var.set(info["body"])
            self.seats_var.set(str(info["seats"]))
            self.fuel_menu.configure(values=info["fuels"])
            self.fuel_var.set(info["fuels"][0])

            self.engine_entry.delete(0, "end")
            self.engine_entry.insert(0, str(info["cc"][0]))

            self.bhp_entry.delete(0, "end")
            self.bhp_entry.insert(0, str(info["bhp"][0]))

            self.mileage_entry.delete(0, "end")
            self.mileage_entry.insert(0, str(info["kmpl"][0]))

            self.safety_var.set(str(info["safety"][0]))
            self._auto_estimate_ex_showroom()

    def _auto_estimate_ex_showroom(self, *args):
        """Computes ex-showroom price from model specs."""
        brand = self.brand_var.get()
        model = self.model_var.get()
        variant = self.variant_var.get()

        if brand in BRAND_MODEL_CATALOG and model in BRAND_MODEL_CATALOG[brand]:
            info = BRAND_MODEL_CATALOG[brand][model]
            base_p = info["base_lakhs"] * 100000
            top_p = info["top_lakhs"] * 100000
            mult = {"Base": 0.0, "Mid": 0.35, "Top": 0.75, "Luxury": 1.0}.get(variant, 0.5)
            est_p = int(round(base_p + (top_p - base_p) * mult, -3))

            self.ex_showroom_entry.delete(0, "end")
            self.ex_showroom_entry.insert(0, str(est_p))

    def _load_sample_car(self):
        """Auto fills a sample realistic car."""
        self.brand_var.set("Hyundai")
        self._on_brand_change("Hyundai")
        self.model_var.set("Creta")
        self._on_model_change("Creta")
        self.year_var.set("2022")
        self.km_entry.delete(0, "end")
        self.km_entry.insert(0, "32000")
        self.asking_entry.delete(0, "end")
        self.asking_entry.insert(0, "980000")
        self.variant_var.set("Top")
        self.safety_var.set("4")
        self.airbags_var.set("6")
        self.sunroof_var.set("Panoramic")
        self._auto_estimate_ex_showroom()

    def _reset_form(self):
        """Resets fields."""
        self.brand_var.set("Maruti Suzuki")
        self._on_brand_change("Maruti Suzuki")
        self.year_var.set("2022")
        self.km_entry.delete(0, "end")
        self.km_entry.insert(0, "28000")
        self.asking_entry.delete(0, "end")

    def _handle_prediction(self):
        """Validates inputs, predicts price, logs to SQLite and transitions to results."""
        try:
            year = int(self.year_var.get())
            if year < 2000 or year > CURRENT_VALUATION_YEAR:
                messagebox.showerror("Invalid Year", f"Year must be between 2000 and {CURRENT_VALUATION_YEAR}.")
                return

            try:
                engine_cc = float(self.engine_entry.get().strip())
                if engine_cc < 0 or engine_cc > 8000:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid numeric Engine CC.")
                return

            try:
                bhp = float(self.bhp_entry.get().strip())
                if bhp < 10 or bhp > 1200:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid numeric BHP power.")
                return

            try:
                mileage = float(self.mileage_entry.get().strip())
                if mileage < 0 or mileage > 45:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid numeric Mileage (kmpl).")
                return

            try:
                km = float(self.km_entry.get().strip())
                if km < 0 or km > 900000:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid non-negative Kilometers Driven.")
                return

            try:
                ex_showroom = float(self.ex_showroom_entry.get().strip())
                if ex_showroom < 50000:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid Ex-Showroom Price in ₹.")
                return

            asking_price = None
            asking_str = self.asking_entry.get().strip()
            if asking_str:
                try:
                    asking_price = float(asking_str)
                except ValueError:
                    pass

            car_dict = {
                "Brand": self.brand_var.get(),
                "Model": self.model_var.get(),
                "Year": year,
                "Variant": self.variant_var.get(),
                "Fuel_Type": self.fuel_var.get(),
                "Transmission": self.trans_var.get(),
                "Engine_CC": engine_cc,
                "Power_BHP": bhp,
                "Mileage_kmpl": mileage,
                "Body_Type": self.body_var.get(),
                "Seating_Capacity": int(self.seats_var.get()),
                "Kilometers_Driven": km,
                "Owners": int(self.owners_var.get()),
                "Service_History": self.service_var.get(),
                "Accident_History": self.accident_var.get(),
                "Safety_Rating": int(self.safety_var.get()),
                "Airbags": int(self.airbags_var.get()),
                "Sunroof": self.sunroof_var.get(),
                "State": self.state_var.get(),
                "Ex_Showroom_Price": ex_showroom
            }

            # 1. Run Machine Learning Inference
            res = predict_car_valuation(car_dict, asking_price=asking_price)
            res["raw_car_data"] = car_dict

            # 2. Persist to SQLite prediction_history
            user_id = AuthManager.get_user_id()
            save_prediction(
                user_id=user_id,
                brand=car_dict["Brand"],
                model=car_dict["Model"],
                year=car_dict["Year"],
                predicted_price=res["predicted_used_price"],
                on_road_price=res["on_road_breakdown"]["total_on_road_price"],
                depreciation_pct=res["depreciation_pct"],
                state=car_dict["State"],
                fuel_type=car_dict["Fuel_Type"],
                km_driven=car_dict["Kilometers_Driven"],
                specs_dict=car_dict
            )

            # 3. Transition to Results View
            self.on_prediction_complete(res)

        except Exception as e:
            messagebox.showerror("Valuation Error", f"Failed to predict valuation: {e}")
