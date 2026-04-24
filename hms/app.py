from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import db, init_db
from models import Patient, Doctor, Appointment, Medicine, Bill, LabOrder
from datetime import datetime, date
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medicore.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'medicore-secret-key-2024'

db.init_app(app)

# ─────────────────────────────────────────────────────────
# INIT
# ─────────────────────────────────────────────────────────
@app.before_request
def create_tables():
    app.before_request_funcs[None].remove(create_tables)
    db.create_all()
    init_db(db)


# ─────────────────────────────────────────────────────────
# PAGES
# ─────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


# ─────────────────────────────────────────────────────────
# DASHBOARD API
# ─────────────────────────────────────────────────────────
@app.route('/api/dashboard')
def api_dashboard():
    today = date.today().isoformat()
    total_patients   = Patient.query.count()
    total_doctors    = Doctor.query.count()
    today_appts      = Appointment.query.filter_by(date=today).count()
    admitted         = Patient.query.filter_by(status='Admitted').count()
    critical         = Patient.query.filter_by(status='Critical').count()

    recent_patients = Patient.query.order_by(Patient.id.desc()).limit(5).all()
    today_schedule  = Appointment.query.filter_by(date=today).order_by(Appointment.time).limit(6).all()

    low_stock = Medicine.query.filter(Medicine.stock < 30).all()

    total_revenue = db.session.query(db.func.sum(Bill.amount))\
                     .filter_by(status='Paid').scalar() or 0
    pending_rev   = db.session.query(db.func.sum(Bill.amount))\
                     .filter(Bill.status != 'Paid').scalar() or 0

    return jsonify({
        'stats': {
            'total_patients': total_patients,
            'total_doctors': total_doctors,
            'today_appointments': today_appts,
            'admitted': admitted,
            'critical': critical,
        },
        'recent_patients': [p.to_dict() for p in recent_patients],
        'today_schedule':  [a.to_dict() for a in today_schedule],
        'low_stock':        [m.to_dict() for m in low_stock],
        'revenue': {
            'total_paid': round(total_revenue, 2),
            'pending':    round(pending_rev, 2),
        }
    })


# ─────────────────────────────────────────────────────────
# PATIENTS
# ─────────────────────────────────────────────────────────
@app.route('/api/patients', methods=['GET'])
def get_patients():
    q      = request.args.get('q', '').lower()
    status = request.args.get('status', '')
    dept   = request.args.get('dept', '')

    query = Patient.query
    if status: query = query.filter_by(status=status)
    if dept:   query = query.filter_by(department=dept)

    patients = query.order_by(Patient.id.desc()).all()

    if q:
        patients = [p for p in patients if
                    q in p.first_name.lower() or
                    q in p.last_name.lower()  or
                    q in p.patient_id.lower() or
                    q in (p.condition or '').lower()]

    return jsonify([p.to_dict() for p in patients])


@app.route('/api/patients', methods=['POST'])
def add_patient():
    d = request.json
    p = Patient(
        first_name  = d['first_name'],
        last_name   = d['last_name'],
        age         = int(d.get('age', 0)),
        gender      = d.get('gender', 'Other'),
        blood_group = d.get('blood_group', 'O+'),
        phone       = d.get('phone', ''),
        department  = d.get('department', 'General Medicine'),
        condition   = d.get('condition', ''),
        doctor      = d.get('doctor', ''),
        status      = d.get('status', 'Outpatient'),
        address     = d.get('address', ''),
    )
    db.session.add(p)
    db.session.commit()
    return jsonify(p.to_dict()), 201


@app.route('/api/patients/<int:pid>', methods=['GET'])
def get_patient(pid):
    p = Patient.query.get_or_404(pid)
    return jsonify(p.to_dict())


@app.route('/api/patients/<int:pid>', methods=['PUT'])
def update_patient(pid):
    p = Patient.query.get_or_404(pid)
    d = request.json
    for field in ['first_name','last_name','age','gender','blood_group',
                  'phone','department','condition','doctor','status','address']:
        if field in d:
            setattr(p, field, d[field])
    db.session.commit()
    return jsonify(p.to_dict())


@app.route('/api/patients/<int:pid>', methods=['DELETE'])
def delete_patient(pid):
    p = Patient.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


# ─────────────────────────────────────────────────────────
# DOCTORS
# ──────────────────────────────────────────────
@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    q    = request.args.get('q', '').lower()
    spec = request.args.get('spec', '')

    query = Doctor.query
    if spec: query = query.filter_by(specialization=spec)
    doctors = query.all()

    if q:
        doctors = [d for d in doctors if
                   q in d.first_name.lower() or
                   q in d.last_name.lower()  or
                   q in d.specialization.lower()]

    return jsonify([d.to_dict() for d in doctors])


@app.route('/api/doctors', methods=['POST'])
def add_doctor():
    d = request.json
    doc = Doctor(
        first_name     = d['first_name'],
        last_name      = d['last_name'],
        specialization = d.get('specialization', 'General Medicine'),
        qualification  = d.get('qualification', ''),
        experience     = int(d.get('experience', 0)),
        phone          = d.get('phone', ''),
        availability   = d.get('availability', 'Available'),
        shift          = d.get('shift', 'Morning'),
    )
    db.session.add(doc)
    db.session.commit()
    return jsonify(doc.to_dict()), 201


@app.route('/api/doctors/<int:did>', methods=['DELETE'])
def delete_doctor(did):
    doc = Doctor.query.get_or_404(did)
    db.session.delete(doc)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


# ─────────────────────────────────────────────────────────
# APPOINTMENTS
# ─────────────────────────────────────────────────────────
@app.route('/api/appointments', methods=['GET'])
def get_appointments():
    q      = request.args.get('q', '').lower()
    status = request.args.get('status', '')

    query = Appointment.query.order_by(Appointment.date, Appointment.time)
    if status: query = query.filter_by(status=status)
    appts = query.all()

    if q:
        appts = [a for a in appts if
                 q in a.patient_name.lower() or
                 q in a.doctor_name.lower()  or
                 q in a.appt_type.lower()]

    return jsonify([a.to_dict() for a in appts])


@app.route('/api/appointments', methods=['POST'])
def add_appointment():
    d = request.json
    a = Appointment(
        patient_name = d['patient_name'],
        doctor_name  = d['doctor_name'],
        date         = d['date'],
        time         = d['time'],
        appt_type    = d.get('appt_type', 'Consultation'),
        status       = d.get('status', 'Scheduled'),
        notes        = d.get('notes', ''),
    )
    db.session.add(a)
    db.session.commit()
    return jsonify(a.to_dict()), 201


@app.route('/api/appointments/<int:aid>', methods=['PUT'])
def update_appointment(aid):
    a = Appointment.query.get_or_404(aid)
    d = request.json
    for field in ['patient_name','doctor_name','date','time','appt_type','status','notes']:
        if field in d:
            setattr(a, field, d[field])
    db.session.commit()
    return jsonify(a.to_dict())


@app.route('/api/appointments/<int:aid>', methods=['DELETE'])
def delete_appointment(aid):
    a = Appointment.query.get_or_404(aid)
    db.session.delete(a)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


# ─────────────────────────────────────────────────────────
# PHARMACY
# ─────────────────────────────────────────────────────────
@app.route('/api/pharmacy', methods=['GET'])
def get_medicines():
    q   = request.args.get('q', '').lower()
    cat = request.args.get('cat', '')

    query = Medicine.query
    if cat: query = query.filter_by(category=cat)
    meds = query.all()

    if q:
        meds = [m for m in meds if q in m.name.lower()]

    return jsonify([m.to_dict() for m in meds])


@app.route('/api/pharmacy', methods=['POST'])
def add_medicine():
    d = request.json
    m = Medicine(
        name         = d['name'],
        category     = d.get('category', 'General'),
        stock        = int(d.get('stock', 0)),
        unit_price   = float(d.get('unit_price', 0)),
        expiry_date  = d.get('expiry_date', ''),
        manufacturer = d.get('manufacturer', ''),
    )
    db.session.add(m)
    db.session.commit()
    return jsonify(m.to_dict()), 201


@app.route('/api/pharmacy/<int:mid>/restock', methods=['PUT'])
def restock_medicine(mid):
    m = Medicine.query.get_or_404(mid)
    qty = int(request.json.get('qty', 50))
    m.stock += qty
    db.session.commit()
    return jsonify(m.to_dict())


@app.route('/api/pharmacy/<int:mid>', methods=['DELETE'])
def delete_medicine(mid):
    m = Medicine.query.get_or_404(mid)
    db.session.delete(m)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


# ─────────────────────────────────────────────────────────
# BILLING
# ─────────────────────────────────────────────────────────
@app.route('/api/billing', methods=['GET'])
def get_bills():
    q      = request.args.get('q', '').lower()
    status = request.args.get('status', '')

    query = Bill.query.order_by(Bill.date.desc())
    if status: query = query.filter_by(status=status)
    bills = query.all()

    if q:
        bills = [b for b in bills if q in b.patient_name.lower()]

    return jsonify([b.to_dict() for b in bills])


@app.route('/api/billing', methods=['POST'])
def add_bill():
    d = request.json
    b = Bill(
        patient_name = d['patient_name'],
        date         = d.get('date', date.today().isoformat()),
        services     = d.get('services', ''),
        amount       = float(d.get('amount', 0)),
        status       = d.get('status', 'Pending'),
        payment_mode = d.get('payment_mode', 'Cash'),
    )
    db.session.add(b)
    db.session.commit()
    return jsonify(b.to_dict()), 201


@app.route('/api/billing/<int:bid>/pay', methods=['PUT'])
def pay_bill(bid):
    b = Bill.query.get_or_404(bid)
    b.status = 'Paid'
    db.session.commit()
    return jsonify(b.to_dict())


@app.route('/api/billing/<int:bid>', methods=['DELETE'])
def delete_bill(bid):
    b = Bill.query.get_or_404(bid)
    db.session.delete(b)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


# ─────────────────────────────────────────────────────────
# LABORATORY
# ─────────────────────────────────────────────────────────
@app.route('/api/lab', methods=['GET'])
def get_lab_orders():
    q      = request.args.get('q', '').lower()
    status = request.args.get('status', '')

    query = LabOrder.query.order_by(LabOrder.ordered_date.desc())
    if status: query = query.filter_by(status=status)
    orders = query.all()

    if q:
        orders = [o for o in orders if
                  q in o.patient_name.lower() or
                  q in o.test_name.lower()]

    return jsonify([o.to_dict() for o in orders])


@app.route('/api/lab', methods=['POST'])
def add_lab_order():
    d = request.json
    o = LabOrder(
        patient_name = d['patient_name'],
        test_name    = d['test_name'],
        doctor_name  = d['doctor_name'],
        priority     = d.get('priority', 'Routine'),
        notes        = d.get('notes', ''),
        ordered_date = date.today().isoformat(),
        status       = 'Pending',
        result       = '—',
    )
    db.session.add(o)
    db.session.commit()
    return jsonify(o.to_dict()), 201


@app.route('/api/lab/<int:oid>/process', methods=['PUT'])
def process_lab(oid):
    o = LabOrder.query.get_or_404(oid)
    o.status = 'Processing'
    db.session.commit()
    return jsonify(o.to_dict())


@app.route('/api/lab/<int:oid>/complete', methods=['PUT'])
def complete_lab(oid):
    o = LabOrder.query.get_or_404(oid)
    result = request.json.get('result', 'Results available — see report')
    o.status = 'Completed'
    o.result = result
    db.session.commit()
    return jsonify(o.to_dict())


@app.route('/api/lab/<int:oid>', methods=['DELETE'])
def delete_lab(oid):
    o = LabOrder.query.get_or_404(oid)
    db.session.delete(o)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


# ─────────────────────────────────────────────────────────
# WARDS (static structure + bed counts from patients)
# ─────────────────────────────────────────────────────────
@app.route('/api/wards')
def get_wards():
    wards = [
        {'name': 'General Ward A',    'total': 18},
        {'name': 'ICU / Critical Care','total': 12},
        {'name': 'Cardiology Ward',   'total': 16},
        {'name': 'Pediatrics Ward',   'total': 10},
    ]
    admitted  = Patient.query.filter(Patient.status.in_(['Admitted','Critical'])).count()
    remaining = admitted

    result = []
    for w in wards:
        occ  = min(remaining, int(w['total'] * 0.7))
        remaining = max(0, remaining - occ)
        maint = max(1, int(w['total'] * 0.08))
        avail = w['total'] - occ - maint
        result.append({**w, 'occupied': occ, 'available': avail, 'maintenance': maint})

    return jsonify(result)


# ─────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True, port=5000)
