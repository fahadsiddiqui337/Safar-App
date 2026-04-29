# ============================================================
# SAFAR APP - FLASK REST API
# React Native app yahan se ML predictions leta hai
# ============================================================

from flask import Flask, request, jsonify
import pandas as pd
import numpy as np
import joblib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.model1_price_forecast import load_and_prepare, predict_next_price
from models.model2_spending_clusters import load_user_features, analyze_single_user
from models.model3_budget_forecast import predict_next_month
from data.generate_data import generate_petrol_prices

app = Flask(__name__)

# Load models once at startup
print("Loading ML models...")
price_bundle   = joblib.load('models/price_forecaster.pkl')
cluster_bundle = joblib.load('models/user_clusters.pkl')
budget_bundle  = joblib.load('models/budget_forecaster.pkl')
print("All models loaded!")

# ── HEALTH CHECK ─────────────────────────────────────────────
@app.route('/', methods=['GET'])
def health():
    return jsonify({
        'status': 'Safar AI API chal raha hai!',
        'models': ['price_forecaster', 'user_clusters', 'budget_forecaster'],
        'endpoints': [
            '/api/price/current',
            '/api/price/predict',
            '/api/user/classify',
            '/api/user/budget-forecast',
            '/api/tips/personalized',
        ]
    })


# ── ENDPOINT 1: Current Petrol Prices ────────────────────────
@app.route('/api/price/current', methods=['GET'])
def current_prices():
    """
    GET /api/price/current
    Returns today's petrol prices for all cities
    """
    from data.constants_api import CITIES
    return jsonify({
        'success': True,
        'data': {
            city: {
                'price': info['price'],
                'change': info['change'],
                'direction': info['dir'],
            }
            for city, info in CITIES.items()
        }
    })


# ── ENDPOINT 2: Price Prediction ─────────────────────────────
@app.route('/api/price/predict', methods=['GET'])
def predict_price():
    """
    GET /api/price/predict?days=7&city=karachi
    Predict petrol price N days from now
    """
    days = int(request.args.get('days', 7))
    days = max(1, min(30, days))  # Clamp 1–30

    try:
        result = predict_next_price(days_ahead=days)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ── ENDPOINT 3: Classify User ─────────────────────────────────
@app.route('/api/user/classify', methods=['POST'])
def classify_user():
    """
    POST /api/user/classify
    Body: { total_spent, avg_per_entry, total_km, n_entries, commute_km }
    Returns: spending cluster + recommendations
    """
    body = request.json or {}

    features = {
        'total_spent':     body.get('total_spent', 5000),
        'avg_per_entry':   body.get('avg_per_entry', 1000),
        'std_per_entry':   body.get('std_per_entry', 200),
        'total_litres':    body.get('total_litres', 20),
        'total_km':        body.get('total_km', 300),
        'avg_cost_per_km': body.get('avg_cost_per_km', 20),
        'n_entries':       body.get('n_entries', 10),
        'commute_km':      body.get('commute_km', 20),
        'monthly_consistency': body.get('monthly_consistency', 500),
    }

    model  = cluster_bundle['model']
    scaler = cluster_bundle['scaler']
    labels = cluster_bundle['cluster_labels']
    feat_names = cluster_bundle['features']

    X = pd.DataFrame([features])[feat_names]
    X_scaled = scaler.transform(X)
    cluster = model.predict(X_scaled)[0]
    name, msg = labels[cluster]

    return jsonify({
        'success': True,
        'data': {
            'cluster_id':   int(cluster),
            'cluster_name': name,
            'message':      msg,
            'saving_potential_pct': 22 if 'Heavy' in name else 15 if 'Average' in name else 8,
        }
    })


# ── ENDPOINT 4: Budget Forecast ───────────────────────────────
@app.route('/api/user/budget-forecast', methods=['POST'])
def budget_forecast():
    """
    POST /api/user/budget-forecast
    Body: { prev_month_spend, prev2_month_spend, prev3_month_spend,
            avg_price, price_change, n_entries, commute_km,
            month, vehicle, city }
    Returns: predicted next month spend + savings
    """
    body = request.json or {}

    try:
        result = predict_next_month(body)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ── ENDPOINT 5: Personalized Tips ────────────────────────────
@app.route('/api/tips/personalized', methods=['POST'])
def personalized_tips():
    """
    POST /api/tips/personalized
    Body: { city, vehicle, monthly_spend, entries_this_month,
            most_common_day, avg_per_entry }
    Returns: top 3 personalized tips for this user
    """
    body = request.json or {}

    city            = body.get('city', 'karachi')
    vehicle         = body.get('vehicle', 'bike')
    monthly_spend   = body.get('monthly_spend', 5000)
    entries         = body.get('entries_this_month', 8)
    common_day      = body.get('most_common_day', 'Friday')
    avg_entry       = body.get('avg_per_entry', 700)

    tips = []

    # Rule 1: Too many small entries
    if entries > 12 and avg_entry < 800:
        tips.append({
            'priority': 1,
            'tip': 'Hafte mein ek baar bharwao',
            'reason': f'Aap {entries} baar petrol dal rahe ho — bahut zyada. Ek baar mein zyada dalo.',
            'saving': round(monthly_spend * 0.08),
        })

    # Rule 2: Refueling on Friday
    if common_day in ['Friday', 'Thursday']:
        tips.append({
            'priority': 1,
            'tip': 'Mangal ya Budhwaar ko bharwao',
            'reason': 'Aap Juma ke qareeb bharwate ho — OGRA Juma ko price badhata hai!',
            'saving': round(monthly_spend * 0.05),
        })

    # Rule 3: Car in big city = traffic loss
    if vehicle == 'car' and city in ['karachi', 'lahore']:
        tips.append({
            'priority': 2,
            'tip': 'Subah 7:30 se pehle ya sham 7 ke baad niklein',
            'reason': f'{city.title()} ka traffic 22% zyada petrol khata hai. Time change karo!',
            'saving': round(monthly_spend * 0.15),
        })

    # Rule 4: High spender
    if monthly_spend > 8000:
        tips.append({
            'priority': 1,
            'tip': 'Carpool shuru karo — Rs 2,000+ bachao',
            'reason': 'Aapka kharcha bohat zyada hai. Office ka koi colleague saath ho to fuel split karo.',
            'saving': round(monthly_spend * 0.40),
        })

    # Rule 5: Generic
    tips.append({
        'priority': 3,
        'tip': 'Tyre pressure check karo',
        'reason': 'Kam hawa mein 10-15% zyada petrol khata hai. Free check at any station!',
        'saving': round(monthly_spend * 0.12),
    })

    # Sort by priority and saving
    tips = sorted(tips, key=lambda t: (-t['priority'], -t['saving']))[:3]
    total_saving = sum(t['saving'] for t in tips)

    return jsonify({
        'success': True,
        'data': {
            'tips': tips,
            'total_potential_saving': total_saving,
            'message': f'In 3 tips se Rs {total_saving:,}/maah bacha sakte hain!',
        }
    })


# ── ENDPOINT 6: Monthly Summary Analytics ─────────────────────
@app.route('/api/analytics/summary', methods=['POST'])
def monthly_summary():
    """
    POST /api/analytics/summary
    Body: { entries: [{amount, litres, km, date, vehicle}] }
    Returns: full analytics breakdown
    """
    body    = request.json or {}
    entries = body.get('entries', [])

    if not entries:
        return jsonify({'success': True, 'data': {'message': 'Koi entry nahi hai abhi.'}})

    df = pd.DataFrame(entries)
    df['date'] = pd.to_datetime(df['date'])
    df['day_of_week'] = df['date'].dt.day_name()

    total_spend  = df['amount'].sum()
    total_km     = df.get('km', pd.Series([0])).sum()
    total_litres = df.get('litres', pd.Series([0])).sum()
    avg_cost_km  = round(total_spend / total_km, 2) if total_km > 0 else 0
    saving_pot   = round(total_spend * 0.22)

    # Best day analysis
    dow_spend = df.groupby('day_of_week')['amount'].mean()
    best_day  = dow_spend.idxmin() if not dow_spend.empty else 'Tuesday'
    worst_day = dow_spend.idxmax() if not dow_spend.empty else 'Friday'

    return jsonify({
        'success': True,
        'data': {
            'total_spend':      round(total_spend),
            'total_km':         round(total_km),
            'total_litres':     round(total_litres, 1),
            'avg_cost_per_km':  avg_cost_km,
            'saving_potential': saving_pot,
            'best_refuel_day':  best_day,
            'worst_spend_day':  worst_day,
            'n_entries':        len(df),
        }
    })


if __name__ == '__main__':
    print("\nSafar AI API starting...")
    print("Endpoints:")
    print("  GET  /api/price/current")
    print("  GET  /api/price/predict?days=7")
    print("  POST /api/user/classify")
    print("  POST /api/user/budget-forecast")
    print("  POST /api/tips/personalized")
    print("  POST /api/analytics/summary")
    print("\nRunning on http://localhost:5000\n")
    app.run(debug=True, port=5000)
