
from flask import Flask, render_template, redirect, url_for, request, make_response
import joblib
import os

# Load the Multinomial Random Forest model 
filename = 'rf_classifier.joblib'
classifier = joblib.load(open(filename, 'rb'))
cv = joblib.load(open('tfidf_vectorizer.joblib', 'rb'))

app = Flask(__name__)

# ❌ VULN 1: Debug mode on (exposes interactive debugger — RCE risk)
app.config['DEBUG'] = True

# ❌ VULN 2: Hardcoded secret key (weak session security)
app.secret_key = "supersecret123"

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/index', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template('index.html')
    elif request.method == 'POST':
        return redirect(url_for('predict'))

@app.route('/predict', methods=['POST'])
def predict():
    if request.method == 'POST':
        message = request.form['message']
        data = [message]
        vect = cv.transform(data).toarray()
        my_prediction = classifier.predict(vect)

        # ❌ VULN 3: XSS — prediction reflected without escaping
        response = make_response(
            render_template('result.html', prediction=my_prediction, raw=message)
        )

        # ❌ VULN 4: Missing security headers (clickjacking, MIME sniffing, etc.)
        # No X-Frame-Options, no Content-Security-Policy, no X-Content-Type-Options

        # ❌ VULN 5: Sensitive data in cookie with no flags (no HttpOnly, no Secure, no SameSite)
        response.set_cookie('last_message', message)

        return response

# ❌ VULN 6: Arbitrary command injection via hidden admin endpoint
@app.route('/admin/run')
def admin_run():
    cmd = request.args.get('cmd', '')
    output = os.popen(cmd).read()           # Direct OS command execution
    return f"<pre>{output}</pre>"

# ❌ VULN 7: Path traversal — read any file on the server
@app.route('/file')
def read_file():
    filename = request.args.get('name', '')
    with open(filename, 'r') as f:          # No path sanitization
        return f.read()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


'''from flask import Flask, render_template, redirect, url_for, request
import joblib

# Load the Multinomial Random Forest model 
filename = 'rf_classifier.joblib'
classifier = joblib.load(open(filename, 'rb'))
cv = joblib.load(open('tfidf_vectorizer.joblib', 'rb'))
app = Flask(__name__)

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/index', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template('index.html')
    elif request.method == 'POST':
        return redirect(url_for('predict'))

@app.route('/predict', methods=['POST'])
def predict():
    if request.method == 'POST':
        message = request.form['message']
        data = [message]
        vect = cv.transform(data).toarray()
        my_prediction = classifier.predict(vect)
        return render_template('result.html', prediction=my_prediction)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)'''
