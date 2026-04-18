import mysql.connector
from mysql.connector import Error

config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'siya'
}

def setup_all():
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        # 1. Create and Use Database
        cursor.execute("CREATE DATABASE IF NOT EXISTS hospital_db")
        cursor.execute("USE hospital_db")
        
        # 2. Create Tables
        tables = [
            "CREATE TABLE IF NOT EXISTS Department (dept_id INT PRIMARY KEY, dept_name VARCHAR(100), head_of_department VARCHAR(100), location VARCHAR(100))",
            "CREATE TABLE IF NOT EXISTS Department_Contact (dept_id INT, contact_no VARCHAR(20), PRIMARY KEY (dept_id, contact_no), FOREIGN KEY (dept_id) REFERENCES Department(dept_id))",
            "CREATE TABLE IF NOT EXISTS Staff (staff_id INT PRIMARY KEY, name VARCHAR(100), address VARCHAR(200), qualification VARCHAR(100), date_of_joining DATE, salary DECIMAL(10,2), gender VARCHAR(10), designation VARCHAR(50), dept_id INT, FOREIGN KEY (dept_id) REFERENCES Department(dept_id))",
            "CREATE TABLE IF NOT EXISTS Staff_Contact (staff_id INT, contact_no VARCHAR(20), PRIMARY KEY (staff_id, contact_no), FOREIGN KEY (staff_id) REFERENCES Staff(staff_id))",
            "CREATE TABLE IF NOT EXISTS Doctor (doctor_id INT PRIMARY KEY, specialization VARCHAR(100), experience INT, registration_no VARCHAR(50), FOREIGN KEY (doctor_id) REFERENCES Staff(staff_id))",
            "CREATE TABLE IF NOT EXISTS Nurse (nurse_id INT PRIMARY KEY, shift VARCHAR(20), experience INT, FOREIGN KEY (nurse_id) REFERENCES Staff(staff_id))",
            "CREATE TABLE IF NOT EXISTS Patient (patient_id INT PRIMARY KEY, name VARCHAR(100), sex VARCHAR(10), age INT, disease VARCHAR(100), address VARCHAR(200), date_of_admission DATE, date_of_discharge DATE)",
            "CREATE TABLE IF NOT EXISTS Patient_Contact (patient_id INT, contact_no VARCHAR(20), PRIMARY KEY (patient_id, contact_no), FOREIGN KEY (patient_id) REFERENCES Patient(patient_id))",
            "CREATE TABLE IF NOT EXISTS Ward (ward_no INT PRIMARY KEY, ward_type VARCHAR(50), floor_no INT, ward_capacity INT, status VARCHAR(20), dept_id INT, FOREIGN KEY (dept_id) REFERENCES Department(dept_id))",
            "CREATE TABLE IF NOT EXISTS Test (test_id INT PRIMARY KEY, test_name VARCHAR(100), test_type VARCHAR(50), description VARCHAR(200), charges DECIMAL(10,2))",
            "CREATE TABLE IF NOT EXISTS Treats (doctor_id INT, patient_id INT, PRIMARY KEY (doctor_id, patient_id), FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id), FOREIGN KEY (patient_id) REFERENCES Patient(patient_id))",
            "CREATE TABLE IF NOT EXISTS Attends (nurse_id INT, patient_id INT, PRIMARY KEY (nurse_id, patient_id), FOREIGN KEY (nurse_id) REFERENCES Nurse(nurse_id), FOREIGN KEY (patient_id) REFERENCES Patient(patient_id))",
            "CREATE TABLE IF NOT EXISTS Admitted_In (patient_id INT, ward_no INT, PRIMARY KEY (patient_id), FOREIGN KEY (patient_id) REFERENCES Patient(patient_id), FOREIGN KEY (ward_no) REFERENCES Ward(ward_no))",
            "CREATE TABLE IF NOT EXISTS Conducts_Test (doctor_id INT, patient_id INT, test_id INT, test_date DATE, result VARCHAR(100), PRIMARY KEY (doctor_id, patient_id, test_id), FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id), FOREIGN KEY (patient_id) REFERENCES Patient(patient_id), FOREIGN KEY (test_id) REFERENCES Test(test_id))"
        ]
        for sql in tables:
            cursor.execute(sql)

        # 3. Insert All Sample Data
        sample_data = [
            "INSERT IGNORE INTO Department VALUES (1, 'Cardiology', 'Dr. Mehta', 'Block A'), (2, 'Neurology', 'Dr. Verma', 'Block B'), (3, 'Orthopedics', 'Dr. Singh', 'Block C'), (4, 'Pediatrics', 'Dr. Kapoor', 'Block D'), (5, 'Dermatology', 'Dr. Khan', 'Block E')",
            "INSERT IGNORE INTO Department_Contact VALUES (1, '0111111111'), (2, '0222222222'), (3, '0333333333'), (4, '0444444444'), (5, '0555555555')",
            "INSERT IGNORE INTO Staff VALUES (1, 'Siya Satija', 'Delhi', 'MBBS', '2020-01-10', 80000, 'F', 'Doctor', 1), (2, 'Tiya Chaudhary', 'Noida', 'MBBS', '2019-03-15', 85000, 'F', 'Doctor', 2), (3, 'Saksham Sharma', 'Gurgaon', 'MBBS', '2018-06-20', 90000, 'M', 'Doctor', 3), (4, 'Suhana Sahini', 'Delhi', 'Nursing', '2021-07-01', 40000, 'F', 'Nurse', 1), (5, 'Varun Singh', 'Noida', 'Nursing', '2022-02-11', 42000, 'M', 'Nurse', 2)",
            "INSERT IGNORE INTO Staff_Contact VALUES (1, '9999911111'), (2, '9999922222'), (3, '9999933333'), (4, '9999944444'), (5, '9999955555')",
            "INSERT IGNORE INTO Doctor VALUES (1, 'Cardiologist', 5, 'REG101'), (2, 'Neurologist', 6, 'REG102'), (3, 'Orthopedic', 8, 'REG103'), (6, 'Pediatrician', 4, 'REG104'), (7, 'Dermatologist', 3, 'REG105')",
            "INSERT IGNORE INTO Nurse VALUES (4, 'Day', 2), (5, 'Night', 3), (8, 'Day', 1), (9, 'Night', 2), (10, 'Day', 4)",
            "INSERT IGNORE INTO Patient VALUES (101, 'Siya Satija', 'F', 20, 'Heart Issue', 'Delhi', '2026-04-01', NULL), (102, 'Tiya Chaudhary', 'F', 21, 'Migraine', 'Noida', '2026-04-02', NULL), (103, 'Saksham Sharma', 'M', 22, 'Fracture', 'Gurgaon', '2026-04-03', NULL), (104, 'Suhana Sahini', 'F', 19, 'Skin Allergy', 'Delhi', '2026-04-04', NULL), (105, 'Varun Singh', 'M', 23, 'Fever', 'Noida', '2026-04-05', NULL)",
            "INSERT IGNORE INTO Patient_Contact VALUES (101, '8888811111'), (102, '8888822222'), (103, '8888833333'), (104, '8888844444'), (105, '8888855555')",
            "INSERT IGNORE INTO Ward VALUES (1, 'ICU', 1, 10, 'Available', 1), (2, 'General', 2, 20, 'Available', 2), (3, 'Emergency', 1, 15, 'Full', 3), (4, 'Pediatric', 3, 12, 'Available', 4), (5, 'Skin Care', 2, 10, 'Available', 5)",
            "INSERT IGNORE INTO Test VALUES (201, 'ECG', 'Heart', 'Heart activity test', 500), (202, 'MRI', 'Brain', 'Brain scan', 2000), (203, 'X-Ray', 'Bone', 'Bone imaging', 800), (204, 'Blood Test', 'General', 'Blood analysis', 300), (205, 'Allergy Test', 'Skin', 'Allergy check', 600)",
            "INSERT IGNORE INTO Treats VALUES (1, 101), (2, 102), (3, 103), (1, 104), (2, 105)",
            "INSERT IGNORE INTO Attends VALUES (4, 101), (5, 102), (4, 103), (5, 104), (4, 105)",
            "INSERT IGNORE INTO Admitted_In VALUES (101, 1), (102, 2), (103, 3), (104, 4), (105, 5)",
            "INSERT IGNORE INTO Conducts_Test VALUES (1, 101, 201, '2026-04-10', 'Normal'), (2, 102, 202, '2026-04-11', 'Mild Issue'), (3, 103, 203, '2026-04-12', 'Fracture Detected'), (1, 104, 205, '2026-04-13', 'Allergy Found'), (2, 105, 204, '2026-04-14', 'Normal')"
        ]
        
        print("Populating all tables with sample data...")
        for sql in sample_data:
            cursor.execute(sql)

        conn.commit()
        print("✅ Done! Your DBMS demo is now fully populated with data.")
        cursor.close()
        conn.close()

    except Error as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    setup_all()
