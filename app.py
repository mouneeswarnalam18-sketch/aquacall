from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    phone = db.Column(db.String(15))
    address = db.Column(db.String(300))
    quantity = db.Column(db.Integer)
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100))
    quantity = db.Column(db.Integer)
    status = db.Column(db.String(50), default="Pending")
    partner_name = db.Column(db.String(100), default="Not Assigned")
class Partner(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    phone = db.Column(db.String(15))
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():

    if request.method == 'POST':

        customer = Customer(
            name=request.form['name'],
            phone=request.form['phone'],
            address=request.form['address'],
            quantity=request.form['quantity']
        )

        db.session.add(customer)
        db.session.commit()

        return redirect('/dashboard')

    return render_template('register.html')

@app.route('/dashboard')
def dashboard():

    customers = Customer.query.all()

    return render_template(
        'dashboard.html',
        customers=customers
    )
@app.route('/orders')
def orders():

    orders = Order.query.all()

    return render_template(
        'orders.html',
        orders=orders
    )
@app.route('/create_order/<int:id>')
def create_order(id):

    customer = db.session.get(Customer, id)

    if not customer:
        return "Customer not found"

    new_order = Order(
        customer_name=customer.name,
        quantity=customer.quantity
    )

    db.session.add(new_order)
    db.session.commit()

    return redirect('/orders')
@app.route('/update_status/<int:id>/<status>')
def update_status(id, status):

    order = db.session.get(Order, id)

    if order:
        order.status = status
        db.session.commit()

    return redirect('/orders')
@app.route('/partners')
def partners():

    partners = Partner.query.all()

    return render_template(
        'partners.html',
        partners=partners
    )
@app.route('/add_partner')
def add_partner():

    partners = [
        Partner(name="Ravi", phone="9876543210"),
        Partner(name="Suresh", phone="9876543211"),
        Partner(name="Kiran", phone="9876543212")
    ]

    db.session.add_all(partners)
    db.session.commit()

    return redirect('/partners')
@app.route('/assign_partner/<int:id>/<partner>')
def assign_partner(id, partner):

    order = db.session.get(Order, id)

    if not order:
        return "Order not found"

    order.partner_name = partner
    db.session.commit()

    return redirect('/orders')
@app.route('/ravi')
def ravi():

    orders = Order.query.filter_by(
        partner_name="Ravi"
    ).all()

    return render_template(
        'ravi.html',
        orders=orders
    )
@app.route('/suresh')
def suresh():

    orders = Order.query.filter_by(
        partner_name="Suresh"
    ).all()

    return render_template(
        'suresh.html',
        orders=orders
    )


@app.route('/kiran')
def kiran():

    orders = Order.query.filter_by(
        partner_name="Kiran"
    ).all()

    return render_template(
        'kiran.html',
        orders=orders
    )
@app.route('/missed_call/<phone>')
def missed_call(phone):

    customer = Customer.query.filter_by(
        phone=phone
    ).first()

    if not customer:
        return "Customer not found"

    new_order = Order(
        customer_name=customer.name,
        quantity=customer.quantity,
        partner_name="Not Assigned"
    )

    db.session.add(new_order)
    db.session.commit()

    return redirect('/orders')
@app.route('/test_missed')
def test_missed():
    return "Missed Call Route Working"
@app.route('/hello')
def hello():
    return "Hello Working"
@app.route('/admin')
def admin():

    total_customers = Customer.query.count()

    total_orders = Order.query.count()

    delivered_orders = Order.query.filter_by(
        status="Delivered"
    ).count()

    pending_orders = Order.query.filter_by(
        status="Pending"
    ).count()

    total_partners = Partner.query.count()

    return render_template(
        'admin.html',
        total_customers=total_customers,
        total_orders=total_orders,
        delivered_orders=delivered_orders,
        pending_orders=pending_orders,
        total_partners=total_partners
    )
@app.route('/assign_partner_manual', methods=['POST'])
def assign_partner_manual():

    order_id = request.form['order_id']
    partner = request.form['partner']

    order = db.session.get(Order, int(order_id))

    if order:
        order.partner_name = partner
        db.session.commit()

    return redirect('/orders')
if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)
