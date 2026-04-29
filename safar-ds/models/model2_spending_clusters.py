# ============================================================
# SAFAR APP - MODEL 2: USER SPENDING PATTERN ANALYSIS
# Kaunse log zyada kharch karte hain aur kyun?
# Algorithm: K-Means Clustering + Anomaly Detection
# ============================================================

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import silhouette_score
import joblib
import warnings
warnings.filterwarnings('ignore')


def load_user_features(path='data/user_spending.csv'):
    df = pd.read_csv(path, parse_dates=['date'])

    # ── USER-LEVEL FEATURES ──────────────────────────────────
    grp = df.groupby('user_id').agg(
        city            =('city',         'first'),
        vehicle         =('vehicle',      'first'),
        total_spent     =('amount_rs',    'sum'),
        avg_per_entry   =('amount_rs',    'mean'),
        std_per_entry   =('amount_rs',    'std'),
        total_litres    =('litres',       'sum'),
        total_km        =('km_driven',    'sum'),
        avg_cost_per_km =('cost_per_km',  'mean'),
        n_entries       =('amount_rs',    'count'),
        income_factor   =('income_factor','first'),
        commute_km      =('commute_km',   'first'),
    ).reset_index()

    # Day-of-week preference
    dow_counts = df.groupby(['user_id','day_of_week'])['amount_rs'].sum().unstack(fill_value=0)
    dow_counts.columns = [f'spend_{c.lower()[:3]}' for c in dow_counts.columns]
    grp = grp.merge(dow_counts, on='user_id', how='left')

    # Monthly consistency (std of monthly totals)
    monthly = df.groupby(['user_id','month'])['amount_rs'].sum().reset_index()
    monthly_std = monthly.groupby('user_id')['amount_rs'].std().rename('monthly_consistency')
    grp = grp.merge(monthly_std, on='user_id', how='left')

    grp = grp.fillna(0)
    return df, grp


def cluster_users(grp, n_clusters=4):
    NUMERIC_FEATURES = [
        'total_spent', 'avg_per_entry', 'std_per_entry',
        'total_litres', 'total_km', 'avg_cost_per_km',
        'n_entries', 'commute_km', 'monthly_consistency',
    ]

    X = grp[NUMERIC_FEATURES]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # ── FIND OPTIMAL K ───────────────────────────────────────
    inertias, sil_scores = [], []
    for k in range(2, 8):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X_scaled)
        inertias.append(km.inertia_)
        sil_scores.append(silhouette_score(X_scaled, labels))

    best_k = sil_scores.index(max(sil_scores)) + 2
    print(f"  Optimal clusters: {best_k} (Silhouette: {max(sil_scores):.3f})")

    # ── TRAIN FINAL MODEL ────────────────────────────────────
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    grp['cluster'] = kmeans.fit_predict(X_scaled)

    # ── CLUSTER NAMES (based on spending patterns) ───────────
    cluster_stats = grp.groupby('cluster')[NUMERIC_FEATURES].mean()

    cluster_labels = {}
    for c in range(n_clusters):
        avg = cluster_stats.loc[c, 'total_spent']
        km_val = cluster_stats.loc[c, 'total_km']
        if avg > grp['total_spent'].quantile(0.75):
            cluster_labels[c] = ('Heavy Spender 🔴', 'Bohat zyada kharcha — AI tips zaroor dekhein!')
        elif avg > grp['total_spent'].quantile(0.50):
            cluster_labels[c] = ('Average Spender 🟡', 'Theek hai — thodi aur bachat ho sakti hai.')
        elif avg > grp['total_spent'].quantile(0.25):
            cluster_labels[c] = ('Smart Spender 🟢', 'Acha kharcha — AI tips se aur bacha sakte ho.')
        else:
            cluster_labels[c] = ('Budget Master 🏆', 'Zabardast! Aap bahut smart ho.')

    grp['cluster_name'] = grp['cluster'].map(lambda c: cluster_labels[c][0])
    grp['cluster_msg']  = grp['cluster'].map(lambda c: cluster_labels[c][1])

    # Save
    joblib.dump({'model': kmeans, 'scaler': scaler, 'features': NUMERIC_FEATURES,
                 'cluster_labels': cluster_labels},
                'models/user_clusters.pkl')

    return grp, cluster_stats, cluster_labels


def detect_anomalies(df):
    """Detect unusual spending days — was something wrong?"""
    daily = df.groupby(['user_id','date'])['amount_rs'].sum().reset_index()

    iso = IsolationForest(contamination=0.05, random_state=42)
    daily['anomaly'] = iso.fit_predict(daily[['amount_rs']])
    daily['is_anomaly'] = (daily['anomaly'] == -1)

    anomalies = daily[daily['is_anomaly']].sort_values('amount_rs', ascending=False)
    return anomalies


def analyze_single_user(user_id, df, grp):
    """Detailed analysis for one user"""
    user_data = df[df['user_id'] == user_id].copy()
    user_grp  = grp[grp['user_id'] == user_id].iloc[0]

    monthly = user_data.groupby('month')['amount_rs'].sum()
    dow_spend = user_data.groupby('day_of_week')['amount_rs'].mean().sort_values(ascending=False)

    # Best day to refuel (lowest average spend day)
    best_day = dow_spend.idxmin()
    worst_day = dow_spend.idxmax()

    return {
        'user_id':       user_id,
        'cluster':       user_grp['cluster_name'],
        'message':       user_grp['cluster_msg'],
        'total_spent':   round(user_grp['total_spent']),
        'total_km':      round(user_grp['total_km']),
        'avg_per_trip':  round(user_grp['avg_per_entry']),
        'best_refuel_day':  best_day,
        'worst_spend_day':  worst_day,
        'monthly_avg':   round(monthly.mean()),
        'monthly_max':   round(monthly.max()),
    }


if __name__ == '__main__':
    print("=" * 55)
    print("  SAFAR AI — USER SPENDING PATTERN ANALYSIS")
    print("=" * 55)

    df, grp = load_user_features()
    print(f"\n  Users loaded: {len(grp)}")
    print(f"  Total records: {len(df):,}")

    print("\n  Training K-Means clustering...")
    grp, cluster_stats, labels = cluster_users(grp)

    print("\n  User Segments:")
    for c in sorted(labels.keys()):
        count = (grp['cluster'] == c).sum()
        pct   = count / len(grp) * 100
        name, msg = labels[c]
        avg = cluster_stats.loc[c, 'total_spent']
        print(f"    Cluster {c}: {name}")
        print(f"      Users: {count} ({pct:.0f}%) | Avg spend: Rs {avg:,.0f}/year")

    print("\n  Anomaly Detection...")
    anomalies = detect_anomalies(df)
    print(f"  Unusual spending days detected: {len(anomalies)}")

    print("\n  Sample User Analysis (U0001):")
    analysis = analyze_single_user('U0001', df, grp)
    for k, v in analysis.items():
        print(f"    {k:20s}: {v}")

    grp.to_csv('data/user_clusters.csv', index=False)
    print("\n  Results saved: data/user_clusters.csv")
    print("  Model saved:   models/user_clusters.pkl")
    print("=" * 55)
