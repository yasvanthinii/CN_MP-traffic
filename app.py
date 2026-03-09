from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
import qrcode
import os

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///violations.db'
db = SQLAlchemy(app)

# Database Model
class Violation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle = db.Column(db.String(20))
    violation = db.Column(db.String(100))
    location = db.Column(db.String(100))
    date = db.Column(db.String(20))
    fine = db.Column(db.Integer)
    status = db.Column(db.String(20))

# Home Page
@app.route('/')
def home():
    return render_template('home.html')

# Add Violation
@app.route('/add', methods=['GET','POST'])
def add():
    if request.method == 'POST':
        vehicle = request.form['vehicle']
        violation = request.form['violation']
        location = request.form['location']
        date = request.form['date']
        fine = request.form['fine']

        new_record = Violation(
            vehicle=vehicle,
            violation=violation,
            location=location,
            date=date,
            fine=fine,
            status="Unpaid"
        )

        db.session.add(new_record)
        db.session.commit()

        # Generate QR
        url = "http://127.0.0.1:5000/status/" + str(new_record.id)
        img = qrcode.make(url)

        if not os.path.exists("static"):
            os.makedirs("static")

        img.save("static/qr_"+str(new_record.id)+".png")

        return redirect('/status/'+str(new_record.id))

    return render_template('add.html')

# Search Vehicle
@app.route('/search', methods=['GET','POST'])
def search():
    records = []
    if request.method == 'POST':
        vehicle = request.form['vehicle']
        records = Violation.query.filter_by(vehicle=vehicle).all()

    return render_template('search.html', records=records)

# Status Page
@app.route('/status/<int:id>')
def status(id):
    record = Violation.query.get(id)
    return render_template('status.html', record=record)

# Mark as Paid
@app.route('/pay/<int:id>')
def pay(id):
    record = Violation.query.get(id)
    record.status = "Paid"
    db.session.commit()
    return redirect('/status/'+str(id))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)