from flask import Flask, render_template, request, redirect, url_for, session
import random

app = Flask(__name__)
app.secret_key = 'your_super_secret_key_change_me' 

CARS = {
    'XUV700': {'id': 'XUV700', 'name': 'Mahindra XUV700', 'brand': 'Mahindra', 'type': 'SUV', 'price_range': '15-25L', 'fuel': 'Diesel'},
    'Nexon': {'id': 'Nexon', 'name': 'Tata Nexon', 'brand': 'Tata', 'type': 'SUV', 'price_range': '5-15L', 'fuel': 'Petrol'},
    'Creta': {'id': 'Creta', 'name': 'Hyundai Creta', 'brand': 'Hyundai', 'type': 'SUV', 'price_range': '10-20L', 'fuel': 'Petrol'},
    'Swift': {'id': 'Swift', 'name': 'Maruti Swift', 'brand': 'Maruti', 'type': 'Hatchback', 'price_range': '5-15L', 'fuel': 'Petrol'},
    'HondaCity': {'id': 'HondaCity', 'name': 'Honda City', 'brand': 'Honda', 'type': 'Sedan', 'price_range': '10-20L', 'fuel': 'Petrol'},
}

DEALERSHIP_OFFERS = [
    "5-Year Extended Warranty",
    "Zero Down Payment Scheme",
    "₹25,000 Exchange Loyalty Bonus",
    "Complimentary Accessories Package worth ₹15,000",
    "4.99% Special Festive Season Loan Rate"
]

BRANDS = ['Mahindra', 'Tata', 'Hyundai', 'Maruti', 'Honda', 'Toyota']


@app.before_request
def make_session_permanent():
    """Ensure session variables are persistent."""
    session.permanent = True

@app.route('/')
def category():
    """Step 1: Category Selection"""
    session.clear()
    return render_template('category.html')

@app.route('/budget', methods=['POST'])
def budget():
    """Step 2: Budget Selection"""
    session['category'] = request.form.get('category')
    return render_template('budget.html')

@app.route('/brand', methods=['POST'])
def brand():
    """Step 3: Brand Selection"""
    session['budget'] = request.form.get('budget_range')
    return render_template('brand.html', brands=BRANDS)

@app.route('/cars', methods=['POST'])
def cars():
    """Step 4: Car Listings"""
    session['brand'] = request.form.get('brand')
    listings = [
        {'id': car_id, **car} 
        for car_id, car in CARS.items() 
        if car['brand'].lower() == session['brand'].lower() and car['price_range'] == session.get('budget')
    ]
    if not listings:
        listings = [
            {'id': car_id, **car} 
            for car_id, car in CARS.items() 
            if car['brand'].lower() == session['brand'].lower()
        ]

    return render_template('cars.html', cars=listings)

@app.route('/decision/<car_id>', methods=['GET', 'POST'])
def decision(car_id):
    """Step 5: Car Details and Decision Point"""
    car = CARS.get(car_id)
    if not car:
        return redirect(url_for('category'))
    
    session['car_id'] = car_id
    session['car_name'] = car['name']

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'visit':
            return redirect(url_for('loan'))
        elif action == 'not_interested':
            return redirect(url_for('not_interested'))

    return render_template('decision.html', car=car)


@app.route('/loan')
def loan():
    """Step 6a: Loan Information"""
    car = CARS.get(session.get('car_id'))
    return render_template('loan.html', car=car)

@app.route('/documents')
def documents():
    """Step 7a: Document Process (Consolidated with Loan)"""
    return redirect(url_for('dealership'))


@app.route('/not_interested', methods=['GET', 'POST'])
def not_interested():
    """Step 6b: Feedback and Redirect to Offers"""
    car = CARS.get(session.get('car_id'))
    
    if request.method == 'POST':
        session['feedback'] = request.form.get('feedback_reason')
        return redirect(url_for('offers_page', offer_index=0))
    
    return render_template('not_interested.html', car=car)

@app.route('/offers/<int:offer_index>')
def offers_page(offer_index):
    """Step 7b: Sequential Offer Pages (offer1.html -> offer5.html)"""
    if offer_index >= len(DEALERSHIP_OFFERS):
        return redirect(url_for('summary'))

    current_offer = DEALERSHIP_OFFERS[offer_index]
    
    return render_template('offers.html', 
                           car_name=session.get('car_name'),
                           current_offer=current_offer, 
                           offer_number=offer_index + 1,
                           total_offers=len(DEALERSHIP_OFFERS),
                           next_offer_index=offer_index + 1)

@app.route('/summary')
def summary():
    """Step 8: After all offers, redirect to final dealership visit page"""
    return render_template('summary.html')

@app.route('/dealership')
def dealership():
    """Final Page: Direct to Nearest Dealership"""
    return render_template('dealership.html')

if __name__ == '__main__':
    app.run(debug=True, port=3000)