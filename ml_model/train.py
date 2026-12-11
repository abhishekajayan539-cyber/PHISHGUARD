import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import precision_score, recall_score, f1_score
from features import extract_url_features

sample_urls = [
    ('https://www.google.com', 0), ('https://www.wikipedia.org', 0),
    ('https://www.onlinesbi.sbi', 0), ('https://github.com/login', 0),
    ('https://www.amazon.in', 0), ('https://www.kerala.gov.in', 0),
    ('http://192.168.1.45/bank-login/verify.php', 1),
    ('http://secure-update-sbi-kyc.com@evil.site/login', 1),
    ('http://free-prize-win-now.xyz/account/verify', 1),
    ('http://paypal-security-update-account-login.info', 1),
    ('http://hdfc-kyc-update-alert.com/otp', 1),
    ('http://verify-your-bank-details-urgently.net', 1),
] * 30

df_url = pd.DataFrame(sample_urls, columns=['url', 'label'])
X_url = [extract_url_features(u)[0] for u in df_url['url']]
y_url = df_url['label']

X_tr, X_te, y_tr, y_te = train_test_split(X_url, y_url, test_size=0.2, random_state=42)

models = {
    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
    'Decision Tree': DecisionTreeClassifier(random_state=42),
    'Logistic Regression': LogisticRegression(max_iter=1000),
}

print("=== URL Model Comparison ===")
best_model, best_f1 = None, -1
for name, clf in models.items():
    clf.fit(X_tr, y_tr)
    preds = clf.predict(X_te)
    p = precision_score(y_te, preds, zero_division=0)
    r = recall_score(y_te, preds, zero_division=0)
    f1 = f1_score(y_te, preds, zero_division=0)
    print(f"{name:20s} -> Precision: {p:.2f}, Recall: {r:.2f}, F1: {f1:.2f}")
    if f1 >= best_f1:
        best_f1, best_model = f1, clf

joblib.dump(best_model, 'ml_model/url_model.joblib')

sample_msgs = [
    ('Hi, are we meeting at 5 PM today?', 0),
    ('Your order has been shipped and will arrive tomorrow.', 0),
    ('Please send the project notes when you are free.', 0),
    ('URGENT! Your bank account will be blocked. Click here to update KYC immediately!', 1),
    ('Congratulations! You won Rs 50,000 cash prize. Share your OTP to claim now.', 1),
    ('Dear customer, verify your PAN and netbanking password at http://bit.ly/bank-kyc', 1),
] * 30

df_msg = pd.DataFrame(sample_msgs, columns=['text', 'label'])
tfidf = TfidfVectorizer(stop_words='english')
X_msg = tfidf.fit_transform(df_msg['text'])
msg_clf = MultinomialNB().fit(X_msg, df_msg['label'])

joblib.dump(tfidf, 'ml_model/tfidf.joblib')
joblib.dump(msg_clf, 'ml_model/msg_model.joblib')
print("Models saved successfully in ml_model/")
