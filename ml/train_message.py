import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix

df = pd.read_csv('data/sms/SMSSpamCollection', sep='\t', header=None, names=['v1', 'v2'], encoding='latin-1')
df.columns = ['label', 'text']
y = (df['label'] == 'spam').astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    df['text'], y, test_size=0.2, random_state=42, stratify=y)

models = {
    'Naive Bayes': make_pipeline(TfidfVectorizer(stop_words='english'), MultinomialNB()),
    'Logistic Regression': make_pipeline(TfidfVectorizer(stop_words='english'),
                                         LogisticRegression(max_iter=2000)),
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

joblib.dump({'model': best_model, 'version': 'msg-v1'}, 'message_model.joblib')
print('Saved best model:', best_name)
