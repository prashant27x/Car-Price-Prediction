"""
=============================================================================
CAR AI — 2-Car Side-by-Side Comparator & AI Verdict View
Module: pages/compare.py
=============================================================================
Features:
- Two-column side-by-side vehicle configuration (Car A vs Car B)
- Live ML valuation of both vehicles
- Metric-by-metric breakdown
- Dynamic AI Value Verdict explaining which vehicle provides superior ROI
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
    FONT_BIG_NUMBER, FONT_STAT_NUMBER, FONT_BODY, FONT_BODY_BOLD,
    FONT_SMALL, FONT_BUTTON
)
from data_generator import BRAND_MODEL_CATALOG
from config.india_tax_config import format_inr
from preprocessing import CURRENT_VALUATION_YEAR
from prediction import predict_car_valuation


class ComparePage(ctk.CTkScrollableFrame):
    """
    Two-Car Evaluator & Recommendation View.
    """

    def __init__(self, master):
        super().__init__(master, fg_color=BG_DARK)
        self._build_ui()

    def _build_ui(self):
        """Constructs two-column layout."""
        self.grid_columnconfigure(0, weight=1)

        # ---------------- HEADER ----------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 15))

        ctk.CTkLabel(
            header_frame,
            text="⚖️ Compare Two Cars Side-by-Side",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            header_frame,
            text="Evaluate specifications, market valuations, depreciation rates, and get an AI Value Verdict.",
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(2, 0))

        # ---------------- 2-COLUMN COMPARISON CARDS ----------------
        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(fill="x", padx=30, pady=0)
        grid_frame.grid_columnconfigure((0, 1), weight=1, uniform="cmp")

        self.car_a_inputs = self._build_car_column(grid_frame, col=0, label="🚗 CAR A", default_brand="Maruti Suzuki", default_model="Swift", default_year="2022")
        self.car_b_inputs = self._build_car_column(grid_frame, col=1, label="🚙 CAR B", default_brand="Hyundai", default_model="i20", default_year="2022")

        # ---------------- ACTION BAR ----------------
        action_bar = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        action_bar.pack(fill="x", padx=30, pady=(20, 15))
        action_bar.grid_columnconfigure(0, weight=1)

        cmp_btn = ctk.CTkButton(
            action_bar,
            text="⚡ EVALUATE & RUN AI VERDICT",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            height=48,
            command=self._execute_comparison,
            fg_color=ACCENT_PRIMARY,
            hover_color="#00B4D8",
            text_color="#0B1020"
        )
        cmp_btn.pack(fill="x", padx=25, pady=18)

        # ---------------- AI VERDICT HERO BANNER ----------------
        self.verdict_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color="#1E293B")
        self.verdict_card.pack(fill="x", padx=30, pady=(0, 30))
        self.verdict_card.grid_columnconfigure(0, weight=1)

        self.verdict_title = ctk.CTkLabel(
            self.verdict_card,
            text="AI VALUE VERDICT",
            font=FONT_CARD_TITLE,
            text_color=ACCENT_PRIMARY
        )
        self.verdict_title.pack(pady=(20, 4))

        self.verdict_text = ctk.CTkLabel(
            self.verdict_card,
            text="Select specifications for Car A and Car B above and click 'EVALUATE & RUN AI VERDICT'.",
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            justify="center",
            wraplength=780
        )
        self.verdict_text.pack(padx=25, pady=(0, 20))

    def _build_car_column(self, parent, col, label: str, default_brand: str, default_model: str, default_year: str) -> dict:
        """Helper to build single car input column."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        card.grid(row=0, column=col, sticky="nsew", padx=8, pady=5)
        card.grid_columnconfigure(1, weight=1)

        inputs = {}

        # Title
        ctk.CTkLabel(card, text=label, font=FONT_SECTION_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(18, 12))

        # Brand
        ctk.CTkLabel(card, text="Brand:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=1, column=0, sticky="w", padx=20, pady=5)
        brand_var = ctk.StringVar(value=default_brand)
        brand_menu = ctk.CTkOptionMenu(card, values=list(BRAND_MODEL_CATALOG.keys()), variable=brand_var, fg_color=BG_INPUT, button_color="#1E293B")
        brand_menu.grid(row=1, column=1, sticky="ew", padx=20, pady=5)
        inputs["brand_var"] = brand_var

        # Model
        ctk.CTkLabel(card, text="Model:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=2, column=0, sticky="w", padx=20, pady=5)
        model_var = ctk.StringVar(value=default_model)
        model_menu = ctk.CTkOptionMenu(card, values=list(BRAND_MODEL_CATALOG.get(default_brand, {}).keys()), variable=model_var, fg_color=BG_INPUT, button_color="#1E293B")
        model_menu.grid(row=2, column=1, sticky="ew", padx=20, pady=5)
        inputs["model_var"] = model_var

        def on_brand_change(choice):
            if choice in BRAND_MODEL_CATALOG:
                m_list = list(BRAND_MODEL_CATALOG[choice].keys())
                model_menu.configure(values=m_list)
                model_var.set(m_list[0])
        brand_menu.configure(command=on_brand_change)

        # Year
        ctk.CTkLabel(card, text="Year:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=3, column=0, sticky="w", padx=20, pady=5)
        year_var = ctk.StringVar(value=default_year)
        years = [str(y) for y in range(CURRENT_VALUATION_YEAR, 2008, -1)]
        year_menu = ctk.CTkOptionMenu(card, values=years, variable=year_var, fg_color=BG_INPUT, button_color="#1E293B")
        year_menu.grid(row=3, column=1, sticky="ew", padx=20, pady=5)
        inputs["year_var"] = year_var

        # Kilometers
        ctk.CTkLabel(card, text="Kilometers:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=4, column=0, sticky="w", padx=20, pady=5)
        km_entry = ctk.CTkEntry(card, height=34, fg_color=BG_INPUT, border_color="#2D3B55")
        km_entry.insert(0, "30000")
        km_entry.grid(row=4, column=1, sticky="ew", padx=20, pady=5)
        inputs["km_entry"] = km_entry

        # Fuel
        ctk.CTkLabel(card, text="Fuel Type:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=5, column=0, sticky="w", padx=20, pady=5)
        fuel_var = ctk.StringVar(value="Petrol")
        fuel_menu = ctk.CTkOptionMenu(card, values=["Petrol", "Diesel", "CNG", "Electric", "Hybrid"], variable=fuel_var, fg_color=BG_INPUT, button_color="#1E293B")
        fuel_menu.grid(row=5, column=1, sticky="ew", padx=20, pady=5)
        inputs["fuel_var"] = fuel_var

        # Transmission
        ctk.CTkLabel(card, text="Transmission:", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=6, column=0, sticky="w", padx=20, pady=5)
        trans_var = ctk.StringVar(value="Manual")
        trans_menu = ctk.CTkOptionMenu(card, values=["Manual", "Automatic"], variable=trans_var, fg_color=BG_INPUT, button_color="#1E293B")
        trans_menu.grid(row=6, column=1, sticky="ew", padx=20, pady=5)
        inputs["trans_var"] = trans_var

        # Ex-Showroom Price
        ctk.CTkLabel(card, text="Ex-Showroom (₹):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=7, column=0, sticky="w", padx=20, pady=5)
        ex_entry = ctk.CTkEntry(card, height=34, fg_color=BG_INPUT, border_color="#2D3B55")
        ex_entry.insert(0, "850000")
        ex_entry.grid(row=7, column=1, sticky="ew", padx=20, pady=5)
        inputs["ex_entry"] = ex_entry

        # Sub-result card
        sub_card = ctk.CTkFrame(card, fg_color=BG_INPUT, corner_radius=10)
        sub_card.grid(row=8, column=0, columnspan=2, sticky="ew", padx=15, pady=(15, 18))
        inputs["sub_card"] = sub_card

        ctk.CTkLabel(sub_card, text="Awaiting Valuation...", font=FONT_SMALL, text_color=TEXT_MUTED).pack(pady=15)
        return inputs

    def _execute_comparison(self):
        """Runs valuation on Car A and Car B and outputs comparative breakdown & verdict."""
        try:
            # Build Car A dict
            b_a = self.car_a_inputs["brand_var"].get()
            m_a = self.car_a_inputs["model_var"].get()
            info_a = BRAND_MODEL_CATALOG.get(b_a, {}).get(m_a, {"cc": (1197, 1197), "bhp": (88, 88), "kmpl": (20, 20), "body": "Hatchback", "safety": (3, 3), "seats": 5})
            car_a = {
                "Brand": b_a,
                "Model": m_a,
                "Year": int(self.car_a_inputs["year_var"].get()),
                "Kilometers_Driven": float(self.car_a_inputs["km_entry"].get()),
                "Fuel_Type": self.car_a_inputs["fuel_var"].get(),
                "Transmission": self.car_a_inputs["trans_var"].get(),
                "Ex_Showroom_Price": float(self.car_a_inputs["ex_entry"].get()),
                "Engine_CC": info_a["cc"][0],
                "Power_BHP": info_a["bhp"][0],
                "Mileage_kmpl": info_a["kmpl"][0],
                "Body_Type": info_a["body"],
                "Safety_Rating": info_a["safety"][0],
                "Seating_Capacity": info_a["seats"],
                "Airbags": 4,
                "Sunroof": "None",
                "Service_History": "Authorized Dealer",
                "Accident_History": "None",
                "Variant": "Top",
                "Owners": 1,
                "State": "Delhi"
            }

            # Build Car B dict
            b_b = self.car_b_inputs["brand_var"].get()
            m_b = self.car_b_inputs["model_var"].get()
            info_b = BRAND_MODEL_CATALOG.get(b_b, {}).get(m_b, {"cc": (1197, 1197), "bhp": (88, 88), "kmpl": (20, 20), "body": "Hatchback", "safety": (3, 3), "seats": 5})
            car_b = {
                "Brand": b_b,
                "Model": m_b,
                "Year": int(self.car_b_inputs["year_var"].get()),
                "Kilometers_Driven": float(self.car_b_inputs["km_entry"].get()),
                "Fuel_Type": self.car_b_inputs["fuel_var"].get(),
                "Transmission": self.car_b_inputs["trans_var"].get(),
                "Ex_Showroom_Price": float(self.car_b_inputs["ex_entry"].get()),
                "Engine_CC": info_b["cc"][0],
                "Power_BHP": info_b["bhp"][0],
                "Mileage_kmpl": info_b["kmpl"][0],
                "Body_Type": info_b["body"],
                "Safety_Rating": info_b["safety"][0],
                "Seating_Capacity": info_b["seats"],
                "Airbags": 4,
                "Sunroof": "None",
                "Service_History": "Authorized Dealer",
                "Accident_History": "None",
                "Variant": "Top",
                "Owners": 1,
                "State": "Delhi"
            }

            res_a = predict_car_valuation(car_a)
            res_b = predict_car_valuation(car_b)

            # Render Sub Card A
            for w in self.car_a_inputs["sub_card"].winfo_children():
                w.destroy()
            ctk.CTkLabel(self.car_a_inputs["sub_card"], text=f"Estimated Fair Value: {format_inr(res_a['predicted_used_price'])}", font=FONT_CARD_TITLE, text_color=SUCCESS).pack(pady=(10, 2))
            ctk.CTkLabel(self.car_a_inputs["sub_card"], text=f"Retained Equity: {res_a['residual_pct']}% | Deprec: {res_a['depreciation_pct']}%", font=FONT_SMALL, text_color=TEXT_PRIMARY).pack(pady=2)
            ctk.CTkLabel(self.car_a_inputs["sub_card"], text=f"New On-Road Benchmark: {format_inr(res_a['on_road_breakdown']['total_on_road_price'])}", font=FONT_SMALL, text_color=INFO).pack(pady=(2, 10))

            # Render Sub Card B
            for w in self.car_b_inputs["sub_card"].winfo_children():
                w.destroy()
            ctk.CTkLabel(self.car_b_inputs["sub_card"], text=f"Estimated Fair Value: {format_inr(res_b['predicted_used_price'])}", font=FONT_CARD_TITLE, text_color=SUCCESS).pack(pady=(10, 2))
            ctk.CTkLabel(self.car_b_inputs["sub_card"], text=f"Retained Equity: {res_b['residual_pct']}% | Deprec: {res_b['depreciation_pct']}%", font=FONT_SMALL, text_color=TEXT_PRIMARY).pack(pady=2)
            ctk.CTkLabel(self.car_b_inputs["sub_card"], text=f"New On-Road Benchmark: {format_inr(res_b['on_road_breakdown']['total_on_road_price'])}", font=FONT_SMALL, text_color=INFO).pack(pady=(2, 10))

            # Verdict Logic
            p_diff = abs(res_a["predicted_used_price"] - res_b["predicted_used_price"])
            p_diff_str = format_inr(p_diff)

            if res_a["predicted_used_price"] < res_b["predicted_used_price"] and res_a["residual_pct"] >= res_b["residual_pct"] - 3:
                self.verdict_title.configure(text="🏆 CAR A IS THE BETTER VALUE", text_color=SUCCESS)
                self.verdict_text.configure(
                    text=f"Car A ({car_a['Brand']} {car_a['Model']}) is approximately {p_diff_str} more affordable while providing solid market equity retention ({res_a['residual_pct']}%) and comparable utility."
                )
            elif res_b["predicted_used_price"] < res_a["predicted_used_price"] and res_b["residual_pct"] >= res_a["residual_pct"] - 3:
                self.verdict_title.configure(text="🏆 CAR B IS THE BETTER VALUE", text_color=SUCCESS)
                self.verdict_text.configure(
                    text=f"Car B ({car_b['Brand']} {car_b['Model']}) is approximately {p_diff_str} more affordable while providing solid market equity retention ({res_b['residual_pct']}%) and comparable utility."
                )
            elif res_a["residual_pct"] > res_b["residual_pct"]:
                self.verdict_title.configure(text="🏆 CAR A HOLDS SUPERIOR RESALE VALUE", text_color=ACCENT_PRIMARY)
                self.verdict_text.configure(
                    text=f"Car A retains {res_a['residual_pct']}% of its original value vs {res_b['residual_pct']}% for Car B, delivering better long-term equity preservation."
                )
            else:
                self.verdict_title.configure(text="🏆 CAR B HOLDS SUPERIOR RESALE VALUE", text_color=ACCENT_PRIMARY)
                self.verdict_text.configure(
                    text=f"Car B retains {res_b['residual_pct']}% of its original value vs {res_a['residual_pct']}% for Car A, delivering better long-term equity preservation."
                )

        except Exception as e:
            messagebox.showerror("Comparison Error", f"Failed to compare vehicles: {e}")
