from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Employee(db.Model):
    __tablename__ = 'employees'
    
    id = db.Column(db.Integer, primary_key=True)
    emp_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    hours_worked = db.Column(db.Float, nullable=False)
    hourly_rate = db.Column(db.Float, nullable=False)
    gross_pay = db.Column(db.Float, nullable=False)
    deductions = db.Column(db.Float, nullable=False)
    net_pay = db.Column(db.Float, nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __init__(self, emp_id, name, hours_worked, hourly_rate):
        self.emp_id = emp_id
        self.name = name
        self.hours_worked = hours_worked
        self.hourly_rate = hourly_rate
        self.gross_pay = hours_worked * hourly_rate
        self.deductions = self.gross_pay * 0.10
        self.net_pay = self.gross_pay - self.deductions
    
    def to_dict(self):
        return {
            'id': self.id,
            'emp_id': self.emp_id,
            'name': self.name,
            'hours_worked': self.hours_worked,
            'hourly_rate': self.hourly_rate,
            'gross_pay': self.gross_pay,
            'deductions': self.deductions,
            'net_pay': self.net_pay,
            'date_created': self.date_created.strftime('%Y-%m-%d %H:%M:%S')
        }
