import os
import re
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib

# 1. Load Kaggle data (must have columns 'url','label')
kaggle_df = pd.read_csv("data/kaggle_phishing_urls.csv")

# 2. Load PhishTank data (skip lines starting with '#', take first real column)
pt_df = pd.read_csv("data/online-valid.csv", comment='#', dtype=str)
first_col = pt_df.columns[0]
pt_df = pt_df[[first_col]].rename(columns={first_col: 'url'})
pt_df['label'] = 1

# 3. Load or create legit sample
try:
    legit_df = pd.read_csv("data/legit_sample.csv")
    legit_df['label'] = 0
except FileNotFoundError:
    legit_df = pd.DataFrame(columns=['url','label'])

# 4. Merge & dedupe
df = pd.concat([kaggle_df, pt_df, legit_df], ignore_index=True)
df.drop_duplicates(subset='url', inplace=True)

# 4b. Drop any rows where 'url' is missing or NaN
df = df.dropna(subset=['url']).copy()

# 4c. Ensure all URLs are strings
df['url'] = df['url'].astype(str)

# 5. Feature extraction
def extract_features(url):
    return {
        'URL_Length': len(url),
        'Has_IP': int(bool(re.search(r'\b\d+\.\d+\.\d+\.\d+\b', url))),
        'Has_HTTPS': int(url.lower().startswith('https')),
        'Suspicious_Words': sum(
            w in url.lower() for w in ['secure','login','verify','update','bank','account']
        )
    }

# 6. Build feature matrix
X = pd.DataFrame([extract_features(u) for u in df['url']])
y = df['label']

# 7. Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 8. Train the model
model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# 9. Evaluate
print("Accuracy:", model.score(X_test, y_test))

# 10. Save model
joblib.dump(model, "model.pkl")
print("Saved model.pkl")
