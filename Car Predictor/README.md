# CAR AI — Smart. Fast. Indian.
## AI-Powered Automobile Valuation & Ownership Platform

[![Python Version](https://img.shields.io/badge/Python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue.svg)](https://www.python.org/)
[![UI Framework](https://img.shields.io/badge/UI-CustomTkinter%206.0-blueviolet.svg)](https://github.com/TomSchimansky/CustomTkinter)
[![Machine Learning](https://img.shields.io/badge/ML-Scikit--Learn-orange.svg)](https://scikit-learn.org/)
[![Database](https://img.shields.io/badge/Database-SQLite3%20(users.db)-green.svg)](https://sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)

**CAR AI** is a commercial-grade, high-performance desktop application for **Indian Used Car Price Valuation, Ownership Cost Prediction, and Auto Loan Financial Planning**. Built with **Python, Scikit-learn, CustomTkinter, SQLite, Pandas, NumPy, Matplotlib, and Seaborn**, it provides a multi-page dashboard with secure authentication and real-time machine learning predictions.

---

## 🚀 Application Flow & Architecture

```text
                  ┌────────────────────────┐
                  │     Splash Screen      │ (2.5s Animated Startup)
                  └───────────┬────────────┘
                              │
                  ┌───────────▼────────────┐
                  │   Authentication Hub   │ (Login / Register / Password Reset)
                  └───────────┬────────────┘
                              │
┌─────────────────────────────▼─────────────────────────────────────────────┐
│ CAR AI — Master Desktop Shell                               👤 Prashant   │
├─────────────────┬─────────────────────────────────────────────────────────┤
│                 │                                                         │
│ 🏠 Dashboard    │  1. 🏠 Home Dashboard (KPI Cards & Quick Actions)       │
│ 🚗 Predict      │  2. 🚗 Predict Price (Multi-Card Input & Auto-Fill)     │
│ 📑 Results      │  3. 📑 Valuation Results (Price Range, On-Road & AI)    │
│ 📊 Analytics    │  4. 📊 Market Analytics (8 Dark Matplotlib Charts)      │
│ ⚖️ Compare      │  5. ⚖️ Compare 2 Cars (AI Value-for-Money Verdict)      │
│ 🏛️ Tax Engine   │  6. 🏛️ On-Road Tax Calculator (11+ States RTO & GST)    │
│ 💰 EMI Loan     │  7. 💰 EMI Calculator (Amortization Schedule & Chart)   │
│ 📜 History      │  8. 📜 My Predictions (Searchable SQLite History)       │
│ 👤 Profile      │  9. 👤 My Profile (Account Editor & Security Status)    │
│ ⚙️ Settings     │ 10. ⚙️ Settings (Theme, Formatting, Database Mgmt)      │
│                 │                                                         │
│ 🚪 Logout       │                                                         │
└─────────────────┴─────────────────────────────────────────────────────────┘
```

---

## 📁 Project Directory Structure

```text
Indian_Car_Price_Predictor/
│
├── main.py                     # Master Application Controller & Navigation Manager
│
├── auth/                       # Authentication & Session Module
│   ├── auth_manager.py         # Global session state & user context
│   ├── login_page.py           # Modern Login Screen with password toggle & validation
│   ├── register_page.py        # User Registration with strength validation
│   └── forgot_password.py      # Self-service Password Reset workflow
│
├── database/                   # SQLite Persistence Module
│   └── database.py             # Users & Prediction History tables with salted PBKDF2 hashing
│
├── config/                     # Configuration & Tokens
│   ├── theme.py                # Color palette, font tokens, style constants
│   └── india_tax_config.py     # 11+ Indian State RTO, GST, and Insurance engines
│
├── pages/                      # Application View Pages
│   ├── splash_screen.py        # Animated CAR AI startup presentation
│   ├── dashboard.py            # KPI cards (Total Predictions, Avg Price, Compared, Saved)
│   ├── prediction.py           # Multi-card car valuation input form
│   ├── results.py              # Dedicated results dashboard with price confidence bar
│   ├── analytics.py            # 8 Interactive Matplotlib/Seaborn analytics charts
│   ├── compare.py              # 2-Car side-by-side evaluator with dynamic AI Verdict
│   ├── tax_calculator.py       # Standalone 11+ state on-road price calculator
│   ├── emi_calculator.py       # Auto loan financing calculator with chart & amortization
│   ├── history.py              # Searchable prediction history with filter and delete
│   ├── profile.py              # User profile & statistics editor
│   └── settings.py             # Theme, currency format, clear history, About dialog
│
├── ml/                         # Machine Learning Modules
│   ├── preprocessing.py        # Scikit-learn ColumnTransformer & custom FeatureEngineer
│   ├── train_model.py          # Model training & 4-model benchmarking pipeline
│   ├── prediction.py           # Preserved valuation inference engine
│   └── data_generator.py       # Realistic Indian automobile dataset generator
│
├── data/
│   └── indian_cars.csv         # Realistic Indian car dataset (2,600 rows)
│
├── models/
│   ├── best_model.pkl          # Trained Gradient Boosting Regressor (R² = 0.9671)
│   ├── full_pipeline.pkl       # Full end-to-end inference pipeline
│   ├── preprocessing.pkl       # Fitted Preprocessor & Feature Engineer
│   └── model_metadata.json     # Performance metrics and feature importances
│
├── charts/                     # Pre-exported diagnostic charts
├── users.db                    # SQLite Database (Users & Prediction History)
├── requirements.txt            # Python dependencies
└── README.md                   # Full documentation & guide
```

---

## 🎨 Premium Dark Theme Palette

Designed to look like a modern fintech / automobile software platform:

| Element | Color Hex | Preview |
| :--- | :---: | :---: |
| **Main Background** | `#0B1020` | Dark Navy |
| **Sidebar / Secondary** | `#111827` | Deep Slate |
| **Card Panels** | `#172033` | Midnight Blue |
| **Card Hover** | `#1E2A44` | Elevated Blue |
| **Primary Accent** | `#00D4FF` | Electric Cyan |
| **Secondary Accent** | `#7C3AED` | Royal Purple |
| **Success** | `#22C55E` | Emerald Green |
| **Warning** | `#F59E0B` | Amber Orange |
| **Danger** | `#EF4444` | Rose Red |
| **Text Primary** | `#FFFFFF` | Crisp White |
| **Text Secondary** | `#94A3B8` | Slate Muted |

---

## 🔒 Authentication & SQLite Database

The application manages local data securely via `users.db`:

### 1. `users` Table
- `id` (Primary Key Auto-Increment)
- `full_name`, `username` (Unique), `email` (Unique)
- `password_hash`, `salt` (Salted PBKDF2 HMAC-SHA256 with 100,000 iterations)
- `created_at`, `last_login`

### 2. `prediction_history` Table
- `id`, `user_id` (Foreign Key)
- `brand`, `model`, `year`, `predicted_price`, `on_road_price`, `depreciation_pct`
- `state`, `fuel_type`, `km_driven`, `prediction_date`, `specs_json`

> **Default Demo Login:**
> - **Username:** `prashant`
> - **Password:** `Demo@1234`

---

## 🔬 Machine Learning Benchmarking Results

The training pipeline evaluated 4 regression algorithms on hold-out validation data:

| Algorithm | R² Score | Mean Absolute Error (MAE) | Root Mean Squared Error (RMSE) | 5-Fold CV Mean R² |
| :--- | :---: | :---: | :---: | :---: |
| **Gradient Boosting Regressor** ⭐ | **0.9671** | **₹ 41,603** | **₹ 1,10,025** | **0.9612** |
| **Extra Trees Regressor** | 0.9575 | ₹ 50,934 | ₹ 1,24,990 | 0.9518 |
| **Random Forest Regressor** | 0.9496 | ₹ 57,230 | ₹ 1,36,157 | 0.9442 |
| **Linear Regression** | 0.7421 | ₹ 1,61,864 | ₹ 3,07,900 | 0.7380 |

---

## ⚡ Installation & Execution

### 1. Install Required Packages
```bash
pip install -r requirements.txt
```

### 2. Run the Desktop Application
```bash
python main.py
```

---

## 📄 License
This project is open-source under the [MIT License](LICENSE).
