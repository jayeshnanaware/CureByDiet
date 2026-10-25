from flask import Flask, request, jsonify, render_template, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = os.environ.get('CUREBYDIET_SECRET_KEY', 'curebydiet_secret_key_2024')

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'health.db')


def get_payload():
    """Return the JSON request body as a dict (empty dict if missing/invalid)."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def as_str(value):
    return str(value).strip() if value is not None else ''


def split_list(text):
    return [s.strip() for s in (text or '').split(',') if s.strip()]


def is_password_hash(value):
    return isinstance(value, str) and value.startswith(('pbkdf2:', 'scrypt:'))


# ─────────────────────────────────────────────
# DB HELPERS
# ─────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Diseases table
    cursor.execute('''CREATE TABLE IF NOT EXISTS diseases (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT UNIQUE,
                        symptoms TEXT,
                        diet TEXT,
                        lifestyle TEXT
                     )''')

    # Users table
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fullname TEXT NOT NULL,
                        city TEXT,
                        contactno TEXT,
                        age INTEGER,
                        gender TEXT,
                        email TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL
                     )''')

    # Appointments table
    cursor.execute('''CREATE TABLE IF NOT EXISTS appointments (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fullname TEXT NOT NULL,
                        email TEXT NOT NULL,
                        phone TEXT,
                        appointment_date TEXT NOT NULL,
                        doctor TEXT NOT NULL,
                        status TEXT DEFAULT 'Pending',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                     )''')

    conn.commit()
    conn.close()


def insert_disease(name, symptoms, diet, lifestyle):
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO diseases (name, symptoms, diet, lifestyle) VALUES (?, ?, ?, ?)',
                       (name, symptoms, diet, lifestyle))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()


def load_disease_data():
    diseases = [
        ("Diabetes", "frequent urination, unexplained weight loss, fatigue", "Whole grains, Vegetables, Nuts, Lean proteins", "Exercise regularly, Reduce sugar intake"),
        ("Hypertension", "chest pain, shortness of breath, headache", "Low-sodium diet, Leafy greens, Berries", "Reduce stress, Avoid excessive salt"),
        ("Asthma", "wheezing, shortness of breath, persistent cough", "Vitamin D foods, Fatty fish, Fresh fruits", "Avoid smoking, Practice breathing exercises"),
        ("Heart Disease", "chest pain, shortness of breath, swelling in legs", "Oats, Salmon, Nuts, Leafy greens", "Exercise regularly, Manage stress"),
        ("Migraine", "headache, nausea, sensitivity to light", "Magnesium-rich foods, Almonds, Dark chocolate", "Reduce caffeine, Maintain sleep schedule"),
        ("Anemia", "fatigue, pale skin, shortness of breath", "Iron-rich foods, Leafy greens, Red meat", "Increase iron intake, Avoid tea/coffee after meals"),
        ("Arthritis", "joint pain, swelling, stiffness", "Turmeric, Ginger, Omega-3 foods", "Regular stretching, Stay active"),
        ("Liver Disease", "jaundice, abdominal pain, nausea", "Fruits, Vegetables, Lean protein", "Avoid alcohol, Stay hydrated"),
        ("Kidney Disease", "frequent urination, swelling in legs, fatigue", "Low-sodium diet, Berries, Cauliflower", "Monitor protein intake, Control blood pressure"),
        ("Obesity", "weight gain, fatigue, breathlessness", "High-fiber foods, Lean proteins, Vegetables", "Exercise daily, Control calorie intake"),
        ("Osteoporosis", "bone pain, fractures, stooped posture", "Calcium-rich foods, Dairy, Almonds", "Increase vitamin D, Weight-bearing exercise"),
        ("Thyroid Disorder", "weight fluctuations, fatigue, mood swings", "Iodine-rich foods, Seaweed, Dairy", "Regular thyroid checkups, Reduce stress"),
        ("Gastritis", "stomach pain, bloating, nausea", "Probiotics, Yogurt, Ginger, Bananas", "Avoid spicy foods, Eat small meals"),
        ("Peptic Ulcer", "burning stomach pain, bloating, nausea", "Cabbage, Honey, Licorice", "Avoid NSAIDs, Reduce stress"),
        ("Depression", "persistent sadness, loss of interest, fatigue", "Omega-3s, Dark chocolate, Nuts", "Regular exercise, Practice mindfulness"),
        ("Anxiety", "excessive worry, rapid heartbeat, restlessness", "Green tea, Dark chocolate, Nuts", "Meditation, Deep breathing exercises"),
        ("Allergies", "sneezing, itching, runny nose", "Honey, Vitamin C-rich foods, Turmeric", "Avoid allergens, Use air purifiers"),
        ("Flu", "fever, cough, body ache", "Citrus fruits, Ginger tea, Honey", "Stay hydrated, Get enough rest"),
        ("Tuberculosis", "persistent cough, fever, night sweats", "Protein-rich diet, Leafy greens, Garlic", "Complete medication course, Improve ventilation"),
        ("Pneumonia", "chest pain, cough, fever", "Vitamin C-rich foods, Garlic, Broccoli", "Quit smoking, Stay warm"),
        ("Skin Infection", "redness, itching, swelling", "Turmeric, Aloe vera, Omega-3 foods", "Maintain hygiene, Avoid harsh chemicals"),
        ("Constipation", "hard stools, infrequent bowel movements", "High-fiber foods, Prunes, Yogurt", "Increase water intake, Exercise regularly"),
        ("Food Poisoning", "nausea, vomiting, diarrhea", "Bananas, Rice, Applesauce, Toast (BRAT diet)", "Stay hydrated, Avoid dairy temporarily"),
        ("UTI", "painful urination, frequent urination, blood in urine", "Cranberry juice, Probiotics, Garlic", "Stay hydrated, Maintain hygiene")
    ]
    for disease in diseases:
        insert_disease(*disease)


# Initialise the database at import time so the app also works with `flask run`
init_db()
load_disease_data()


# ─────────────────────────────────────────────
# PAGE ROUTES
# ─────────────────────────────────────────────
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/registration')
def registration_page():
    return render_template('registration.html')

@app.route('/question')
def question():
    return render_template('question.html')

@app.route('/dietplan')
def dietplan():
    return render_template('dietplan.html')

@app.route('/appointment')
def appointment():
    return render_template('appointment.html')

@app.route('/article')
def article():
    return render_template('article.html')

@app.route('/help')
def help_page():
    return render_template('help.html')

@app.route('/result')
def result():
    return render_template('result.html')

@app.route('/about')
def about():
    return render_template('about us.html')


# ─────────────────────────────────────────────
# USER AUTH API (CRUD)
# ─────────────────────────────────────────────
@app.route('/api/register', methods=['POST'])
def api_register():
    data = get_payload()
    fullname = as_str(data.get('fullname'))
    city = as_str(data.get('city'))
    contactno = as_str(data.get('contactno'))
    age_raw = as_str(data.get('age'))
    age = int(age_raw) if age_raw.isdigit() else None
    gender = as_str(data.get('gender'))
    email = as_str(data.get('email')).lower()
    password = as_str(data.get('password'))

    if not fullname or not email or not password:
        return jsonify({'success': False, 'message': 'Required fields missing.'}), 400
    if len(password) < 8:
        return jsonify({'success': False, 'message': 'Password must be at least 8 characters.'}), 400

    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO users (fullname, city, contactno, age, gender, email, password) VALUES (?,?,?,?,?,?,?)',
            (fullname, city, contactno, age, gender, email, generate_password_hash(password))
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Registration successful!'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Email already registered.'}), 409
    finally:
        conn.close()


@app.route('/api/login', methods=['POST'])
def api_login():
    data = get_payload()
    email = as_str(data.get('email')).lower()
    password = as_str(data.get('password'))

    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password are required.'}), 400

    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()

    valid = False
    if user:
        stored = user['password']
        if is_password_hash(stored):
            valid = check_password_hash(stored, password)
        elif stored == password:
            # Legacy plaintext password: accept once and upgrade to a hash
            valid = True
            conn.execute('UPDATE users SET password=? WHERE id=?',
                         (generate_password_hash(password), user['id']))
            conn.commit()
    conn.close()

    if valid:
        session['user_id'] = user['id']
        session['user_email'] = user['email']
        session['user_name'] = user['fullname']
        return jsonify({'success': True, 'name': user['fullname'], 'email': user['email'],
                        'message': 'Login successful!'})
    return jsonify({'success': False, 'message': 'Invalid email or password.'}), 401


@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True})


@app.route('/api/users', methods=['GET'])
def api_get_users():
    conn = get_db()
    users = conn.execute('SELECT id, fullname, city, contactno, age, gender, email FROM users').fetchall()
    conn.close()
    return jsonify([dict(u) for u in users])


@app.route('/api/users/<int:user_id>', methods=['PUT'])
def api_update_user(user_id):
    data = get_payload()
    conn = get_db()
    cur = conn.execute(
        'UPDATE users SET fullname=?, city=?, contactno=?, age=?, gender=? WHERE id=?',
        (data.get('fullname'), data.get('city'), data.get('contactno'), data.get('age'), data.get('gender'), user_id)
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
    return jsonify({'success': True, 'message': 'User updated.'})


@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def api_delete_user(user_id):
    conn = get_db()
    cur = conn.execute('DELETE FROM users WHERE id=?', (user_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({'success': False, 'message': 'User not found.'}), 404
    return jsonify({'success': True, 'message': 'User deleted.'})


# ─────────────────────────────────────────────
# APPOINTMENT CRUD API
# ─────────────────────────────────────────────
@app.route('/api/appointments', methods=['GET'])
def api_get_appointments():
    email = as_str(request.args.get('email')).lower()
    conn = get_db()
    if email:
        rows = conn.execute(
            'SELECT * FROM appointments WHERE LOWER(email)=? ORDER BY created_at DESC, id DESC', (email,)
        ).fetchall()
    else:
        rows = conn.execute('SELECT * FROM appointments ORDER BY created_at DESC, id DESC').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/appointments', methods=['POST'])
def api_book_appointment():
    data = get_payload()
    fullname = as_str(data.get('fullname'))
    email = as_str(data.get('email')).lower()
    phone = as_str(data.get('phone'))
    appointment_date = as_str(data.get('appointment_date'))
    doctor = as_str(data.get('doctor'))

    if not fullname or not email or not appointment_date or not doctor:
        return jsonify({'success': False, 'message': 'Required fields missing.'}), 400

    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO appointments (fullname, email, phone, appointment_date, doctor) VALUES (?,?,?,?,?)',
        (fullname, email, phone, appointment_date, doctor)
    )
    conn.commit()
    appointment_id = cursor.lastrowid
    conn.close()
    return jsonify({'success': True, 'message': 'Appointment booked successfully!', 'id': appointment_id})


@app.route('/api/appointments/<int:apt_id>', methods=['PUT'])
def api_update_appointment(apt_id):
    data = get_payload()
    conn = get_db()
    cur = conn.execute(
        'UPDATE appointments SET fullname=?, email=?, phone=?, appointment_date=?, doctor=?, status=? WHERE id=?',
        (data.get('fullname'), data.get('email'), data.get('phone'),
         data.get('appointment_date'), data.get('doctor'), data.get('status', 'Pending'), apt_id)
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({'success': False, 'message': 'Appointment not found.'}), 404
    return jsonify({'success': True, 'message': 'Appointment updated.'})


@app.route('/api/appointments/<int:apt_id>', methods=['DELETE'])
def api_delete_appointment(apt_id):
    conn = get_db()
    cur = conn.execute('DELETE FROM appointments WHERE id=?', (apt_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({'success': False, 'message': 'Appointment not found.'}), 404
    return jsonify({'success': True, 'message': 'Appointment cancelled.'})


# ─────────────────────────────────────────────
# DISEASE PREDICTION
# ─────────────────────────────────────────────
@app.route('/api/symptoms', methods=['GET'])
def api_get_symptoms():
    """All distinct symptoms known to the prediction engine (drives the symptom checker UI)."""
    conn = get_db()
    rows = conn.execute('SELECT symptoms FROM diseases').fetchall()
    conn.close()
    symptoms = sorted({s.lower() for r in rows for s in split_list(r['symptoms'])})
    return jsonify(symptoms)


@app.route('/predict', methods=['POST'])
def predict():
    data = get_payload()
    raw = data.get('symptoms', '')
    if isinstance(raw, list):
        selected = {as_str(s).lower() for s in raw if as_str(s)}
    else:
        selected = {s.lower() for s in split_list(as_str(raw))}

    conn = get_db()
    diseases = conn.execute("SELECT name, symptoms, diet, lifestyle FROM diseases").fetchall()
    conn.close()

    best_match = None
    best_score = (0, 0.0)
    best_matched = []

    for disease in diseases:
        symptom_list = [s.lower() for s in split_list(disease['symptoms'])]
        matched = [s for s in symptom_list if s in selected]
        if not matched:
            continue
        # Rank by number of matching symptoms, then by how much of the disease profile is covered
        score = (len(matched), len(matched) / len(symptom_list))
        if score > best_score:
            best_score = score
            best_match = disease
            best_matched = matched

    if best_match:
        response = {
            "predictedDisease": best_match['name'],
            "dietPlan": split_list(best_match['diet']),
            "lifestyleChanges": split_list(best_match['lifestyle']),
            "matchedSymptoms": best_matched,
            "confidence": round(best_score[1] * 100)
        }
    else:
        response = {"predictedDisease": "No match found", "dietPlan": [], "lifestyleChanges": [],
                    "matchedSymptoms": [], "confidence": 0}

    return jsonify(response)


# ─────────────────────────────────────────────
# DISEASE CRUD API
# ─────────────────────────────────────────────
@app.route('/api/diseases', methods=['GET'])
def api_get_diseases():
    conn = get_db()
    rows = conn.execute('SELECT * FROM diseases').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/diseases', methods=['POST'])
def api_add_disease():
    data = get_payload()
    if not as_str(data.get('name')) or not as_str(data.get('symptoms')):
        return jsonify({'success': False, 'message': 'Name and symptoms are required.'}), 400
    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO diseases (name, symptoms, diet, lifestyle) VALUES (?,?,?,?)',
            (data.get('name'), data.get('symptoms'), data.get('diet'), data.get('lifestyle'))
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Disease added.'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Disease already exists.'}), 409
    finally:
        conn.close()


@app.route('/api/diseases/<int:disease_id>', methods=['PUT'])
def api_update_disease(disease_id):
    data = get_payload()
    conn = get_db()
    try:
        cur = conn.execute(
            'UPDATE diseases SET name=?, symptoms=?, diet=?, lifestyle=? WHERE id=?',
            (data.get('name'), data.get('symptoms'), data.get('diet'), data.get('lifestyle'), disease_id)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Another disease already has that name.'}), 409
    finally:
        conn.close()
    if cur.rowcount == 0:
        return jsonify({'success': False, 'message': 'Disease not found.'}), 404
    return jsonify({'success': True, 'message': 'Disease updated.'})


@app.route('/api/diseases/<int:disease_id>', methods=['DELETE'])
def api_delete_disease(disease_id):
    conn = get_db()
    cur = conn.execute('DELETE FROM diseases WHERE id=?', (disease_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({'success': False, 'message': 'Disease not found.'}), 404
    return jsonify({'success': True, 'message': 'Disease deleted.'})


if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', '1') == '1'
    app.run(debug=debug, port=int(os.environ.get('PORT', 5000)))
