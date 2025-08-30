from flask import Flask, jsonify, render_template, request
import requests
from bs4 import BeautifulSoup
import re
import random
import time
from urllib.parse import urlparse, urljoin
import Levenshtein
import numpy as np
import joblib
import os
import xgboost as xgb
import json
import hashlib

app = Flask(__name__)

# --- Configuration for Instagram Graph API ---
ACCESS_TOKEN = os.environ.get("INSTAGRAM_ACCESS_TOKEN", "YOUR_ACCESS_TOKEN")
API_VERSION = "v18.0"

MODEL_FILE = 'authenticity_model_xgb.joblib'

# --- START: ML Model Management ---

def train_and_save_model():
    """
    Simulates the training of an XGBoost model on sample data.
    """
    print("No pre-trained XGBoost model found. Training a new one for simulation...")
    X_train = np.array([
        [1, 1, 10.5, 0, 0, 0], [1, 1, 25.0, 0, 0, 0], [0, 0, 0.1, 0, 0, 0],
        [1, 1, 1.5, 1, 0, 0], [1, 1, 2.0, 0, 1, 0], [0, 1, 0.5, 0, 0, 2],
        [1, 0, 100.0, 0, 0, 1], [1, 1, 0.9, 0, 0, 0], [1, 1, 5.0, 0, 0, 3]
    ])
    y_train = np.array([0, 0, 1, 2, 2, 2, 1, 0, 2])
    model = xgb.XGBClassifier(objective='multi:softprob', num_class=3, use_label_encoder=False, eval_metric='mlogloss', random_state=42)
    model.fit(X_train, y_train)
    joblib.dump(model, MODEL_FILE)
    print(f"XGBoost model trained and saved to {MODEL_FILE}")
    return model

if not os.path.exists(MODEL_FILE):
    MODEL = train_and_save_model()
else:
    print(f"Loading pre-trained XGBoost model from {MODEL_FILE}")
    MODEL = joblib.load(MODEL_FILE)

def prepare_features_for_model(features, url_analysis_status, post_analysis_status):
    """
    Converts raw analysis data into a numerical feature vector for the model.
    """
    has_pic = 1 if features.get('has_profile_picture') else 0
    has_bio = 1 if features.get('has_bio') else 0
    follower_ratio = features.get('follower_ratio', 0)
    is_abused = 1 if "Abused Service" in url_analysis_status else 0
    is_typo = 1 if "Typosquatting" in url_analysis_status else 0
    post_spam_keywords = len(post_analysis_status.split(': ')[-1].split(', ')) if "Spam Content" in post_analysis_status else 0
    feature_vector = [has_pic, has_bio, follower_ratio, is_abused, is_typo, post_spam_keywords]
    return np.array(feature_vector).reshape(1, -1)

# --- END: ML Model Management ---

@app.route('/')
def index():
    return render_template('index.html')

# --- START: Analysis Functions ---

def analyze_post_content(url):
    post_analysis_status = "Content Looks Clean"
    high_risk_keywords = ['crypto', 'giveaway', 'free money', 'winner', 'claim', 'investment', 'guaranteed', 'hack', 'earn daily', 'limited offer']
    found_keywords = [keyword for keyword in high_risk_keywords if keyword in url.lower()]
    if found_keywords:
        post_analysis_status = f"Spam Content Detected: {', '.join(found_keywords)}"
    return post_analysis_status

def analyze_url_structure(url):
    try:
        parsed_url = urlparse(url)
        hostname = parsed_url.hostname
        if not hostname: return "OK"
        trusted_domains = ['twitter.com', 'instagram.com', 'facebook.com', 'linkedin.com', 'github.com', 'youtube.com']
        abused_services = ['trycloudflare.com', 'pages.dev', 'netlify.app', 'onrender.com', 'ngrok.io', 'vercel.app', 'repl.co']
        phishing_targets = ['google', 'facebook', 'instagram', 'apple', 'microsoft', 'paypal', 'amazon']
        if any(hostname.endswith(d) for d in trusted_domains): return "Trusted Domain"
        if any(hostname.endswith(s) for s in abused_services): return "Abused Service Detected"
        domain_name = hostname.split('.')[0].lower()
        if any(0 < Levenshtein.distance(domain_name, t) <= 2 for t in phishing_targets): return "Typosquatting Alert"
        return "OK"
    except Exception: return "OK"

def scrape_profile_data(url):
    """
    Scrapes a social media profile URL to extract real features.
    If scraping fails, it returns an error instead of mock data.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept-Language': 'en-US,en;q=0.9'
    }

    try:
        # Clean the URL to remove tracking parameters
        clean_url = url.split('?')[0]
        if not clean_url.endswith('/'):
            clean_url += '/'

        response = requests.get(clean_url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # More robust method to find the JSON data
        script_tag = soup.find('script', text=re.compile("window._sharedData"))
        if not script_tag:
            raise ValueError("Could not find profile data. The account may be private or inaccessible.")

        json_match = re.search(r'window\._sharedData\s*=\s*({.*);', script_tag.string)
        if not json_match:
             raise ValueError("Could not parse profile data. Instagram's page structure may have changed.")

        data = json.loads(json_match.group(1))
        user_data = data['entry_data']['ProfilePage'][0]['graphql']['user']

        followers = user_data['edge_followed_by']['count']
        following = user_data['edge_follow']['count']
        has_bio = bool(user_data['biography'])
        has_profile_picture = not user_data['is_private'] and not user_data['profile_pic_url_hd'].endswith('default_profile.png')

        features = {
            'username': user_data['username'],
            'followers': int(followers),
            'following': int(following),
            'has_profile_picture': has_profile_picture,
            'has_bio': has_bio,
            'follower_ratio': int(followers) / int(following) if int(following) > 0 else 0,
        }

        return features, "Live Data Scraped Successfully"

    except Exception as e:
        # --- MODIFIED: Return an error instead of mock data ---
        print(f"Scraping failed for {url}. Reason: {e}.")
        # Provide a user-friendly error message
        return None, "Failed to retrieve live profile data. The account may be private, non-existent, or blocked from automated access."


# --- END: Analysis Functions ---

@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze account authenticity using the pre-trained XGBoost ML model"""
    try:
        data = request.get_json()
        url = data.get('url', '')
        if not url: return jsonify({'success': False, 'error': 'URL is required.'}), 400

        # Step 1: Extract raw features
        url_analysis_status = analyze_url_structure(url)
        features, scraping_status_or_error = scrape_profile_data(url) # Now returns a status or error

        # --- NEW: Handle scraping failure decisively ---
        if features is None:
            # If scraping failed, 'features' will be None and the second value is the error message.
            return jsonify({'success': False, 'error': scraping_status_or_error}), 500

        post_analysis_status = analyze_post_content(url)

        # Step 2: Prepare the feature vector
        feature_vector = prepare_features_for_model(features, url_analysis_status, post_analysis_status)

        # Step 3: Predict using the loaded XGBoost model
        probabilities = MODEL.predict_proba(feature_vector)[0]
        prediction = np.argmax(probabilities)
        confidence = max(probabilities)

        # Step 4: Convert prediction to status and calculate score
        status_map = {0: 'Authentic', 1: 'Suspicious', 2: 'High Risk'}
        status = status_map[prediction]

        if status == 'Authentic':
            authenticity_score = int(60 + (confidence * 40))
        elif status == 'Suspicious':
            authenticity_score = int(40 + ((1 - confidence) * 20))
        else: # High Risk
            authenticity_score = int(40 - (confidence * 40))

        authenticity_score = max(0, min(int(authenticity_score), 100))

        analysis_data = {
            "Data Source": scraping_status_or_error,
            "ML Model": "XGBoost Classifier",
            "Model Confidence": f"{confidence:.0%}",
            "Predicted Status": status,
            "Followers": f"{features.get('followers'):,}",
            "URL Analysis": url_analysis_status,
            "Content Analysis": post_analysis_status
        }

        response = {
            'success': True, 'authenticity_score': authenticity_score,
            'status': status, 'analysis': analysis_data, 'url': url
        }

        return jsonify(response)

    except Exception as e:
        print(f"An error occurred in /analyze: {e}")
        return jsonify({'success': False, 'error': "An unexpected server error occurred."}), 500

if __name__ == '__main__':
    app.run(debug=True)

