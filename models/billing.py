from datetime import datetime
from models import db

class Bill(db.Model):
    __tablename__ = 'bills'

    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.String(30), unique=True, nullable=False, index=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=True)
    
    consultation_fee = db.Column(db.Float, nullable=False, default=0.0)
    medicine_charges = db.Column(db.Float, nullable=False, default=0.0)
    lab_charges = db.Column(db.Float, nullable=False, default=0.0)
    room_charges = db.Column(db.Float, nullable=False, default=0.0)
    other_charges = db.Column(db.Float, nullable=False, default=0.0)
    
    discount = db.Column(db.Float, nullable=False, default=0.0)
    tax = db.Column(db.Float, nullable=False, default=0.0)             # Tax percentage e.g. 5.0 for 5%
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    amount_paid = db.Column(db.Float, nullable=False, default=0.0)
    balance_due = db.Column(db.Float, nullable=False, default=0.0)
    
    payment_status = db.Column(db.String(30), nullable=False, default='Pending', index=True) 
    # Paid, Pending, Partially Paid
    payment_method = db.Column(db.String(30), nullable=False, default='Cash') 
    # Cash, Card, UPI, Online
    
    invoice_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def calculate_totals(self):
        subtotal = (self.consultation_fee or 0.0) + (self.medicine_charges or 0.0) + \
                   (self.lab_charges or 0.0) + (self.room_charges or 0.0) + \
                   (self.other_charges or 0.0)
        
        discount_amount = self.discount or 0.0
        taxable_amount = max(0.0, subtotal - discount_amount)
        tax_amount = taxable_amount * ((self.tax or 0.0) / 100.0)
        
        self.total_amount = round(taxable_amount + tax_amount, 2)
        self.balance_due = round(max(0.0, self.total_amount - (self.amount_paid or 0.0)), 2)
        
        if self.balance_due == 0 and self.total_amount > 0:
            self.payment_status = 'Paid'
        elif self.amount_paid > 0 and self.balance_due > 0:
            self.payment_status = 'Partially Paid'
        else:
            self.payment_status = 'Pending'

    def __repr__(self):
        return f'<Bill {self.invoice_id} Total:${self.total_amount} Status:{self.payment_status}>'
