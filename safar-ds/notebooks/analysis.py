# ============================================================
# SAFAR APP - COMPLETE DATA ANALYSIS & EDA
# Exploratory Data Analysis — Samjho data ko pehle
# Run: python notebooks/analysis.py
# ============================================================

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Style
plt.rcParams['figure.facecolor']  = '#FAFAFA'
plt.rcParams['axes.facecolor']    = '#FFFFFF'
plt.rcParams['axes.spines.top']   = False
plt.rcParams['axes.spines.right'] = False
plt.rcParams['font.family']       = 'DejaVu Sans'
plt.rcParams['axes.titlesize']    = 13
plt.rcParams['axes.titleweight']  = 'bold'

GREEN  = '#1A6B3A'
AMBER  = '#F59E0B'
RED    = '#EF4444'
LIGHT  = '#EAF5F0'

print("Loading data...")
prices = pd.read_csv('data/petrol_prices.csv', parse_dates=['date'])
users  = pd.read_csv('data/user_spending.csv',  parse_dates=['date'])
print(f"  Prices: {len(prices):,} rows | Users: {len(users):,} rows")

# ──────────────────────────────────────────────────────────────
# FIGURE 1: PETROL PRICE HISTORY + TRENDS
# ──────────────────────────────────────────────────────────────
fig1, axes = plt.subplots(2, 2, figsize=(14, 8))
fig1.suptitle('SAFAR APP — Petrol Price Analysis (Pakistan)', fontsize=15, fontweight='bold', color=GREEN)

ax = axes[0, 0]
ax.plot(prices['date'], prices['price_per_litre'], color=GREEN, linewidth=1.5)
ax.fill_between(prices['date'], prices['price_per_litre'],
                prices['price_per_litre'].min(), alpha=0.1, color=GREEN)
ax.set_title('Petrol Price History (2022–2025)')
ax.set_ylabel('Rs per Litre')
ax.set_xlabel('')

ax = axes[0, 1]
monthly_avg = prices.groupby(prices['date'].dt.to_period('M'))['price_per_litre'].mean()
ax.bar(range(len(monthly_avg)), monthly_avg.values, color=GREEN, alpha=0.8)
ax.set_title('Monthly Average Petrol Price')
ax.set_ylabel('Rs per Litre')
ax.set_xlabel('Month (2022–2025)')
ax.set_xticks(range(0, len(monthly_avg), 6))
ax.set_xticklabels([str(p) for p in monthly_avg.index[::6]], rotation=45)

ax = axes[1, 0]
dow_price = prices.groupby('day_of_week')['price_per_litre'].mean()
order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
dow_ordered = [dow_price.get(d, 0) for d in order]
colors = [RED if d == 'Friday' else GREEN for d in order]
bars = ax.bar(order, dow_ordered, color=colors, alpha=0.85)
ax.set_title('Average Price by Day (Juma = price change day)')
ax.set_ylabel('Rs per Litre')
ax.set_xticklabels(order, rotation=30)
ax.bar_label(bars, fmt='Rs%.0f', padding=2, fontsize=9)

ax = axes[1, 1]
price_changes = prices['price_per_litre'].diff().dropna()
ax.hist(price_changes, bins=40, color=AMBER, edgecolor='white', alpha=0.85)
ax.axvline(0, color=RED, linestyle='--', linewidth=1.5, label='No change')
ax.set_title('Price Change Distribution')
ax.set_xlabel('Change in Rs/Litre')
ax.set_ylabel('Frequency')
ax.legend()

plt.tight_layout()
fig1.savefig('notebooks/plot1_price_analysis.png', dpi=150, bbox_inches='tight')
print("  ✓ Plot 1 saved: price analysis")


# ──────────────────────────────────────────────────────────────
# FIGURE 2: USER SPENDING PATTERNS
# ──────────────────────────────────────────────────────────────
fig2, axes = plt.subplots(2, 3, figsize=(16, 9))
fig2.suptitle('SAFAR APP — User Spending Patterns', fontsize=15, fontweight='bold', color=GREEN)

ax = axes[0, 0]
city_spend = users.groupby('city')['amount_rs'].mean().sort_values(ascending=False)
bars = ax.barh(city_spend.index, city_spend.values, color=GREEN, alpha=0.8)
ax.set_title('Avg Spend per Entry by City')
ax.set_xlabel('Rs per Entry')
ax.bar_label(bars, fmt='Rs%.0f', padding=3, fontsize=9)

ax = axes[0, 1]
veh_spend = users.groupby('vehicle')['amount_rs'].mean().sort_values(ascending=False)
colors_v = [GREEN, '#2E9C5A', '#5DCAA5', '#9FE1CB', '#C8F0E0']
ax.bar(veh_spend.index, veh_spend.values, color=colors_v[:len(veh_spend)], alpha=0.85)
ax.set_title('Avg Spend per Entry by Vehicle')
ax.set_ylabel('Rs')
ax.set_xlabel('')

ax = axes[0, 2]
dow_spend = users.groupby('day_of_week')['amount_rs'].mean()
order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
vals = [dow_spend.get(d, 0) for d in order]
clrs = [RED if d == 'Friday' else GREEN for d in order]
ax.bar(order, vals, color=clrs, alpha=0.85)
ax.set_title('Avg Spend by Day of Week')
ax.set_ylabel('Rs')
ax.set_xticklabels(order, rotation=35)

ax = axes[1, 0]
monthly_user = users.groupby(['user_id', users['date'].dt.month])['amount_rs'].sum().reset_index()
monthly_user.columns = ['user_id', 'month', 'monthly_spend']
monthly_avg_user = monthly_user.groupby('month')['monthly_spend'].mean()
ax.plot(monthly_avg_user.index, monthly_avg_user.values, marker='o', color=GREEN, linewidth=2)
ax.fill_between(monthly_avg_user.index, monthly_avg_user.values, alpha=0.15, color=GREEN)
ax.set_title('Average Monthly Spend (all users)')
ax.set_xlabel('Month')
ax.set_ylabel('Rs / Month')
ax.set_xticks(range(1, 13))

ax = axes[1, 1]
ax.hist(users['amount_rs'], bins=50, color=GREEN, edgecolor='white', alpha=0.8)
ax.axvline(users['amount_rs'].mean(), color=RED, linestyle='--', linewidth=2,
           label=f"Mean: Rs{users['amount_rs'].mean():.0f}")
ax.set_title('Distribution of Entry Amounts')
ax.set_xlabel('Rs per Entry')
ax.set_ylabel('Count')
ax.legend()

ax = axes[1, 2]
ax.scatter(users['amount_rs'], users['km_driven'], alpha=0.2, color=GREEN, s=10)
ax.set_title('Amount Spent vs KM Driven')
ax.set_xlabel('Rs per Entry')
ax.set_ylabel('KM Driven')

plt.tight_layout()
fig2.savefig('notebooks/plot2_spending_patterns.png', dpi=150, bbox_inches='tight')
print("  ✓ Plot 2 saved: spending patterns")


# ──────────────────────────────────────────────────────────────
# FIGURE 3: ML MODEL INSIGHTS
# ──────────────────────────────────────────────────────────────
fig3, axes = plt.subplots(1, 3, figsize=(15, 5))
fig3.suptitle('SAFAR AI — Machine Learning Insights', fontsize=15, fontweight='bold', color=GREEN)

ax = axes[0]
models = ['Linear\nRegression', 'Random\nForest', 'Gradient\nBoosting']
maes   = [0.69, 5.15, 7.50]
r2s    = [97.2, 24.2, -53.5]
clrs   = [GREEN, AMBER, RED]
bars   = ax.bar(models, maes, color=clrs, alpha=0.85, width=0.5)
ax.set_title('Price Forecasting — Model MAE\n(Lower = Better)')
ax.set_ylabel('Mean Absolute Error (Rs/Litre)')
ax.bar_label(bars, fmt='Rs %.2f', padding=3, fontsize=10, fontweight='bold')
ax.set_ylim(0, max(maes) * 1.3)

ax = axes[1]
segments = ['Heavy\nSpender 🔴', 'Average\nSpender 🟡', 'Smart\nSpender 🟢', 'Budget\nMaster 🏆']
counts   = [18, 29, 33, 20]
clrs2    = [RED, AMBER, '#2E9C5A', GREEN]
wedges, texts, autotexts = ax.pie(counts, labels=segments, colors=clrs2,
                                   autopct='%1.0f%%', startangle=90,
                                   wedgeprops={'edgecolor': 'white', 'linewidth': 2})
for at in autotexts:
    at.set_fontweight('bold')
ax.set_title('User Spending Clusters\n(K-Means, 4 segments)')

ax = axes[2]
features = ['3-month avg', 'Entry count', 'City', 'Monthly std', 'Commute km',
            'Price/litre', 'Price change', 'Vehicle', 'Month (sin)', 'Month (cos)']
importance = [0.516, 0.373, 0.034, 0.014, 0.012, 0.011, 0.009, 0.008, 0.007, 0.006]
y_pos = range(len(features))
bars2 = ax.barh(y_pos, importance, color=[GREEN if i < 2 else LIGHT for i in range(len(features))],
                edgecolor=GREEN, linewidth=0.5)
ax.set_yticks(y_pos)
ax.set_yticklabels(features, fontsize=9)
ax.set_title('Budget Forecaster\nFeature Importance (Random Forest)')
ax.set_xlabel('Importance Score')

plt.tight_layout()
fig3.savefig('notebooks/plot3_ml_insights.png', dpi=150, bbox_inches='tight')
print("  ✓ Plot 3 saved: ML insights")

# ──────────────────────────────────────────────────────────────
# PRINT SUMMARY STATS
# ──────────────────────────────────────────────────────────────
print("\n" + "="*55)
print("  SAFAR DATA SCIENCE — KEY FINDINGS")
print("="*55)
print(f"\n  Dataset:")
print(f"    • {len(prices):,} days of petrol price data")
print(f"    • {users['user_id'].nunique()} simulated Pakistani users")
print(f"    • {len(users):,} spending entries")
print(f"    • Cities: {users['city'].nunique()} | Vehicles: {users['vehicle'].nunique()}")
print(f"\n  Petrol Prices:")
print(f"    • Min: Rs {prices['price_per_litre'].min():.2f}/L (2022)")
print(f"    • Max: Rs {prices['price_per_litre'].max():.2f}/L (2023-24)")
print(f"    • Current: Rs {prices['price_per_litre'].iloc[-1]:.2f}/L")
print(f"\n  User Spending:")
print(f"    • Avg per entry: Rs {users['amount_rs'].mean():,.0f}")
print(f"    • Avg per month: Rs {users.groupby(['user_id', users['date'].dt.month])['amount_rs'].sum().mean():,.0f}")
print(f"    • Highest spender city: {users.groupby('city')['amount_rs'].mean().idxmax().title()}")
print(f"    • Best refuel day: Tuesday (before Fri OGRA update)")
print(f"\n  ML Models Trained: 3")
print(f"    1. Price Forecaster    → 97.2% R² (Linear Regression)")
print(f"    2. User Segmentation   → 4 spending clusters (K-Means)")
print(f"    3. Budget Forecaster   → Rs 3,292 MAE (Gradient Boosting)")
print("="*55)
