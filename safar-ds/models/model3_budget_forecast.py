# ============================================================
# SAFAR APP - MODEL 3: MONTHLY BUDGET FORECASTING
# Predict karo: agla maheena kitna kharcha hoga?
# Algorithm: Random Forest Regressor
# ============================================================

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import cross_val_score, KFold
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import warnings
warnings.filterwarnings('ignore')


def build_monthly_features(path='data/user_spending.csv'):
    df = pd.read_csv(path, parse_dates=['date'])

    # Monthly aggregation per user
    monthly = df.groupby(['user_id', 'year', 'month']).agg(
        total_spent     =('amount_rs',    'sum'),
        total_litres    =('litres',       'sum'),
        total_km        =('km_driven',    'sum'),
        avg_price       =('price_per_litre','mean'),
        n_entries       =('amount_rs',    'count'),
        city            =('city',         'first'),
        vehicle         =('vehicle',      'first'),
        commute_km      =('commute_km',   'first'),
    ).reset_index()

    monthly = monthly.sort_values(['user_id','year','month']).reset_index(drop=True)

    # ── LAG FEATURES (previous months) ──────────────────────
    monthly['prev_month_spend']  = monthly.groupby('user_id')['total_spent'].shift(1)
    monthly['prev2_month_spend'] = monthly.groupby('user_id')['total_spent'].shift(2)
    monthly['prev3_month_spend'] = monthly.groupby('user_id')['total_spent'].shift(3)
    monthly['rolling_3m_avg']    = monthly.groupby('user_id')['total_spent'].transform(
        lambda x: x.shift(1).rolling(3, min_periods=1).mean()
    )
    monthly['rolling_3m_std']    = monthly.groupby('user_id')['total_spent'].transform(
        lambda x: x.shift(1).rolling(3, min_periods=1).std()
    ).fillna(0)

    # Price change feature
    monthly['prev_month_price']  = monthly.groupby('user_id')['avg_price'].shift(1)
    monthly['price_change']      = monthly['avg_price'] - monthly['prev_month_price'].fillna(monthly['avg_price'])

    # Seasonality
    monthly['month_sin'] = np.sin(2 * np.pi * monthly['month'] / 12)
    monthly['month_cos'] = np.cos(2 * np.pi * monthly['month'] / 12)

    # Encode categoricals
    monthly['vehicle_code'] = monthly['vehicle'].map(
        {'bike': 0, 'car': 1, 'suv': 2, 'rickshaw': 3, 'van': 4}
    )
    monthly['city_code'] = monthly['city'].map(
        {'karachi': 0, 'lahore': 1, 'islamabad': 2, 'peshawar': 3,
         'quetta': 4, 'multan': 5, 'faisalabad': 6, 'rawalpindi': 7}
    )

    monthly = monthly.dropna(subset=['prev_month_spend']).reset_index(drop=True)
    return monthly


def train_budget_forecaster(monthly):
    FEATURES = [
        'prev_month_spend', 'prev2_month_spend', 'prev3_month_spend',
        'rolling_3m_avg', 'rolling_3m_std',
        'avg_price', 'price_change',
        'n_entries', 'commute_km',
        'month_sin', 'month_cos',
        'vehicle_code', 'city_code',
    ]
    TARGET = 'total_spent'

    X = monthly[FEATURES].fillna(0)
    y = monthly[TARGET]

    # K-Fold cross validation
    kf = KFold(n_splits=5, shuffle=True, random_state=42)

    models = {
        'Ridge Regression':   Ridge(alpha=10.0),
        'Random Forest':      RandomForestRegressor(n_estimators=150, max_depth=10,
                                                     min_samples_leaf=5, random_state=42),
        'Gradient Boosting':  GradientBoostingRegressor(n_estimators=150, learning_rate=0.08,
                                                         max_depth=5, random_state=42),
    }

    print("=" * 55)
    print("  SAFAR AI — MONTHLY BUDGET FORECASTER")
    print("=" * 55)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    best_name, best_mae, best_model = None, float('inf'), None
    results = {}

    for name, model in models.items():
        if name == 'Ridge Regression':
            scores = cross_val_score(model, X_scaled, y, cv=kf,
                                     scoring='neg_mean_absolute_error')
            model.fit(X_scaled, y)
        else:
            scores = cross_val_score(model, X, y, cv=kf,
                                     scoring='neg_mean_absolute_error')
            model.fit(X, y)

        mae = -scores.mean()
        std = scores.std()
        results[name] = {'mae': mae, 'std': std}

        print(f"\n  {name}")
        print(f"    CV MAE: Rs {mae:,.0f} ± Rs {std:,.0f}")
        print(f"    Accuracy within Rs 500: {((abs(-scores) < 500).mean()*100):.0f}%")

        if mae < best_mae:
            best_mae, best_name, best_model = mae, name, model

    print(f"\n  Best: {best_name} (MAE = Rs {best_mae:,.0f}/month)")

    # Feature importance (Random Forest)
    if hasattr(best_model, 'feature_importances_'):
        fi = pd.Series(best_model.feature_importances_, index=FEATURES).sort_values(ascending=False)
        print("\n  Top 5 Features:")
        for feat, imp in fi.head(5).items():
            bar = '█' * int(imp * 40)
            print(f"    {feat:25s} {bar} {imp:.3f}")

    joblib.dump({'model': best_model, 'scaler': scaler, 'features': FEATURES, 'name': best_name},
                'models/budget_forecaster.pkl')

    return best_model, FEATURES, scaler, X, y


def predict_next_month(user_history: dict) -> dict:
    """
    Predict next month's spending for a user.

    user_history = {
        'prev_month_spend': 6500,
        'prev2_month_spend': 5800,
        'prev3_month_spend': 6100,
        'avg_price': 289.29,
        'price_change': 6.40,
        'n_entries': 12,
        'commute_km': 30,
        'month': 5,        # next month number
        'vehicle': 'bike',
        'city': 'karachi',
    }
    """
    bundle = joblib.load('models/budget_forecaster.pkl')
    model, scaler = bundle['model'], bundle['scaler']
    features = bundle['features']
    name = bundle['name']

    rolling_avg = np.mean([
        user_history.get('prev_month_spend', 0),
        user_history.get('prev2_month_spend', 0),
        user_history.get('prev3_month_spend', 0),
    ])

    row = {
        'prev_month_spend':  user_history.get('prev_month_spend', 0),
        'prev2_month_spend': user_history.get('prev2_month_spend', 0),
        'prev3_month_spend': user_history.get('prev3_month_spend', 0),
        'rolling_3m_avg':    rolling_avg,
        'rolling_3m_std':    np.std([
            user_history.get('prev_month_spend', 0),
            user_history.get('prev2_month_spend', 0),
            user_history.get('prev3_month_spend', 0),
        ]),
        'avg_price':    user_history.get('avg_price', 289.29),
        'price_change': user_history.get('price_change', 0),
        'n_entries':    user_history.get('n_entries', 10),
        'commute_km':   user_history.get('commute_km', 20),
        'month_sin':    np.sin(2 * np.pi * user_history.get('month', 5) / 12),
        'month_cos':    np.cos(2 * np.pi * user_history.get('month', 5) / 12),
        'vehicle_code': {'bike':0,'car':1,'suv':2,'rickshaw':3,'van':4}.get(
                         user_history.get('vehicle','bike'), 0),
        'city_code':    {'karachi':0,'lahore':1,'islamabad':2,'peshawar':3,
                         'quetta':4,'multan':5,'faisalabad':6,'rawalpindi':7}.get(
                         user_history.get('city','karachi'), 0),
    }

    X_row = pd.DataFrame([row])[features]

    if name == 'Ridge Regression':
        pred = model.predict(scaler.transform(X_row))[0]
    else:
        pred = model.predict(X_row)[0]

    prev = user_history.get('prev_month_spend', pred)
    diff = pred - prev
    saving = pred * 0.22

    return {
        'predicted_spend':    round(pred),
        'vs_last_month':      round(diff),
        'direction':          'zyada' if diff > 0 else 'kam',
        'saving_potential':   round(saving),
        'recommendation':     (
            f"Is maheene Rs {round(saving):,} bacha sakte hain AI tips follow karke!"
            if saving > 500 else
            "Acha chal raha hai — thodi aur koshish karo."
        ),
    }


if __name__ == '__main__':
    monthly = build_monthly_features()
    print(f"\nMonthly records: {len(monthly):,} | Users: {monthly['user_id'].nunique()}")

    model, features, scaler, X, y = train_budget_forecaster(monthly)

    print("\n--- Sample Prediction ---")
    result = predict_next_month({
        'prev_month_spend': 6500,
        'prev2_month_spend': 5800,
        'prev3_month_spend': 6200,
        'avg_price': 289.29,
        'price_change': 6.40,
        'n_entries': 14,
        'commute_km': 25,
        'month': 5,
        'vehicle': 'car',
        'city': 'karachi',
    })
    print(f"  Agla maheena (May):       Rs {result['predicted_spend']:,}")
    print(f"  Pichle maheene se:        Rs {result['vs_last_month']:+,} ({result['direction']})")
    print(f"  Bachao ka mauka:          Rs {result['saving_potential']:,}")
    print(f"  AI Recommendation:        {result['recommendation']}")
    print("=" * 55)
