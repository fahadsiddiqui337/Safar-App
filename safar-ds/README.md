# Safar App — Data Science & AI/ML Engine 🇵🇰
## Python Backend with 3 Real ML Models

---

## Project Structure

```
safar-ds/
├── requirements.txt              # pip install -r requirements.txt
├── data/
│   ├── generate_data.py          # Data generator (1,187 price days, 300 users)
│   ├── petrol_prices.csv         # OGRA-style petrol prices 2022–2025
│   └── user_spending.csv         # 30,719 user spending records
├── models/
│   ├── model1_price_forecast.py  # ML Model 1: Price Prediction
│   ├── model2_spending_clusters.py # ML Model 2: User Segmentation
│   ├── model3_budget_forecast.py   # ML Model 3: Budget Forecasting
│   ├── price_forecaster.pkl      # Saved model (auto-generated)
│   ├── user_clusters.pkl         # Saved model (auto-generated)
│   └── budget_forecaster.pkl     # Saved model (auto-generated)
├── notebooks/
│   ├── analysis.py               # EDA + 3 visualization charts
│   ├── plot1_price_analysis.png  # Chart: Petrol price history
│   ├── plot2_spending_patterns.png # Chart: User spending
│   └── plot3_ml_insights.png     # Chart: ML model results
└── api/
    └── app.py                    # Flask REST API (6 endpoints)
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate data
python data/generate_data.py

# 3. Train all 3 models
python models/model1_price_forecast.py
python models/model2_spending_clusters.py
python models/model3_budget_forecast.py

# 4. Run EDA & charts
python notebooks/analysis.py

# 5. Start the API
python api/app.py
```

---

## 3 ML Models Explained

### Model 1: Petrol Price Forecaster
- **Problem:** Kab petrol sasta hoga? Kab mehnga?
- **Algorithm:** Linear Regression (best), Random Forest, Gradient Boosting compared
- **Features:** Lag values (1/7/14/30 days), rolling mean/std, day of week, seasonality
- **Result:** **97.2% R²** accuracy — Rs 0.69/litre average error
- **Use in app:** "Agla Juma petrol barhe ga ya gire ga?" alert

### Model 2: User Spending Clusters (K-Means)
- **Problem:** Users ko categories mein divide karo
- **Algorithm:** K-Means Clustering + Isolation Forest (anomaly detection)
- **Features:** Total spend, entries, km, commute distance, monthly consistency
- **Result:** 4 segments — Heavy Spender 🔴, Average 🟡, Smart 🟢, Budget Master 🏆
- **Use in app:** Personalized badge + relevant tips

### Model 3: Monthly Budget Forecaster
- **Problem:** Agla maheena kitna kharcha hoga?
- **Algorithm:** Gradient Boosting (best), Random Forest, Ridge Regression compared
- **Features:** Last 3 months spending, rolling avg, price change, vehicle, city
- **Result:** Rs 3,292 MAE on cross-validation
- **Use in app:** "Is maheene Rs 7,200 ka andaza hai" warning

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/price/current` | All cities' petrol prices |
| GET | `/api/price/predict?days=7` | Predict price in N days |
| POST | `/api/user/classify` | Classify user spending type |
| POST | `/api/user/budget-forecast` | Predict next month's spend |
| POST | `/api/tips/personalized` | Get top 3 custom saving tips |
| POST | `/api/analytics/summary` | Full monthly analytics |

---

## Data Science Concepts Used

| Concept | Where Used |
|---------|-----------|
| Feature Engineering | Lag features, rolling stats, sin/cos encoding |
| Time Series Analysis | Price forecasting with temporal splits |
| K-Means Clustering | User segmentation |
| Anomaly Detection | Isolation Forest for unusual spending |
| Cross Validation | K-Fold for budget model evaluation |
| Ensemble Methods | Random Forest + Gradient Boosting |
| Model Persistence | joblib.dump / joblib.load |
| REST API | Flask serving ML predictions |
| EDA | matplotlib + seaborn visualizations |

---

## Key Findings from Data

- **1,187 days** of petrol price history (2022–2025)
- **Rs 143 → Rs 332** price range (126% increase in 2 years!)
- **Tuesday** is best day to refuel (before Friday OGRA update)
- **Karachi** has highest average spending per user
- **Top 2 features** for budget prediction: 3-month rolling average + entry frequency
- **18% of users** are Heavy Spenders (spending 2x the average)
- **22% savings potential** identified for average user through AI tips

---

🇵🇰 Built for Pakistan. Powered by Data Science.
