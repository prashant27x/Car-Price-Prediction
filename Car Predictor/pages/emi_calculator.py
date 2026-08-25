"""
=============================================================================
CAR AI — Auto Loan & EMI Financing Calculator View
Module: pages/emi_calculator.py
=============================================================================
Interactive auto loan calculator with:
- Monthly EMI calculation
- Principal vs Interest breakdown
- Embedded Matplotlib donut / breakdown chart
- Full Year-by-Year Amortization Schedule
=============================================================================
"""

import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from config.theme import (
    BG_DARK, BG_SECONDARY, BG_CARD, BG_INPUT,
    ACCENT_PRIMARY, ACCENT_SECONDARY,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SUCCESS, WARNING, DANGER, INFO,
    FONT_PAGE_TITLE, FONT_SECTION_TITLE, FONT_CARD_TITLE,
    FONT_BIG_NUMBER, FONT_BODY, FONT_BODY_BOLD,
    FONT_SMALL, FONT_BUTTON
)
from emi_calculator import calculate_car_loan_emi
from config.india_tax_config import format_inr
from analytics import set_plot_theme


class EMICalculatorPage(ctk.CTkScrollableFrame):
    """
    Auto Loan EMI & Amortization View.
    """

    def __init__(self, master):
        super().__init__(master, fg_color=BG_DARK)
        self.active_canvas = None
        self._build_ui()

    def _build_ui(self):
        """Builds financing inputs and results layout."""
        self.grid_columnconfigure(0, weight=1)

        # ---------------- HEADER ----------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 15))

        ctk.CTkLabel(
            header_frame,
            text="💰 Auto Loan & EMI Calculator",
            font=FONT_PAGE_TITLE,
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            header_frame,
            text="Plan your vehicle purchase financing with monthly installment and interest amortization forecasts.",
            font=FONT_BODY,
            text_color=TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", pady=(2, 0))

        # ---------------- 2-COLUMN LAYOUT (Inputs vs Summary) ----------------
        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(fill="x", padx=30, pady=0)
        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)

        # LEFT: Inputs Card
        in_card = ctk.CTkFrame(grid_frame, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        in_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=5)
        in_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(in_card, text="💳 Financing Parameters", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 15))

        # Vehicle Price / Loan Amount
        ctk.CTkLabel(in_card, text="Car Price / Principal (₹):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=1, column=0, sticky="w", padx=20, pady=8)
        self.p_entry = ctk.CTkEntry(in_card, height=38, placeholder_text="e.g. 750000", fg_color=BG_INPUT, border_color="#2D3B55")
        self.p_entry.insert(0, "750000")
        self.p_entry.grid(row=1, column=1, sticky="ew", padx=20, pady=8)
        self.p_entry.bind("<KeyRelease>", lambda e: self._recalculate())

        # Down Payment
        ctk.CTkLabel(in_card, text="Down Payment (₹):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=2, column=0, sticky="w", padx=20, pady=8)
        self.dp_entry = ctk.CTkEntry(in_card, height=38, placeholder_text="e.g. 150000", fg_color=BG_INPUT, border_color="#2D3B55")
        self.dp_entry.insert(0, "150000")
        self.dp_entry.grid(row=2, column=1, sticky="ew", padx=20, pady=8)
        self.dp_entry.bind("<KeyRelease>", lambda e: self._recalculate())

        # Interest Rate
        ctk.CTkLabel(in_card, text="Annual Interest Rate (%):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=3, column=0, sticky="w", padx=20, pady=8)
        self.rate_entry = ctk.CTkEntry(in_card, height=38, placeholder_text="e.g. 9.5", fg_color=BG_INPUT, border_color="#2D3B55")
        self.rate_entry.insert(0, "9.5")
        self.rate_entry.grid(row=3, column=1, sticky="ew", padx=20, pady=8)
        self.rate_entry.bind("<KeyRelease>", lambda e: self._recalculate())

        # Tenure
        ctk.CTkLabel(in_card, text="Loan Tenure (Years):", font=FONT_BODY, text_color=TEXT_SECONDARY).grid(row=4, column=0, sticky="w", padx=20, pady=8)
        self.tenure_var = ctk.StringVar(value="5 Years (60 Months)")
        tenures = [
            "1 Year (12 Months)",
            "2 Years (24 Months)",
            "3 Years (36 Months)",
            "4 Years (48 Months)",
            "5 Years (60 Months)",
            "7 Years (84 Months)"
        ]
        self.tenure_menu = ctk.CTkOptionMenu(in_card, values=tenures, variable=self.tenure_var, command=lambda e: self._recalculate(), fg_color=BG_INPUT, button_color="#1E293B")
        self.tenure_menu.grid(row=4, column=1, sticky="ew", padx=20, pady=8)

        # Recalculate CTA
        calc_btn = ctk.CTkButton(
            in_card,
            text="⚡ RECALCULATE MONTHLY EMI",
            font=FONT_BUTTON,
            height=44,
            command=self._recalculate,
            fg_color=ACCENT_PRIMARY,
            hover_color="#00B4D8",
            text_color="#0B1020"
        )
        calc_btn.grid(row=5, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 25))

        # RIGHT: Results Card & Chart
        self.out_card = ctk.CTkFrame(grid_frame, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        self.out_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=5)
        self.out_card.grid_columnconfigure(0, weight=1)

        # ---------------- AMORTIZATION TABLE SECTION ----------------
        self.sched_card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color="#1E293B")
        self.sched_card.pack(fill="x", padx=30, pady=(20, 30))
        self.sched_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.sched_card, text="📅 Year-by-Year Loan Repayment Schedule", font=FONT_CARD_TITLE, text_color=ACCENT_PRIMARY).pack(anchor="w", padx=20, pady=(18, 10))

        self.sched_table = ctk.CTkFrame(self.sched_card, fg_color="transparent")
        self.sched_table.pack(fill="x", padx=20, pady=(0, 20))
        self.sched_table.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Initial calculation
        self._recalculate()

    def _recalculate(self):
        """Performs EMI calculation and updates UI and chart."""
        for w in self.out_card.winfo_children():
            w.destroy()
        for w in self.sched_table.winfo_children():
            w.destroy()

        try:
            p_val = float(self.p_entry.get().strip() or "0")
            dp_val = float(self.dp_entry.get().strip() or "0")
            r_val = float(self.rate_entry.get().strip() or "0")

            t_str = self.tenure_var.get()
            months = 60
            for part in t_str.split():
                if "(" in part:
                    months = int(part.replace("(", ""))

            emi_res = calculate_car_loan_emi(
                principal=p_val,
                annual_interest_rate=r_val,
                tenure_months=months,
                down_payment=dp_val
            )

            # Hero EMI Box
            hero_box = ctk.CTkFrame(self.out_card, fg_color=BG_INPUT, corner_radius=10)
            hero_box.pack(fill="x", padx=20, pady=(20, 12))

            ctk.CTkLabel(hero_box, text="ESTIMATED MONTHLY PAYMENT", font=FONT_SMALL_BOLD, text_color=TEXT_SECONDARY).pack(pady=(12, 2))
            ctk.CTkLabel(hero_box, text=f"{emi_res['formatted']['monthly_emi']} / month", font=FONT_BIG_NUMBER, text_color=SUCCESS).pack(pady=(0, 12))

            # 3 KPI Stats
            kpi_grid = ctk.CTkFrame(self.out_card, fg_color="transparent")
            kpi_grid.pack(fill="x", padx=20, pady=5)
            kpi_grid.grid_columnconfigure((0, 1, 2), weight=1)

            ctk.CTkLabel(kpi_grid, text="Net Loan Amount", font=FONT_SMALL, text_color=TEXT_SECONDARY).grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(kpi_grid, text=emi_res["formatted"]["loan_amount"], font=FONT_BODY_BOLD, text_color=TEXT_PRIMARY).grid(row=1, column=0, sticky="w")

            ctk.CTkLabel(kpi_grid, text="Total Interest", font=FONT_SMALL, text_color=TEXT_SECONDARY).grid(row=0, column=1, sticky="w")
            ctk.CTkLabel(kpi_grid, text=emi_res["formatted"]["total_interest"], font=FONT_BODY_BOLD, text_color=WARNING).grid(row=1, column=1, sticky="w")

            ctk.CTkLabel(kpi_grid, text="Total Payment", font=FONT_SMALL, text_color=TEXT_SECONDARY).grid(row=0, column=2, sticky="w")
            ctk.CTkLabel(kpi_grid, text=emi_res["formatted"]["total_payment"], font=FONT_BODY_BOLD, text_color=INFO).grid(row=1, column=2, sticky="w")

            # Mini Embedded Breakdown Chart
            chart_fig = self._plot_pie(emi_res["loan_amount"], emi_res["total_interest"])
            canvas = FigureCanvasTkAgg(chart_fig, master=self.out_card)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=15, pady=10)

            # Render Amortization Schedule Table
            ctk.CTkLabel(self.sched_table, text="Year", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=0, sticky="w", pady=4)
            ctk.CTkLabel(self.sched_table, text="Principal Paid", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=1, sticky="w", pady=4)
            ctk.CTkLabel(self.sched_table, text="Interest Paid", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=2, sticky="w", pady=4)
            ctk.CTkLabel(self.sched_table, text="Closing Balance", font=FONT_BODY_BOLD, text_color=ACCENT_PRIMARY).grid(row=0, column=3, sticky="w", pady=4)

            for idx, item in enumerate(emi_res.get("yearly_schedule", []), start=1):
                ctk.CTkLabel(self.sched_table, text=f"Year {item['year']}", font=FONT_SMALL).grid(row=idx, column=0, sticky="w", pady=2)
                ctk.CTkLabel(self.sched_table, text=format_inr(item["principal_paid"]), font=FONT_SMALL_BOLD).grid(row=idx, column=1, sticky="w", pady=2)
                ctk.CTkLabel(self.sched_table, text=format_inr(item["interest_paid"]), font=FONT_SMALL_BOLD, text_color=WARNING).grid(row=idx, column=2, sticky="w", pady=2)
                ctk.CTkLabel(self.sched_table, text=format_inr(item["closing_balance"]), font=FONT_SMALL).grid(row=idx, column=3, sticky="w", pady=2)

        except Exception as e:
            ctk.CTkLabel(self.out_card, text=f"Calculation Error: {e}", font=FONT_SMALL, text_color=DANGER).pack(pady=30)

    def _plot_pie(self, principal: float, interest: float) -> Figure:
        """Draws small donut chart of Principal vs Interest."""
        fig = Figure(figsize=(5, 2.2), dpi=90)
        ax = fig.add_subplot(111)

        if principal + interest <= 0:
            principal = 1.0

        labels = ["Principal Loan", "Interest Outflow"]
        sizes = [principal, interest]
        colors = ["#00D4FF", "#F59E0B"]

        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=labels,
            autopct="%1.1f%%",
            startangle=90,
            colors=colors,
            textprops=dict(color="#FFFFFF", fontsize=9, fontweight="bold"),
            wedgeprops=dict(width=0.45, edgecolor="#172033")
        )
        for at in autotexts:
            at.set_color("#0B1020")

        set_plot_theme(fig, ax, is_dark=True)
        fig.tight_layout()
        return fig
