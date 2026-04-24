"""
database.py — SQLAlchemy instance + seed data
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()


def init_db(db):
    """Seed the database with sample data if empty."""
    from models import Patient, Doctor, Appointment, Medicine, Bill, LabOrder

    if Doctor.query.count() > 0:
        return  # Already seeded

    # ── DOCTORS ───────────────────────────────────────────
    doctors = [
        Doctor(first_name='Rahul',  last_name='Sharma',   specialization='Cardiology',
               qualification='MBBS, DM',       experience=15, phone='+91 99001 11111',
               availability='Available', shift='Morning'),
        Doctor(first_name='Anika',  last_name='Mehta',    specialization='Neurology',
               qualification='MBBS, MD, DM',   experience=12, phone='+91 99001 22222',
               availability='Available', shift='Full Day'),
        Doctor(first_name='Suresh', last_name='Joshi',    specialization='General Medicine',
               qualification='MBBS, MD',        experience=20, phone='+91 99001 33333',
               availability='On Leave', shift='Evening'),
        Doctor(first_name='Priya',  last_name='Agarwal',  specialization='Orthopedics',
               qualification='MBBS, MS Ortho', experience=8,  phone='+91 99001 44444',
               availability='Available', shift='Morning'),
        Doctor(first_name='Vijay',  last_name='Kulkarni', specialization='Pediatrics',
               qualification='MBBS, MD Peds',  experience=10, phone='+91 99001 55555',
               availability='Available', shift='Full Day'),
        Doctor(first_name='Nisha',  last_name='Reddy',    specialization='Dermatology',
               qualification='MBBS, MD Derm',  experience=6,  phone='+91 99001 66666',
               availability='Off-Duty', shift='Night'),
    ]
    db.session.add_all(doctors)
    db.session.flush()

    # ── PATIENTS ──────────────────────────────────────────
    patients = [
        Patient(first_name='Anjali', last_name='Verma',    age=45, gender='Female', blood_group='B+',
                phone='+91 98765 11111', department='Cardiology',       condition='Hypertension',
                doctor='Dr. Rahul Sharma',   status='Admitted',   address='Andheri, Mumbai'),
        Patient(first_name='Rohan',  last_name='Gupta',    age=32, gender='Male',   blood_group='O+',
                phone='+91 98765 22222', department='Neurology',         condition='Migraine',
                doctor='Dr. Anika Mehta',    status='Outpatient', address='Bandra, Mumbai'),
        Patient(first_name='Sunita', last_name='Patil',    age=60, gender='Female', blood_group='A-',
                phone='+91 98765 33333', department='General Medicine',  condition='Diabetes Type 2',
                doctor='Dr. Suresh Joshi',   status='Admitted',   address='Dadar, Mumbai'),
        Patient(first_name='Karan',  last_name='Singh',    age=28, gender='Male',   blood_group='AB+',
                phone='+91 98765 44444', department='Orthopedics',       condition='Fracture (Tibia)',
                doctor='Dr. Priya Agarwal',  status='Critical',   address='Pune'),
        Patient(first_name='Meera',  last_name='Nair',     age=52, gender='Female', blood_group='O-',
                phone='+91 98765 55555', department='Cardiology',        condition='Arrhythmia',
                doctor='Dr. Rahul Sharma',   status='Admitted',   address='Thane'),
        Patient(first_name='Arjun',  last_name='Desai',    age=7,  gender='Male',   blood_group='A+',
                phone='+91 98765 66666', department='Pediatrics',        condition='Asthma',
                doctor='Dr. Vijay Kulkarni', status='Outpatient', address='Vashi, Mumbai'),
        Patient(first_name='Pooja',  last_name='Iyer',     age=38, gender='Female', blood_group='B-',
                phone='+91 98765 77777', department='Neurology',         condition='Epilepsy',
                doctor='Dr. Anika Mehta',    status='Admitted',   address='Chembur, Mumbai'),
        Patient(first_name='Vikram', last_name='Malhotra', age=55, gender='Male',   blood_group='O+',
                phone='+91 98765 88888', department='Cardiology',        condition='Heart Failure',
                doctor='Dr. Rahul Sharma',   status='Critical',   address='Worli, Mumbai'),
        Patient(first_name='Deepa',  last_name='Rao',      age=42, gender='Female', blood_group='AB-',
                phone='+91 98765 99999', department='General Medicine',  condition='Thyroid Disorder',
                doctor='Dr. Suresh Joshi',   status='Discharged', address='Colaba, Mumbai'),
        Patient(first_name='Nikhil', last_name='Bhat',     age=19, gender='Male',   blood_group='B+',
                phone='+91 97654 00000', department='Orthopedics',       condition='Ligament Tear',
                doctor='Dr. Priya Agarwal',  status='Outpatient', address='Goregaon, Mumbai'),
    ]
    db.session.add_all(patients)
    db.session.flush()

    # ── APPOINTMENTS ──────────────────────────────────────
    today = date.today().isoformat()
    appointments = [
        Appointment(patient_name='Anjali Verma',    doctor_name='Dr. Rahul Sharma',
                    date=today, time='09:00', appt_type='Consultation', status='Scheduled', notes=''),
        Appointment(patient_name='Rohan Gupta',     doctor_name='Dr. Anika Mehta',
                    date=today, time='09:30', appt_type='Follow-up',    status='Completed', notes='BP improving'),
        Appointment(patient_name='Karan Singh',     doctor_name='Dr. Priya Agarwal',
                    date=today, time='10:00', appt_type='Surgery',      status='Scheduled', notes='Pre-op eval done'),
        Appointment(patient_name='Meera Nair',      doctor_name='Dr. Rahul Sharma',
                    date=today, time='11:00', appt_type='Consultation', status='Pending',   notes=''),
        Appointment(patient_name='Arjun Desai',     doctor_name='Dr. Vijay Kulkarni',
                    date=today, time='11:30', appt_type='Follow-up',    status='Scheduled', notes='Inhaler check'),
        Appointment(patient_name='Pooja Iyer',      doctor_name='Dr. Anika Mehta',
                    date=today, time='14:00', appt_type='Lab Review',   status='Scheduled', notes=''),
        Appointment(patient_name='Vikram Malhotra', doctor_name='Dr. Rahul Sharma',
                    date=today, time='16:00', appt_type='Emergency',    status='Completed', notes='Stable now'),
        Appointment(patient_name='Deepa Rao',       doctor_name='Dr. Suresh Joshi',
                    date=today, time='10:30', appt_type='Consultation', status='Pending',   notes=''),
    ]
    db.session.add_all(appointments)

    # ── MEDICINES ──────────────────────────────────────────
    medicines = [
        Medicine(name='Amoxicillin 500mg',  category='Antibiotic',   stock=14,  unit_price=8.5,  expiry_date='2027-06', manufacturer='Sun Pharma'),
        Medicine(name='Metformin 500mg',    category='Antidiabetic', stock=28,  unit_price=3.2,  expiry_date='2026-12', manufacturer='Cipla'),
        Medicine(name='Paracetamol 500mg',  category='Analgesic',    stock=5,   unit_price=1.5,  expiry_date='2026-08', manufacturer='Dr. Reddys'),
        Medicine(name='Atorvastatin 10mg',  category='Cardiac',      stock=62,  unit_price=12.0, expiry_date='2027-03', manufacturer='Zydus'),
        Medicine(name='Amlodipine 5mg',     category='Cardiac',      stock=85,  unit_price=7.5,  expiry_date='2027-09', manufacturer='Lupin'),
        Medicine(name='Vitamin D3 60K IU',  category='Vitamin',      stock=120, unit_price=22.0, expiry_date='2028-01', manufacturer='Mankind'),
        Medicine(name='Pantoprazole 40mg',  category='Analgesic',    stock=45,  unit_price=5.0,  expiry_date='2026-11', manufacturer='Alkem'),
    ]
    db.session.add_all(medicines)

    # ── BILLS ─────────────────────────────────────────────
    bills = [
        Bill(patient_name='Anjali Verma',    date='2026-03-10', services='Consultation, ECG',
             amount=1800,  status='Paid',    payment_mode='Card'),
        Bill(patient_name='Rohan Gupta',     date='2026-03-12', services='Consultation',
             amount=800,   status='Paid',    payment_mode='UPI'),
        Bill(patient_name='Karan Singh',     date='2026-03-15', services='Surgery, Lab, Stay',
             amount=48000, status='Pending', payment_mode='Insurance'),
        Bill(patient_name='Meera Nair',      date='2026-03-16', services='Consultation, Medicines',
             amount=2200,  status='Pending', payment_mode='Cash'),
        Bill(patient_name='Vikram Malhotra', date='2026-03-10', services='Emergency, ICU (3 days)',
             amount=32000, status='Overdue', payment_mode='Insurance'),
        Bill(patient_name='Deepa Rao',       date='2026-03-08', services='Thyroid Panel, Consult',
             amount=3200,  status='Paid',    payment_mode='UPI'),
    ]
    db.session.add_all(bills)

    # ── LAB ORDERS ────────────────────────────────────────
    lab_orders = [
        LabOrder(patient_name='Anjali Verma',    test_name='ECG',                      doctor_name='Dr. Rahul Sharma',
                 ordered_date='2026-03-15', status='Completed',  result='Normal sinus rhythm',  priority='Routine', notes=''),
        LabOrder(patient_name='Karan Singh',     test_name='X-Ray Chest',              doctor_name='Dr. Priya Agarwal',
                 ordered_date='2026-03-16', status='Completed',  result='No abnormality',        priority='Routine', notes=''),
        LabOrder(patient_name='Meera Nair',      test_name='Lipid Profile',            doctor_name='Dr. Rahul Sharma',
                 ordered_date='2026-03-16', status='Processing', result='—',                    priority='Urgent',  notes=''),
        LabOrder(patient_name='Vikram Malhotra', test_name='Complete Blood Count (CBC)',doctor_name='Dr. Rahul Sharma',
                 ordered_date=today,        status='Pending',    result='—',                    priority='STAT',    notes='Emergency'),
        LabOrder(patient_name='Pooja Iyer',      test_name='MRI Brain',                doctor_name='Dr. Anika Mehta',
                 ordered_date=today,        status='Pending',    result='—',                    priority='Urgent',  notes=''),
        LabOrder(patient_name='Sunita Patil',    test_name='Blood Glucose (Fasting)',  doctor_name='Dr. Suresh Joshi',
                 ordered_date='2026-03-14', status='Completed',  result='216 mg/dL (High)',     priority='Routine', notes=''),
        LabOrder(patient_name='Rohan Gupta',     test_name='Thyroid Profile',          doctor_name='Dr. Anika Mehta',
                 ordered_date='2026-03-13', status='Completed',  result='TSH 4.8 (Normal)',     priority='Routine', notes=''),
    ]
    db.session.add_all(lab_orders)

    db.session.commit()
    print("✅ Database seeded with sample data.")
