from flask import Flask, render_template, request
import joblib, pandas as pd, re
from api_check import google_safe_browsing_check
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
model = joblib.load('model.pkl')
def extract_features(url):
    return pd.DataFrame([{
        'URL_Length': len(url),
        'Has_IP': int(bool(re.search(r'\b\d+\.\d+\.\d+\.\d+\b', url))),
        'Has_HTTPS': int(url.lower().startswith('https')),
        'Suspicious_Words': sum(w in url.lower() for w in ['secure','login','verify','update','bank','account'])
    }])
@app.route('/', methods=['GET','POST'])
def home():
    prediction=None
    if request.method=='POST':
        url = request.form['url']
        ml_pred = model.predict(extract_features(url))[0]
        api_pred = google_safe_browsing_check(url)
        prediction = "Phishing" if ml_pred==1 or api_pred=="malicious" else "Safe"
    return render_template('index.html', prediction=prediction)
if __name__=='__main__':
    app.run(debug=True)
