# ============================================================
# SAFAR APP - MODEL 1: PETROL PRICE FORECASTING
# Predict karo: agla petrol price kitna hoga?
# Algorithm: Linear Regression + Feature Engineering
# ============================================================

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
import joblib
import warnings
warnings.filterwarnings('ignore')


def load_and_prepare(path='data/petrol_prices.csv'):
    df = pd.read_csv(path, parse_dates=['date'])
    df = df.sort_values('date').reset_index(drop=True)

    # ── FEATURE ENGINEERING ──────────────────────────────────
    # Lag features — what was price N days ago
    for lag in [1, 7, 14, 30]:
        df[f'price_lag_{lag}'] = df['price_per_litre'].shift(lag)

    # Rolling stats — trend info
    for window in [7, 14, 30]:
        df[f'price_roll_mean_{window}'] = df['price_per_litre'].shift(1).rolling(window).mean()
        df[f'price_roll_std_{window}']  = df['price_per_litre'].shift(1).rolling(window).std()

    # Time features
    df['day_num']    = (df['date'] - df['date'].min()).dt.days
    df['month_sin']  = np.sin(2 * np.pi * df['month'] / 12)
    df['month_cos']  = np.cos(2 * np.pi * df['month'] / 12)
    df['is_friday']  = (df['date'].dt.dayofweek == 4).astype(int)
    df['quarter']    = df['date'].dt.quarter

    # Price change indicators
    df['price_change_7d']  = df['price_per_litre'].shift(1) - df['price_per_litre'].shift(7)
    df['price_change_14d'] = df['price_per_litre'].shift(1) - df['price_per_litre'].shift(14)

    df = df.dropna().reset_index(drop=True)
    return df


def train_and_evaluate(df):
    FEATURES = [
        'price_lag_1', 'price_lag_7', 'price_lag_14', 'price_lag_30',
        'price_roll_mean_7', 'price_roll_mean_14', 'price_roll_mean_30',
        'price_roll_std_7', 'price_roll_std_14',
        'price_change_7d', 'price_change_14d',
        'day_num', 'month_sin', 'month_cos', 'is_friday', 'quarter',
    ]
    TARGET = 'price_per_litre'

    X = df[FEATURES]
    y = df[TARGET]

    # 80/20 time-based split (important for time series!)
    split = int(len(df) * 0.8)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc  = scaler.transform(X_test)

    # ── TRAIN 3 MODELS ───────────────────────────────────────
    models = {
        'Linear Regression':    LinearRegression(),
        'Random Forest':        RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42),
        'Gradient Boosting':    GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, random_state=42),
    }

    results = {}
    best_model = None
    best_score = float('inf')

    print("=" * 55)
    print("  SAFAR AI — PETROL PRICE FORECASTING")
    print("=" * 55)

    for name, model in models.items():
        if name == 'Linear Regression':
            model.fit(X_train_sc, y_train)
            preds = model.predict(X_test_sc)
        else:
            model.fit(X_train, y_train)
            preds = model.predict(X_test)

        mae   = mean_absolute_error(y_test, preds)
        rmse  = np.sqrt(mean_squared_error(y_test, preds))
        r2    = r2_score(y_test, preds)

        results[name] = {'mae': mae, 'rmse': rmse, 'r2': r2, 'model': model, 'preds': preds}

        print(f"\n  {name}")
        print(f"    MAE  (Avg Error):  Rs {mae:.2f}/litre")
        print(f"    RMSE:              Rs {rmse:.2f}")
        print(f"    R²  (Accuracy):   {r2:.4f} ({r2*100:.1f}%)")

        if mae < best_score:
            best_score = mae
            best_model = name

    print(f"\n  Best Model: {best_model} (MAE = Rs {results[best_model]['mae']:.2f})")
    print("=" * 55)

    # Save best model
    best = results[best_model]['model']
    joblib.dump({'model': best, 'scaler': scaler, 'features': FEATURES, 'name': best_model},
                'models/price_forecaster.pkl')
    print("  Model saved: models/price_forecaster.pkl")

    return results, df, FEATURES, split


def predict_next_price(days_ahead=7):
    """Predict petrol price N days from now"""
    bundle = joblib.load('models/price_forecaster.pkl')
    model  = bundle['model']
    name   = bundle['name']

    # Load latest data
    df = load_and_prepare()
    last_row = df.iloc[[-1]][bundle['features']]

    # Update day_num for future date
    last_row = last_row.copy()
    last_row['day_num'] += days_ahead

    if name == 'Linear Regression':
        scaler = bundle['scaler']
        pred = model.predict(scaler.transform(last_row))[0]
    else:
        pred = model.predict(last_row)[0]

    current = df['price_per_litre'].iloc[-1]
    diff    = pred - current
    direction = 'barhe ga ↑' if diff > 0 else 'gire ga ↓'

    return {
        'current_price':     round(current, 2),
        'predicted_price':   round(pred, 2),
        'change':            round(diff, 2),
        'direction':         direction,
        'days_ahead':        days_ahead,
        'recommendation':    'Aaj bharwao — price barhe ga!' if diff > 2
                             else 'Wait karo — price gir sakta hai.' if diff < -2
                             else 'Price stable hai, koi jaldi nahi.',
    }


if __name__ == '__main__':
    df = load_and_prepare()
    print(f"\nData loaded: {len(df)} rows")

    results, df, features, split = train_and_evaluate(df)

    # Predict next Friday
    print("\n--- Agla Price Prediction ---")
    pred = predict_next_price(days_ahead=7)
    print(f"  Aaj ka price:      Rs {pred['current_price']}/L")
    print(f"  7 din baad:        Rs {pred['predicted_price']}/L")
    print(f"  Change:            Rs {pred['change']:+.2f} ({pred['direction']})")
    print(f"  AI Recommendation: {pred['recommendation']}")
