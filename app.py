from flask import Flask, render_template, request, session, redirect, url_for
from flask_mysqldb import MySQL
import MySQLdb.cursors
from werkzeug.utils import secure_filename
import os
import re
import blockChain
import pickle
import pandas as pd
import numpy as np
from flask import send_from_directory

# Load trained model
rf_model = pickle.load(open("models/random_forest_model.pkl", "rb"))

# Load datasets
sym_des = pd.read_csv("models/datasets/symtoms_df.csv")
precautions = pd.read_csv("models/datasets/precautions_df.csv")
workout = pd.read_csv("models/datasets/workout_df.csv")
description = pd.read_csv("models/datasets/description.csv")
medications = pd.read_csv("models/datasets/medications.csv")
diets = pd.read_csv("models/datasets/diets.csv")

def helper(dis):
    # Normalize disease name for matching
    dis_normalized = dis.strip()
    
    desc_row = description[description['Disease'] == dis_normalized]['Description'].values
    desc = " ".join(desc_row) if len(desc_row) > 0 else "No description available for this condition."

    pre_df = precautions[precautions['Disease'] == dis_normalized][['Precaution_1', 'Precaution_2', 'Precaution_3', 'Precaution_4']]
    pre = pre_df.values.flatten().tolist() if not pre_df.empty else ["No specific precautions available."]

    med_row = medications[medications['Disease'] == dis_normalized]['Medication'].values
    med = med_row.tolist() if len(med_row) > 0 else ["Consult a doctor for medication."]
    
    die_row = diets[diets['Disease'] == dis_normalized]['Diet'].values
    die = die_row.tolist() if len(die_row) > 0 else ["Follow a balanced healthy diet."]
    
    workout_row = workout[workout['disease'] == dis_normalized]['workout'].values
    wrkout = workout_row.tolist() if len(workout_row) > 0 else ["Maintain regular light physical activity."]

    return desc, pre, med, die, wrkout


# Symptom dictionary & disease list
symptoms_dict = pickle.load(open("models/symptom_index.pkl","rb"))

def get_predicted_value(patient_symptoms):

    input_vector = np.zeros(len(symptoms_dict))

    for symptom in patient_symptoms:
        # Strip any whitespace to match the training data
        clean_symptom = symptom.strip()

        if clean_symptom in symptoms_dict:
            index = symptoms_dict[clean_symptom]
            input_vector[index] = 1

    print(f"Selected symptoms ({len(patient_symptoms)}):", patient_symptoms)
    print("Vector sum:", np.sum(input_vector))
    
    if np.sum(input_vector) == 0:
        return None
        
    prediction = rf_model.predict([input_vector])[0]

    return prediction
app = Flask(__name__)

app.secret_key = 'your secret key'
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'password'
app.config['MYSQL_DB'] = 'EHR'

mysql = MySQL(app)

# Configure upload folder and allowed extensions
UPLOAD_FOLDER = 'uploads'  # Make sure this folder exists
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')


@app.route('/index.html')
def home():
    return render_template("index.html")


@app.route('/doctor')
def doctor():
    return render_template('doctor.html')


@app.route('/patients')
def patients():
    return render_template('patients.html')


@app.route('/hospital')
def hospital():
    return render_template('hospital.html')


@app.route('/patients_home', methods=["POST", "GET"])
def patients_home():
    username = request.args.get('username') or session.get('username')
    msg = request.args.get('msg')
    return render_template("patients_home.html", username=username, msg=msg)


@app.route('/addEHR')
def addEHR():
    return render_template('addEHR.html')


@app.route('/book')
def book():
    return render_template('book.html')


# ---------------- Prediction Route (No session) ----------------
# ---------------- Prediction Route ----------------
@app.route('/predict', methods=['GET', 'POST'])
def predict():

    if request.method == 'POST':

        user_symptoms = request.form.getlist('symptoms')

        if not user_symptoms:
            return render_template(
                'predict.html',
                error="Please select at least one symptom.",
                symptoms_dict=symptoms_dict
            )

        try:

            # Get prediction from model
            predicted_disease = get_predicted_value(user_symptoms)
            
            if predicted_disease is None:
                return render_template(
                    'predict.html',
                    error="None of the selected symptoms were recognized by the model. Please search for symptoms from the dropdown list.",
                    symptoms_dict=symptoms_dict
                )

            print("Selected symptoms:", user_symptoms)
            print("Predicted disease:", predicted_disease)

            # Fetch disease details
            dis_desc, precautions_list, medications_list, diet_list, workout_list = helper(predicted_disease)

            diagnosis_report = f"""
            Based on the symptoms you selected, our AI model predicts that you may have {predicted_disease}.
            This is only an AI-based prediction. Please consult a medical professional.
            """

            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT username, email, phone FROM doctor LIMIT 3")
            doctors = cursor.fetchall()

            return render_template(
                'predict.html',
                predicted_disease=predicted_disease,
                diagnosis_report=diagnosis_report,
                dis_desc=dis_desc,
                precautions=precautions_list,
                medications=medications_list,
                diet=diet_list,
                workout=workout_list,
                doctors=doctors,
                symptoms_dict=symptoms_dict
            )

        except Exception as e:
            import traceback
            print("Prediction error:")
            traceback.print_exc()

            return render_template(
                'predict.html',
                error=f"Prediction error: {str(e)}",
                symptoms_dict=symptoms_dict
            )

    return render_template('predict.html', symptoms_dict=symptoms_dict)
@app.route('/blockchain')
def blockchain():
    return render_template('blockchain.html')


@app.route('/doctor_register')
def doctor_register():
    return render_template("doctorregister.html")


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/patientslogin', methods=["post", "get"])
def patientslogin():
    if request.method == "get":
        return f"The URL /data is accessed directly. Try going to '/form' to submit form"
    else:
        msg = ''
        username = request.form["username"]
        password = request.form["password"]
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM patientsdata WHERE username = %s AND password = %s', (username, password))
        account = cursor.fetchone()
        if account:
            session['logged'] = True
            session['id'] = account['id']
            session['username'] = account['username']
            # Redirect to home page
            return render_template('patients_home.html', username=username)
        else:
            msg = 'Incorrect username/password!'
        return render_template('patients.html', msg=msg)


@app.route("/patientsregister", methods=["post", "get"])
def patientsregister():
    if request.method == "get":
        return f"The URL /data is accessed directly. Try going to '/form' to submit form"
    else:
        msg = ''
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        phone = request.form['phone_number']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM patientsdata WHERE username = %s', ([username],))
        account = cursor.fetchone()
        if account:
            msg = 'Account already exists!'
            return render_template('patients.html', msg=msg)
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = 'Invalid email address!'
            return render_template('patients.html', msg=msg)
        elif not re.match(r'[A-Za-z0-9]+', username):
            msg = 'Username must contain only characters and numbers!'
            return render_template('patients.html', msg=msg)
        elif not username or not password or not email or not phone:
            msg = 'Please fill out the form!'
            return render_template('patients.html', msg=msg)
        else:

            cursor.execute('INSERT INTO patientsdata VALUES (NULL, %s, %s, %s, %s)',
                           (username, password, email, phone))
            mysql.connection.commit()
            msg = 'You have successfully registered!'
        return redirect(url_for('patients_home', msg=msg, username=username))


@app.route('/adddata', methods=['post', 'get'])
def adddata():
    if request.method == "get":
        return f"The URL /data is accessed directly. Try going to '/form' to submit form"
    else:
        msg = ''
        record_id = request.form['rid']
        patient_name = request.form['name']
        address = request.form['address']
        insurence_id = request.form['iid']
        phone = request.form['phone']
        text = record_id + patient_name + address + insurence_id + phone
        print(type(text))
        print(text)
        if len(text) < 1:
            return redirect(url_for('index'))
        try:
            make_proof = request.form['make_proof']
        except Exception:
            make_proof = False
        blockChain.write_block(text, make_proof)

        if not record_id or not patient_name or not address or not insurence_id or not phone:
            msg = 'Please Fill All the Fields'
            return render_template('addEHR.html', msg=msg)
        else:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute('INSERT INTO record VALUES (NULL, %s, %s, %s, %s, %s)',
                           (record_id, patient_name, address, insurence_id, phone))
            mysql.connection.commit()
            msg = 'Data Successfully stored into Block chain'
        return render_template('blockchain.html', msg=msg)


@app.route('/check', methods=['POST'])
def integrity():
    results = blockChain.check_blocks_integrity()
    if request.method == 'POST':
        return render_template('blockchain.html', results=results)
    return redirect(url_for('patients_home'))


@app.route('/mining', methods=['POST'])
def mining():
    if request.method == 'POST':
        max_index = int(blockChain.get_next_block())

        for i in range(2, max_index):
            blockChain.get_POW(i)
        return render_template('blockchain.html', querry=max_index)
    return redirect(url_for('patients_home'))


@app.route('/bookdata', methods=['POST', 'GET'])
def book_data():
    if request.method == "GET":
        return "The URL /bookdata is accessed directly. Try going to '/form' to submit form"
    else:
        msg = ''
        username = request.form.get('name')
        age = request.form.get('age')
        temperature = request.form.get('temp')
        time_val = request.form.get('time')
        patient_id = request.form.get('patid')
        file = request.files.get('report')  # File input field named 'report'

        # Check for empty fields
        if not username or not age or not temperature or not time_val or not patient_id:
            msg = 'Please Fill All the Fields'
            return render_template('book.html', msg=msg)

        # Handle file upload
        file_path = None
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
        elif file:
            msg = 'File type not allowed. Upload PDF or Word document only.'
            return render_template('book.html', msg=msg)

        # Insert data into database (including file path)
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
                'INSERT INTO bookdata (username, age, temperature, time, pat_id, report_file) VALUES (%s, %s, %s, %s, %s, %s)',
            (username, age, temperature, time_val, patient_id, filename)
        )

        mysql.connection.commit()
        msg = 'Data successfully stored into Blockchain'
        return render_template('patients_home.html', msg=msg)

@app.route('/add_prescription', methods=['GET', 'POST'])
def add_prescription():
    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        doctor_name = request.form.get('doctor_name')
        diagnosis = request.form.get('diagnosis')
        medicines = request.form.get('medicines')
        dosage = request.form.get('dosage')
        advice = request.form.get('advice')

        # Validate
        if not patient_id or not doctor_name or not medicines:
            msg = "Please fill all required fields (Patient ID, Doctor Name, Medicines)"
            return render_template('add_prescription.html', msg=msg)

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("""
            INSERT INTO prescription (patient_id, doctor_name, diagnosis, medicines, dosage, advice)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (patient_id, doctor_name, diagnosis, medicines, dosage, advice))
        mysql.connection.commit()
        cursor.close()

        msg = "Prescription added successfully!"
        return render_template('add_prescription.html', msg=msg)

    return render_template('add_prescription.html')

@app.route('/view_prescription', methods=['GET', 'POST'])
def view_prescription():
    prescriptions = None
    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        if not patient_id:
            msg = "Please enter your Patient ID"
            return render_template('view_prescription.html', msg=msg)

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM prescription WHERE patient_id = %s ORDER BY date DESC', (patient_id,))
        prescriptions = cursor.fetchall()
        cursor.close()

        if not prescriptions:
            msg = "No prescriptions found for this Patient ID"
            return render_template('view_prescription.html', msg=msg)

        return render_template('view_prescription.html', prescriptions=prescriptions)

    return render_template('view_prescription.html')

@app.route('/doctorlogin', methods=['post', 'get'])
def doctorlogin():
    if request.method == "get":
        return f"The URL /data is accessed directly. Try going to '/form' to submit form"
    else:
        msg = ''
        username = request.form["username"]
        password = request.form["password"]
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM doctor WHERE username = %s AND password = %s', (username, password))
        account = cursor.fetchone()
        if account:
            session['logged'] = True
            session['id'] = account['id']
            session['username'] = account['username']
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("select * from bookdata")
            print("INN")
            data = cursor.fetchall()
            print(data)
            # Redirect to home page
            return render_template('doctorhome.html', data=data, username=username)

        else:
            msg = 'Incorrect username/password!'
        return render_template('doctor.html', msg=msg)


@app.route('/dregister', methods=['post', 'get'])
def docregister():
    if request.method == "get":
        return f"The URL /data is accessed directly. Try going to '/form' to submit form"
    else:
        msg = ''
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        phone = request.form['phone']
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM doctor WHERE username = %s', ([username],))
        account = cursor.fetchone()
        if account:
            msg = 'Account already exists!'
            return render_template('doctor.html', msg=msg)
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = 'Invalid email address!'
            return render_template('doctor.html', msg=msg)
        elif not re.match(r'[A-Za-z0-9]+', username):
            msg = 'Username must contain only characters and numbers!'
            return render_template('doctor.html', msg=msg)
        elif not username or not password or not email or not phone:
            msg = 'Please fill out the form!'
            return render_template('doctor.html', msg=msg)
        else:

            cursor.execute('INSERT INTO doctor VALUES (NULL, %s, %s, %s, %s)',
                           (username, password, email, phone))
            mysql.connection.commit()
            msg = 'You have successfully registered!'
        return render_template('doctor.html', msg=msg, username=username)

@app.route('/hospital_register', methods=['GET', 'POST'])
def hospital_register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        phone = request.form['phone']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM hospital WHERE email = %s', (email,))
        existing = cursor.fetchone()
        if existing:
            msg = "Hospital already registered!"
            return render_template('hospital.html', msg=msg, tab="register")

        cursor.execute(
            'INSERT INTO hospital (name, email, password, phone) VALUES (%s, %s, %s, %s)',
            (name, email, password, phone)
        )
        mysql.connection.commit()
        msg = "Hospital registered successfully! Please login now."
        return render_template('hospital.html', msg=msg, tab="login")

    return render_template('hospital.html', tab="register")


@app.route('/hospital_login', methods=['GET', 'POST'])
def hospital_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM hospital WHERE email=%s AND password=%s', (email, password))
        hospital = cursor.fetchone()

        if hospital:
            session['hospital_logged'] = True
            session['hospital_id'] = hospital['id']
            session['hospital_name'] = hospital['name']
            return redirect(url_for('hospital_dashboard'))
        else:
            msg = "Incorrect email or password"
            return render_template('hospital.html', msg=msg, tab="login")

    return render_template('hospital.html', tab="login")


@app.route('/hospital_dashboard', methods=['GET', 'POST'])
def hospital_dashboard():
    patient_data = None
    patient_id = None
    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        if patient_id:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            # Join bookdata with prescription to get doctor and prescription details
            query = """
                SELECT b.*, p.doctor_name, p.medicines, p.advice, p.date as prescription_date
                FROM bookdata b
                LEFT JOIN prescription p ON b.pat_id = p.patient_id
                WHERE b.pat_id = %s
                ORDER BY b.time DESC, p.date DESC
            """
            cursor.execute(query, (patient_id,))
            patient_data = cursor.fetchall()
    return render_template('hospital_dashboard.html', patient_data=patient_data, patient_id=patient_id)

@app.route('/submit', methods=['POST'])
def submit():
    username = request.form.get('username')
    age = request.form.get('age')
    temperature = request.form.get('temperature')
    time_val = request.form.get('time')
    patient_id = request.form.get('pat_id')
    file = request.files.get('report')

    report_filename = None
    if file and file.filename != '':
        report_filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], report_filename))

    cursor = mysql.connection.cursor()
    cursor.execute("""
        INSERT INTO bookdata (username, age, temperature, time, pat_id, report_file)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (username, age, temperature, time_val, patient_id, report_filename))
    mysql.connection.commit()
    cursor.close()

    return "Booking submitted successfully!"

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=False)

@app.route('/view/<filename>')
def view_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Route to DOWNLOAD file
@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)
