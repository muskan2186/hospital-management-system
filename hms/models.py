"""
models.py — SQLAlchemy ORM models for MediCore HMS
"""

from database import db


class Patient(db.Model):
    __tablename__ = 'patients'

    id          = db.Column(db.Integer, primary_key=True)
    first_name  = db.Column(db.String(80),  nullable=False)
    last_name   = db.Column(db.String(80),  nullable=False)
    age         = db.Column(db.Integer,     default=0)
    gender      = db.Column(db.String(20),  default='Other')
    blood_group = db.Column(db.String(10),  default='O+')
    phone       = db.Column(db.String(30),  default='')
    department  = db.Column(db.String(80),  default='General Medicine')
    condition   = db.Column(db.String(120), default='')
    doctor      = db.Column(db.String(100), default='')
    status      = db.Column(db.String(30),  default='Outpatient')
    address     = db.Column(db.String(200), default='')
    created_at  = db.Column(db.DateTime,    server_default=db.func.now())

    @property
    def patient_id(self):
        return f'P{self.id:03d}'

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    def to_dict(self):
        return {
            'id':          self.id,
            'patient_id':  self.patient_id,
            'first_name':  self.first_name,
            'last_name':   self.last_name,
            'full_name':   self.full_name,
            'age':         self.age,
            'gender':      self.gender,
            'blood_group': self.blood_group,
            'phone':       self.phone,
            'department':  self.department,
            'condition':   self.condition,
            'doctor':      self.doctor,
            'status':      self.status,
            'address':     self.address,
        }


class Doctor(db.Model):
    __tablename__ = 'doctors'

    id             = db.Column(db.Integer, primary_key=True)
    first_name     = db.Column(db.String(80),  nullable=False)
    last_name      = db.Column(db.String(80),  nullable=False)
    specialization = db.Column(db.String(80),  default='General Medicine')
    qualification  = db.Column(db.String(100), default='MBBS')
    experience     = db.Column(db.Integer,     default=0)
    phone          = db.Column(db.String(30),  default='')
    availability   = db.Column(db.String(30),  default='Available')
    shift          = db.Column(db.String(30),  default='Morning')

    @property
    def full_name(self):
        return f'Dr. {self.first_name} {self.last_name}'

    def to_dict(self):
        return {
            'id':             self.id,
            'first_name':     self.first_name,
            'last_name':      self.last_name,
            'full_name':      self.full_name,
            'specialization': self.specialization,
            'qualification':  self.qualification,
            'experience':     self.experience,
            'phone':          self.phone,
            'availability':   self.availability,
            'shift':          self.shift,
        }


class Appointment(db.Model):
    __tablename__ = 'appointments'

    id           = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(120), nullable=False)
    doctor_name  = db.Column(db.String(120), nullable=False)
    date         = db.Column(db.String(20),  nullable=False)
    time         = db.Column(db.String(10),  nullable=False)
    appt_type    = db.Column(db.String(50),  default='Consultation')
    status       = db.Column(db.String(30),  default='Scheduled')
    notes        = db.Column(db.Text,        default='')

    @property
    def appt_id(self):
        return f'A{self.id:03d}'

    def to_dict(self):
        return {
            'id':           self.id,
            'appt_id':      self.appt_id,
            'patient_name': self.patient_name,
            'doctor_name':  self.doctor_name,
            'date':         self.date,
            'time':         self.time,
            'appt_type':    self.appt_type,
            'status':       self.status,
            'notes':        self.notes,
        }


class Medicine(db.Model):
    __tablename__ = 'medicines'

    id           = db.Column(db.Integer, primary_key=True)
    name         = db.Column(db.String(120), nullable=False)
    category     = db.Column(db.String(60),  default='General')
    stock        = db.Column(db.Integer,     default=0)
    unit_price   = db.Column(db.Float,       default=0.0)
    expiry_date  = db.Column(db.String(20),  default='')
    manufacturer = db.Column(db.String(100), default='')

    @property
    def med_id(self):
        return f'M{self.id:03d}'

    @property
    def stock_status(self):
        if self.stock < 20:  return 'Critical'
        if self.stock < 50:  return 'Low'
        return 'OK'

    def to_dict(self):
        return {
            'id':           self.id,
            'med_id':       self.med_id,
            'name':         self.name,
            'category':     self.category,
            'stock':        self.stock,
            'unit_price':   self.unit_price,
            'expiry_date':  self.expiry_date,
            'manufacturer': self.manufacturer,
            'stock_status': self.stock_status,
        }


class Bill(db.Model):
    __tablename__ = 'bills'

    id           = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(120), nullable=False)
    date         = db.Column(db.String(20),  nullable=False)
    services     = db.Column(db.String(255), default='')
    amount       = db.Column(db.Float,       default=0.0)
    status       = db.Column(db.String(30),  default='Pending')
    payment_mode = db.Column(db.String(30),  default='Cash')

    @property
    def bill_id(self):
        return f'B{self.id:03d}'

    def to_dict(self):
        return {
            'id':           self.id,
            'bill_id':      self.bill_id,
            'patient_name': self.patient_name,
            'date':         self.date,
            'services':     self.services,
            'amount':       self.amount,
            'status':       self.status,
            'payment_mode': self.payment_mode,
        }


class LabOrder(db.Model):
    __tablename__ = 'lab_orders'

    id           = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(120), nullable=False)
    test_name    = db.Column(db.String(120), nullable=False)
    doctor_name  = db.Column(db.String(120), default='')
    priority     = db.Column(db.String(20),  default='Routine')
    notes        = db.Column(db.Text,        default='')
    ordered_date = db.Column(db.String(20),  default='')
    status       = db.Column(db.String(30),  default='Pending')
    result       = db.Column(db.Text,        default='—')

    @property
    def order_id(self):
        return f'L{self.id:03d}'

    def to_dict(self):
        return {
            'id':           self.id,
            'order_id':     self.order_id,
            'patient_name': self.patient_name,
            'test_name':    self.test_name,
            'doctor_name':  self.doctor_name,
            'priority':     self.priority,
            'notes':        self.notes,
            'ordered_date': self.ordered_date,
            'status':       self.status,
            'result':       self.result,
        }
