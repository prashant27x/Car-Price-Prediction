"""
=============================================================================
CAR AI — Premium Theme, Design Tokens & Typography
Module: config/theme.py
=============================================================================
Defines application-wide color palette, fonts, spacing, and styling constants.
=============================================================================
"""

# -----------------------------------------------------------------------------
# COLOR PALETTE (Dark Fintech / Modern Automobile Aesthetic)
# -----------------------------------------------------------------------------
BG_DARK = "#0B1020"            # Main application background
BG_SECONDARY = "#111827"       # Secondary container / sidebar background
BG_CARD = "#172033"            # Card panels
BG_CARD_HOVER = "#1E2A44"      # Hover state for interactive cards
BG_INPUT = "#0F172A"           # Input entry background
BORDER_COLOR = "#1E293B"       # Subtle border
BORDER_FOCUS = "#00D4FF"       # Focused border accent

# Accents & Status
ACCENT_PRIMARY = "#00D4FF"     # Electric Cyan (Primary CTA / active indicator)
ACCENT_SECONDARY = "#7C3AED"   # Deep Purple (Secondary accent)
ACCENT_GRADIENT_START = "#00D4FF"
ACCENT_GRADIENT_END = "#7C3AED"

SUCCESS = "#22C55E"            # Emerald Green
WARNING = "#F59E0B"            # Amber Orange
DANGER = "#EF4444"             # Rose Red
INFO = "#38BDF8"               # Sky Blue

# Typography Colors
TEXT_PRIMARY = "#FFFFFF"       # Bright White for Headings & Main Text
TEXT_SECONDARY = "#94A3B8"     # Slate Gray for subtitles & labels
TEXT_MUTED = "#64748B"         # Muted gray for captions & timestamps
TEXT_DISABLED = "#475569"

# -----------------------------------------------------------------------------
# TYPOGRAPHY (Segoe UI with modern scaling)
# -----------------------------------------------------------------------------
FONT_FAMILY = "Segoe UI"

FONT_SPLASH_TITLE = (FONT_FAMILY, 42, "bold")
FONT_PAGE_TITLE = (FONT_FAMILY, 28, "bold")
FONT_SECTION_TITLE = (FONT_FAMILY, 20, "bold")
FONT_CARD_TITLE = (FONT_FAMILY, 16, "bold")
FONT_BODY = (FONT_FAMILY, 14, "normal")
FONT_BODY_BOLD = (FONT_FAMILY, 14, "bold")
FONT_SMALL = (FONT_FAMILY, 12, "normal")
FONT_SMALL_BOLD = (FONT_FAMILY, 12, "bold")
FONT_BUTTON = (FONT_FAMILY, 14, "bold")
FONT_BIG_NUMBER = (FONT_FAMILY, 32, "bold")
FONT_STAT_NUMBER = (FONT_FAMILY, 26, "bold")

# -----------------------------------------------------------------------------
# BRANDING CONSTANTS
# -----------------------------------------------------------------------------
APP_NAME = "CAR AI"
APP_TAGLINE = "Smart. Fast. Indian."
APP_SUBTITLE = "AI-Powered Indian Car Valuation & Ownership Engine"
APP_FOOTER = "CAR AI — AI-Powered Indian Car Valuation"
APP_VERSION = "v3.0 Pro"
