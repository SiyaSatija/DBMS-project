from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = "hospital_secret_key"

# Database Configuration
db_config = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'siya',  # UPDATE THIS WITH YOUR MYSQL PASSWORD
    'database': 'hospital_db'
}

def get_db_connection():
    """Establish and return a database connection."""
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

# --- HOMEPAGE ---
@app.route('/')
def index():
    return render_template('index.html')

# --- PATIENT CRUD ---

@app.route('/patients')
def view_patients():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Patient")
        patients = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('patients.html', patients=patients)
    return "Database connection failed", 500

@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        p_id = request.form['patient_id']
        name = request.form['name']
        sex = request.form['sex']
        age = request.form['age']
        disease = request.form['disease']
        address = request.form['address']
        adm_date = request.form['date_of_admission']
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                query = "INSERT INTO Patient (patient_id, name, sex, age, disease, address, date_of_admission) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                cursor.execute(query, (p_id, name, sex, age, disease, address, adm_date))
                conn.commit()
                cursor.close()
                conn.close()
                return redirect(url_for('view_patients'))
            except Error as e:
                return f"Error: {e}"
    return render_template('add_patient.html')

@app.route('/edit_patient/<int:id>', methods=['GET', 'POST'])
def edit_patient(id):
    conn = get_db_connection()
    if not conn:
        return "Database connection failed", 500
    
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        disease = request.form['disease']
        
        query = "UPDATE Patient SET name=%s, age=%s, disease=%s WHERE patient_id=%s"
        cursor.execute(query, (name, age, disease, id))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('view_patients'))
    
    cursor.execute("SELECT * FROM Patient WHERE patient_id = %s", (id,))
    patient = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('edit_patient.html', patient=patient)

@app.route('/search_patient', methods=['GET', 'POST'])
def search_patient():
    patients = []
    search_query = ""
    if request.method == 'POST':
        search_query = request.form['query']
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            # Universal search across multiple columns
            query = """
                SELECT * FROM Patient 
                WHERE name LIKE %s 
                OR CAST(patient_id AS CHAR) LIKE %s 
                OR disease LIKE %s 
                OR address LIKE %s
                OR sex LIKE %s
            """
            like_val = f"%{search_query}%"
            cursor.execute(query, (like_val, like_val, like_val, like_val, like_val))
            patients = cursor.fetchall()
            cursor.close()
            conn.close()
    return render_template('search_patient.html', patients=patients, query=search_query)

@app.route('/delete_patient/<int:id>')
def delete_patient(id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Patient WHERE patient_id = %s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
    return redirect(url_for('view_patients'))

@app.route('/search_staff', methods=['GET', 'POST'])
def search_staff():
    staff_members = []
    search_query = ""
    if request.method == 'POST':
        search_query = request.form['query']
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            # Universal search across Staff columns
            query = """
                SELECT * FROM Staff 
                WHERE name LIKE %s 
                OR CAST(staff_id AS CHAR) LIKE %s 
                OR designation LIKE %s 
                OR qualification LIKE %s
                OR gender LIKE %s
            """
            like_val = f"%{search_query}%"
            cursor.execute(query, (like_val, like_val, like_val, like_val, like_val))
            staff_members = cursor.fetchall()
            cursor.close()
            conn.close()
    return render_template('search_staff.html', staff_members=staff_members, query=search_query)

# --- DOCTOR BY DEPT ---

@app.route('/doctors_by_dept', methods=['GET', 'POST'])
def doctors_by_dept():
    doctors = []
    dept_id = None
    if request.method == 'POST':
        dept_id = request.form['dept_id']
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT S.name, D.specialization 
                FROM Staff S 
                JOIN Doctor D ON S.staff_id = D.doctor_id 
                WHERE S.dept_id = %s
            """
            cursor.execute(query, (dept_id,))
            doctors = cursor.fetchall()
            cursor.close()
            conn.close()
    return render_template('doctor_by_dept.html', doctors=doctors, dept_id=dept_id)

# --- PATIENT TEST HISTORY ---

@app.route('/test_history', methods=['GET', 'POST'])
def test_history():
    history = []
    p_id = None
    if request.method == 'POST':
        p_id = request.form['patient_id']
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT T.test_name, CT.result, CT.test_date 
                FROM Conducts_Test CT 
                JOIN Test T ON CT.test_id = T.test_id 
                WHERE CT.patient_id = %s
            """
            cursor.execute(query, (p_id,))
            history = cursor.fetchall()
            cursor.close()
            conn.close()
    return render_template('test_history.html', history=history, p_id=p_id)

# --- STAFF MANAGEMENT ---

@app.route('/staff')
def view_staff():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Staff")
        staff_members = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('staff.html', staff_members=staff_members)
    return "Database connection failed", 500

@app.route('/add_staff', methods=['GET', 'POST'])
def add_staff():
    if request.method == 'POST':
        s_id = request.form['staff_id']
        name = request.form['name']
        address = request.form['address']
        qual = request.form['qualification']
        doj = request.form['date_of_joining']
        salary = request.form['salary']
        gender = request.form['gender']
        desig = request.form['designation']
        dept_id = request.form['dept_id']
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            query = "INSERT INTO Staff (staff_id, name, address, qualification, date_of_joining, salary, gender, designation, dept_id) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(query, (s_id, name, address, qual, doj, salary, gender, desig, dept_id))
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for('view_staff'))
    return render_template('add_staff.html')

@app.route('/edit_staff/<int:id>', methods=['GET', 'POST'])
def edit_staff(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        name = request.form['name']
        desig = request.form['designation']
        salary = request.form['salary']
        
        query = "UPDATE Staff SET name=%s, designation=%s, salary=%s WHERE staff_id=%s"
        cursor.execute(query, (name, desig, salary, id))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('view_staff'))
    
    cursor.execute("SELECT * FROM Staff WHERE staff_id = %s", (id,))
    staff = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('edit_staff.html', staff=staff)

@app.route('/delete_staff/<int:id>')
def delete_staff(id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Staff WHERE staff_id = %s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
    return redirect(url_for('view_staff'))

# --- WARD MANAGEMENT ---

@app.route('/wards')
def view_wards():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Ward")
        wards = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('wards.html', wards=wards)
    return "Database connection failed", 500

@app.route('/add_ward', methods=['GET', 'POST'])
def add_ward():
    if request.method == 'POST':
        w_no = request.form['ward_no']
        w_type = request.form['ward_type']
        floor = request.form['floor_no']
        capacity = request.form['ward_capacity']
        status = request.form['status']
        dept_id = request.form['dept_id']
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            query = "INSERT INTO Ward (ward_no, ward_type, floor_no, ward_capacity, status, dept_id) VALUES (%s, %s, %s, %s, %s, %s)"
            cursor.execute(query, (w_no, w_type, floor, capacity, status, dept_id))
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for('view_wards'))
    return render_template('add_ward.html')

@app.route('/edit_ward/<int:id>', methods=['GET', 'POST'])
def edit_ward(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        w_type = request.form['ward_type']
        status = request.form['status']
        capacity = request.form['ward_capacity']
        
        query = "UPDATE Ward SET ward_type=%s, status=%s, ward_capacity=%s WHERE ward_no=%s"
        cursor.execute(query, (w_type, status, capacity, id))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('view_wards'))
    
    cursor.execute("SELECT * FROM Ward WHERE ward_no = %s", (id,))
    ward = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('edit_ward.html', ward=ward)

@app.route('/delete_ward/<int:id>')
def delete_ward(id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Ward WHERE ward_no = %s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
    return redirect(url_for('view_wards'))

if __name__ == '__main__':
    app.run(debug=True)
