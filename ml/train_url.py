<<<<<<< HEAD
﻿import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix

df = pd.read_csv('data/phishing_url_dataset.csv')
print('Rows:', len(df), 'Duplicates removed:', df.duplicated().sum())
df = df.drop_duplicates()

columns = [c for c in df.columns if c != 'target']
X, y = df[columns], df['target']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

models = {
    'Random Forest': RandomForestClassifier(n_estimators=200, random_state=42),
    'Decision Tree': DecisionTreeClassifier(max_depth=8, random_state=42),
    'Logistic Regression': LogisticRegression(max_iter=3000),
}

best_name, best_model, best_f1 = None, None, 0
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    p, r, f = precision_score(y_test, pred), recall_score(y_test, pred), f1_score(y_test, pred)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    print(f'{name}: precision={p:.3f} recall={r:.3f} F1={f:.3f} '
          f'false_positives={fp} false_negatives={fn}')
    if f > best_f1:
        best_name, best_model, best_f1 = name, model, f

joblib.dump({'model': best_model, 'columns': columns, 'version': 'url-v1'}, 'url_model.joblib')
print('Saved best model:', best_name)
=======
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
>>>>>>> 1cde4059ec32711ed37297061a644e10daaac544
