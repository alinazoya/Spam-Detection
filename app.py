# ====================== IMPORT PACKAGES =======
# ====================== IMPORT PACKAGES ==============
import pandas as pd
import numpy as np
import pickle
import base64
import warnings
import re
import streamlit as st
from nltk.corpus import words
import nltk

nltk.download('words')
word_list = set(words.words())
warnings.filterwarnings("ignore")

# ========== Title ==========
st.markdown(f'<h1 style="color:#8d1b92;text-align: center;font-size:36px; margin-bottom:10px;">Spam detection and fake user identification networks</h1>', unsafe_allow_html=True)

# ========== Background ==========
def add_bg_from_local(image_file):
    with open(image_file, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read())
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url(data:image/png;base64,{encoded_string.decode()});
            background-size: cover;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
add_bg_from_local('1.jpg')

# ========== Load Models ==========
with open('model.pickle', 'rb') as f:
    rf = pickle.load(f)

with open('vector.pickle', 'rb') as f:
    vector = pickle.load(f)

with open('spam_model.pickle', 'rb') as f:
    rf_fake = pickle.load(f)

# ========== Load Dataset ==========
dataframe1 = pd.read_csv("tweet.csv")
country = dataframe1['location'].dropna().unique().tolist()
country.insert(0, "Unknown")

# ========== User Inputs ==========
st.write("-----------------------------------------------------------------")
st.write(" Kindly Enter the following details for spam analysis")
st.write("-----------------------------------------------------------------")

username = st.text_input("Enter the Username")
tweet = st.text_area("Enter the Tweet", height=80, placeholder="(Optional) Type your tweet here...")
following = st.number_input("Enter the Number of Following", min_value=0)
followers = st.number_input("Enter the Number of Followers", min_value=0)
actions = st.number_input("Enter the Number of Actions", min_value=0)
retweets = st.number_input("Enter the Number of Retweets", min_value=0)
location = st.selectbox("Choose Location", country)

# ========== Predict Button ==========
if st.button("PREDICT"):
    if not username.strip():
        st.warning("❌ Please enter a valid username. Username is required.")
    else:
        # === Username-based features ===
        username_length = len(username)
        has_digits = int(bool(re.search(r'\d', username)))
        has_special_chars = int(bool(re.search(r'\W', username)))

        user_features = [following, followers, actions, retweets,
                         username_length, has_digits, has_special_chars, 5]
        user_features = np.array(user_features).reshape(1, -1)
        pred_rf_fake = rf_fake.predict(user_features)[0]

        # === Spam Prediction (only if tweet provided) ===
        if tweet.strip():
            tweet_words = tweet.strip().split()
            real_word_count = sum(1 for word in tweet_words if word.lower() in word_list)

            if real_word_count < max(1, len(tweet_words) * 0.3):
                st.warning("❌ Tweet contains too many gibberish words. Please enter a valid message.")
            else:
                tweet_vector = vector.transform([tweet])
                pred_rf = rf.predict(tweet_vector)[0]

                # === Final Decision ===
                if pred_rf == 1 and pred_rf_fake == 1:
                    st.error("🚨 Spam & Fake Account")
                elif pred_rf == 1 and pred_rf_fake == 0:
                    st.error("🚨 Spam & Fake Account")
                elif pred_rf == 0 and pred_rf_fake == 0:
                    st.success("✅ Normal Account")
                elif pred_rf == 0 and pred_rf_fake == 1:
                    st.warning("⚠️ Tweet is normal but username seems fake")
        else:
            # === No Tweet Provided ===
            if pred_rf_fake == 1:
                st.warning("⚠️ No Tweet Provided, but Username seems Fake")
            else:
                st.success("✅ No Tweet, But Username Looks Genuine")
