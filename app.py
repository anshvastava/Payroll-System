from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from database import db, Employee

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///payroll.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/')
def index():
    total_employees = Employee.query.count()
    total_gross_pay = db.session.query(db.func.sum(Employee.gross_pay)).scalar() or 0
    total_net_pay = db.session.query(db.func.sum(Employee.net_pay)).scalar() or 0
    total_deductions = db.session.query(db.func.sum(Employee.deductions)).scalar() or 0
    recent_employees = Employee.query.order_by(Employee.date_created.desc()).limit(5).all()
    
    return render_template('index.html',
                         total_employees=total_employees,
                         total_gross_pay=total_gross_pay,
                         total_net_pay=total_net_pay,
                         total_deductions=total_deductions,
                         recent_employees=recent_employees)


@app.route('/add-employee', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        try:
            emp_id = request.form.get('emp_id')
            name = request.form.get('name')
            hours_worked = float(request.form.get('hours_worked'))
            hourly_rate = float(request.form.get('hourly_rate'))
            
            existing = Employee.query.filter_by(emp_id=emp_id).first()
            if existing:
                flash('Employee ID already exists!', 'error')
                return redirect(url_for('add_employee'))
            
            new_employee = Employee(emp_id, name, hours_worked, hourly_rate)
            db.session.add(new_employee)
            db.session.commit()
            
            flash(f'Employee {name} added successfully!', 'success')
            return redirect(url_for('index'))
            
        except ValueError:
            flash('Invalid input! Please enter valid numbers.', 'error')
            return redirect(url_for('add_employee'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('add_employee'))
    
    return render_template('add_employee.html')


@app.route('/view-records')
def view_records():
    employees = Employee.query.order_by(Employee.date_created.desc()).all()
    return render_template('view_records.html', employees=employees)


@app.route('/api/employee/<int:id>', methods=['DELETE'])
def delete_employee(id):
    employee = Employee.query.get_or_404(id)
    db.session.delete(employee)
    db.session.commit()
    return jsonify({'message': 'Employee deleted successfully'})


@app.route('/api/employee/<int:id>', methods=['PUT'])
def update_employee(id):
    employee = Employee.query.get_or_404(id)
    data = request.get_json()
    
    try:
        if 'hours_worked' in data:
            employee.hours_worked = float(data['hours_worked'])
        if 'hourly_rate' in data:
            employee.hourly_rate = float(data['hourly_rate'])
        
        employee.gross_pay = employee.hours_worked * employee.hourly_rate
        employee.deductions = employee.gross_pay * 0.10
        employee.net_pay = employee.gross_pay - employee.deductions
        
        db.session.commit()
        return jsonify({'message': 'Employee updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


if __name__ == '__main__':
    app.run(debug=True)


