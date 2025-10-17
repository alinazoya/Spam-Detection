import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn import metrics
import warnings
import re
warnings.filterwarnings("ignore")

# === Load Dataset ===
df = pd.read_csv("tweet.csv")

# === Drop missing values ===
df.dropna(subset=['Tweet','username','following','followers','actions','is_retweet','Type'], inplace=True)

# === Spam Classification (Tweet-Based) ===
df['Type'] = df['Type'].replace({"spam": "Spam", "normal": "Quality"})
df['Type'] = df['Type'].map({"Spam": 1, "Quality": 0})

# === TF-IDF Vectorization ===
vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
X_text = vectorizer.fit_transform(df['Tweet'])
y_text = df['Type']

# === Train Spam Detection Model ===
X_train_text, X_test_text, y_train_text, y_test_text = train_test_split(X_text, y_text, test_size=0.3, random_state=42)

spam_model = RandomForestClassifier(n_estimators=100, random_state=42)
spam_model.fit(X_train_text, y_train_text)

y_pred_text = spam_model.predict(X_test_text)
accuracy_text = metrics.accuracy_score(y_test_text, y_pred_text) * 100
print(f"✅ Spam detection model trained with {accuracy_text:.2f}% accuracy.")

# === Save Spam Detection Model & Vectorizer ===
with open("model.pickle", "wb") as f:
    pickle.dump(spam_model, f)

with open("vector.pickle", "wb") as f:
    pickle.dump(vectorizer, f)

# === Extract Username-Based Features ===
def extract_username_features(name):
    return pd.Series({
        "username_length": len(name),
        "has_digits": int(bool(re.search(r'\d', name))),
        "has_special_chars": int(bool(re.search(r'\W', name)))  # Non-alphanumeric
    })

username_features = df['username'].apply(extract_username_features)

# === Combine Username + Other Numerical Features ===
X_user = pd.concat([
    df[['following', 'followers', 'actions', 'is_retweet']],
    username_features
], axis=1)

X_user['constant'] = 5
y_user = df['Type']

# === Train Fake User Detection Model ===
X_train_user, X_test_user, y_train_user, y_test_user = train_test_split(X_user, y_user, test_size=0.3, random_state=42)

fake_model = RandomForestClassifier(n_estimators=100, random_state=42)
fake_model.fit(X_train_user, y_train_user)

y_pred_user = fake_model.predict(X_test_user)
accuracy_user = metrics.accuracy_score(y_test_user, y_pred_user) * 100
print(f"✅ Fake user detection model trained with {accuracy_user:.2f}% accuracy.")

# === Save Fake Detection Model ===
with open("spam_model.pickle", "wb") as f:
    pickle.dump(fake_model, f)

print("✅ All models and vectorizers saved successfully!")
