# ============================================================
# SAFAR APP - DATA GENERATOR
# Realistic Pakistani petrol prices + user spending data
# ============================================================

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

# ── PETROL PRICE HISTORY (OGRA style — changes every Friday) ─
def generate_petrol_prices(start='2022-01-01', end='2025-04-01'):
    """
    OGRA Pakistan petrol prices — changes every ~2 weeks (Fridays)
    Historical approximate prices in PKR per litre
    """
    dates = pd.date_range(start=start, end=end, freq='D')
    
    # Known historical price levels (approximate)
    price_levels = [
        ('2022-01-01', 144.82),
        ('2022-03-01', 159.86),
        ('2022-06-01', 233.91),
        ('2022-08-01', 227.21),
        ('2022-09-01', 224.03),
        ('2022-11-01', 224.03),
        ('2023-02-01', 272.95),
        ('2023-06-01', 282.24),
        ('2023-08-01', 305.36),
        ('2023-10-01', 331.38),
        ('2024-01-01', 279.75),
        ('2024-04-01', 289.29),
        ('2024-07-01', 265.35),
        ('2024-10-01', 275.44),
        ('2025-01-01', 283.89),
        ('2025-04-01', 289.29),
    ]
    
    # Build daily prices with small noise
    price_dict = {}
    for i, (d, p) in enumerate(price_levels):
        end_d = price_levels[i+1][0] if i+1 < len(price_levels) else end
        rng = pd.date_range(start=d, end=end_d, freq='D')
        for day in rng:
            # Only changes on Friday (like OGRA)
            noise = np.random.normal(0, 0.5)
            price_dict[day] = round(p + noise, 2)
    
    df = pd.DataFrame({
        'date': dates,
        'price_per_litre': [price_dict.get(d, 289.29) for d in dates]
    })
    df['day_of_week'] = df['date'].dt.day_name()
    df['month'] = df['date'].dt.month
    df['year'] = df['date'].dt.year
    df['week'] = df['date'].dt.isocalendar().week
    df['is_friday'] = (df['date'].dt.dayofweek == 4).astype(int)
    
    return df


# ── USER SPENDING DATA ───────────────────────────────────────
def generate_user_data(n_users=500, days=365):
    """
    Simulate 500 Pakistani users with realistic spending patterns
    """
    cities = {
        'karachi':   {'base_spend': 1800, 'traffic_factor': 1.3, 'population_weight': 0.35},
        'lahore':    {'base_spend': 1600, 'traffic_factor': 1.2, 'population_weight': 0.25},
        'islamabad': {'base_spend': 1400, 'traffic_factor': 1.0, 'population_weight': 0.10},
        'peshawar':  {'base_spend': 1200, 'traffic_factor': 1.1, 'population_weight': 0.10},
        'quetta':    {'base_spend': 1100, 'traffic_factor': 0.9, 'population_weight': 0.05},
        'multan':    {'base_spend': 1300, 'traffic_factor': 1.0, 'population_weight': 0.08},
        'faisalabad':{'base_spend': 1400, 'traffic_factor': 1.1, 'population_weight': 0.07},
    }
    
    vehicles = {
        'bike':      {'km_per_litre': 40, 'user_share': 0.55},
        'car':       {'km_per_litre': 12, 'user_share': 0.30},
        'suv':       {'km_per_litre': 10, 'user_share': 0.07},
        'rickshaw':  {'km_per_litre': 18, 'user_share': 0.05},
        'van':       {'km_per_litre': 9,  'user_share': 0.03},
    }
    
    records = []
    city_names = list(cities.keys())
    city_weights = [cities[c]['population_weight'] for c in city_names]
    
    vehicle_names = list(vehicles.keys())
    vehicle_weights = [vehicles[v]['user_share'] for v in vehicle_names]
    
    petrol_prices = generate_petrol_prices()
    price_lookup = dict(zip(petrol_prices['date'].astype(str), petrol_prices['price_per_litre']))
    
    for user_id in range(n_users):
        city = np.random.choice(city_names, p=city_weights)
        vehicle = np.random.choice(vehicle_names, p=vehicle_weights)
        
        base = cities[city]['base_spend']
        km_per_l = vehicles[vehicle]['km_per_litre']
        
        # User-level variability
        income_factor = np.random.uniform(0.6, 2.0)
        commute_km = np.random.randint(5, 60)
        
        start_date = datetime(2024, 1, 1)
        
        for day_offset in range(days):
            date = start_date + timedelta(days=day_offset)
            date_str = date.strftime('%Y-%m-%d')
            
            # Skip some days (not every day refuels)
            if random.random() < 0.72:
                continue
            
            price = price_lookup.get(date_str, 289.29)
            
            # Spending influenced by price, day of week, city traffic
            dow = date.weekday()  # 0=Monday, 6=Sunday
            
            # More spending on weekdays
            weekday_factor = 1.2 if dow < 5 else 0.7
            
            # Traffic factor by city and time
            traffic_factor = cities[city]['traffic_factor']
            
            # Amount spent
            amount = base * income_factor * weekday_factor * traffic_factor
            amount += np.random.normal(0, amount * 0.2)
            amount = max(200, round(amount / 50) * 50)  # Round to nearest 50
            
            litres = round(amount / price, 2)
            km = round(litres * km_per_l)
            
            records.append({
                'user_id': f'U{user_id:04d}',
                'date': date_str,
                'day_of_week': date.strftime('%A'),
                'month': date.month,
                'year': date.year,
                'city': city,
                'vehicle': vehicle,
                'amount_rs': amount,
                'price_per_litre': price,
                'litres': litres,
                'km_driven': km,
                'km_per_litre': km_per_l,
                'cost_per_km': round(amount / km if km > 0 else 0, 2),
                'commute_km': commute_km,
                'income_factor': round(income_factor, 2),
            })
    
    df = pd.DataFrame(records)
    df['date'] = pd.to_datetime(df['date'])
    return df


if __name__ == '__main__':
    print("Generating petrol price data...")
    prices = generate_petrol_prices()
    prices.to_csv('data/petrol_prices.csv', index=False)
    print(f"  ✓ {len(prices)} days of price data saved")
    
    print("Generating user spending data...")
    users = generate_user_data(n_users=300, days=365)
    users.to_csv('data/user_spending.csv', index=False)
    print(f"  ✓ {len(users)} spending records for {users['user_id'].nunique()} users saved")
    
    print("\nSample data:")
    print(users.head())
    print("\nPrice range:", prices['price_per_litre'].min(), "to", prices['price_per_litre'].max())
