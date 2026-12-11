import os
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from features import FEATURE_COLUMNS

BASE = os.path.dirname(os.path.abspath(__file__))

df = pd.read_csv(os.path.join(BASE, 'phishing_url_dataset.csv'))
print("ആകെ വരികൾ:", len(df))

df = df.drop_duplicates()
print("ആവർത്തനം കളഞ്ഞ ശേഷം:", len(df))

X = df[FEATURE_COLUMNS]
y = df['target']

X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_tr, y_tr)

pred = model.predict(X_te)
print(classification_report(y_te, pred))
print("Confusion matrix:")
print(confusion_matrix(y_te, pred))

joblib.dump(model, os.path.join(BASE, 'url_model.pkl'))
print("Model save ചെയ്തു: url_model.pkl")