from flask import Flask, request, jsonify, render_template, session
import sqlite3
import os

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'curebydiet_secret_key_2024'

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'health.db')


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


# ─────────────────────────────────────────────
# USER AUTH API (CRUD)
# ─────────────────────────────────────────────
@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    fullname = data.get('fullname', '').strip()
    city = data.get('city', '').strip()
    contactno = data.get('contactno', '').strip()
    age = data.get('age', '')
    gender = data.get('gender', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()

    if not fullname or not email or not password:
        return jsonify({'success': False, 'message': 'Required fields missing.'}), 400

    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO users (fullname, city, contactno, age, gender, email, password) VALUES (?,?,?,?,?,?,?)',
            (fullname, city, contactno, age, gender, email, password)
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Registration successful!'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Email already registered.'}), 409
    finally:
        conn.close()


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()

    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE email=? AND password=?', (email, password)
    ).fetchone()
    conn.close()

    if user:
        session['user_id'] = user['id']
        session['user_email'] = user['email']
        session['user_name'] = user['fullname']
        return jsonify({'success': True, 'name': user['fullname'], 'message': 'Login successful!'})
    else:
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
    data = request.get_json()
    conn = get_db()
    conn.execute(
        'UPDATE users SET fullname=?, city=?, contactno=?, age=?, gender=? WHERE id=?',
        (data.get('fullname'), data.get('city'), data.get('contactno'), data.get('age'), data.get('gender'), user_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'User updated.'})


@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def api_delete_user(user_id):
    conn = get_db()
    conn.execute('DELETE FROM users WHERE id=?', (user_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'User deleted.'})


# ─────────────────────────────────────────────
# APPOINTMENT CRUD API
# ─────────────────────────────────────────────
@app.route('/api/appointments', methods=['GET'])
def api_get_appointments():
    conn = get_db()
    rows = conn.execute('SELECT * FROM appointments ORDER BY created_at DESC').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/appointments', methods=['POST'])
def api_book_appointment():
    data = request.get_json()
    fullname = data.get('fullname', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    appointment_date = data.get('appointment_date', '').strip()
    doctor = data.get('doctor', '').strip()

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
    data = request.get_json()
    conn = get_db()
    conn.execute(
        'UPDATE appointments SET fullname=?, email=?, phone=?, appointment_date=?, doctor=?, status=? WHERE id=?',
        (data.get('fullname'), data.get('email'), data.get('phone'),
         data.get('appointment_date'), data.get('doctor'), data.get('status', 'Pending'), apt_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Appointment updated.'})


@app.route('/api/appointments/<int:apt_id>', methods=['DELETE'])
def api_delete_appointment(apt_id):
    conn = get_db()
    conn.execute('DELETE FROM appointments WHERE id=?', (apt_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Appointment cancelled.'})


# ─────────────────────────────────────────────
# DISEASE PREDICTION
# ─────────────────────────────────────────────
@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    print("Received symptoms:", data)

    user_symptoms = data.get('symptoms', '').lower()

    conn = get_db()
    diseases = conn.execute("SELECT name, symptoms, diet, lifestyle FROM diseases").fetchall()
    conn.close()

    best_match = None
    max_symptom_matches = 0

    for disease in diseases:
        symptom_list = disease['symptoms'].lower().split(', ')
        match_count = sum(1 for symptom in symptom_list if symptom in user_symptoms)
        if match_count > max_symptom_matches:
            max_symptom_matches = match_count
            best_match = disease

    if best_match:
        response = {
            "predictedDisease": best_match['name'],
            "dietPlan": best_match['diet'].split(', '),
            "lifestyleChanges": best_match['lifestyle'].split(', ')
        }
    else:
        response = {"predictedDisease": "No match found", "dietPlan": [], "lifestyleChanges": []}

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
    data = request.get_json()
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
    data = request.get_json()
    conn = get_db()
    conn.execute(
        'UPDATE diseases SET name=?, symptoms=?, diet=?, lifestyle=? WHERE id=?',
        (data.get('name'), data.get('symptoms'), data.get('diet'), data.get('lifestyle'), disease_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Disease updated.'})


@app.route('/api/diseases/<int:disease_id>', methods=['DELETE'])
def api_delete_disease(disease_id):
    conn = get_db()
    conn.execute('DELETE FROM diseases WHERE id=?', (disease_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Disease deleted.'})


if __name__ == '__main__':
    init_db()
    load_disease_data()
    app.run(debug=True, port=5000)
