from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from flask_login import UserMixin, login_user, LoginManager, login_required, logout_user, current_user

# --- APP SETUP ---
main = Flask(__name__)

# 1. CONFIGURATION
main.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
main.config['SECRET_KEY'] = 'YOUR_VERY_STRONG_SECRET_KEY_12345'
main.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(main)
login_manager = LoginManager()
login_manager.init_app(main)
login_manager.login_view = 'login_page'
login_manager.login_message_category = 'info'


# --- USER LOADER for Flask-Login ---
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# 2. DATABASE MODELS
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    date_joined = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    cart_items = db.relationship('CartItem', backref='owner', lazy=True)

    def __repr__(self):
        return f"User('{self.username}', '{self.email}')"


class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_name = db.Column(db.String(100), nullable=False)
    product_size = db.Column(db.String(50), nullable=False)
    product_price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)

    def __repr__(self):
        return f"CartItem('{self.product_name} ({self.product_size})', User: {self.user_id})"


# 3. CREATE DATABASE TABLES
with main.app_context():
    db.create_all()


# --- HELPER FUNCTION: PRODUCT DATA ---
def get_product_data():
    # Prices are in PHP (₱)
    return {
        'lgs-boost-bottle': {
            'name': 'LGS Performance Boost Bottle',
            'image': '1.jpg',
            'description': 'Hydration and energy for peak workouts. This bottle contains a comprehensive blend of electrolytes and B vitamins designed to keep you performing optimally through your most grueling sessions. Essential for post-workout recovery and intra-workout fueling.',
            'short_desc': 'Hydration and energy for peak workouts.',
            'prices': {'Small': 400.00, 'Medium': 500.00, 'Large': 650.00},
            'reviews': [
                {'user': 'Mark T.', 'rating': 5, 'comment': 'Keeps me energized and focused. A must-have for leg day!'},
                {'user': 'Sarah L.', 'rating': 4,
                 'comment': 'Great flavor, but a little pricey. Worth it for the quality ingredients.'}
            ]
        },
        'ultra-whey-isolate': {
            'name': 'Ultra Whey Protein Isolate',
            'image': 'sio.jpg',
            'description': 'Fast-absorbing protein for muscle recovery. Our Ultra Whey Isolate contains over 25g of pure protein per serving with minimal fat and carbs. Ideal for post-workout consumption to kickstart muscle repair.',
            'short_desc': 'Fast-absorbing protein for muscle recovery.',
            'prices': {'Chocolate (Medium)': 1850.00, 'Vanilla (Large)': 1950.00},
            'reviews': [
                {'user': 'Alex J.', 'rating': 5, 'comment': 'Mixes instantly and tastes fantastic. My go-to protein.'},
                {'user': 'Chris P.', 'rating': 5,
                 'comment': 'Noticed faster recovery times since switching to this isolate.'}
            ]
        },
        'essential-amino-acids': {
            'name': 'Essential Amino Acids (EAA)',
            'image': 'ami.jpg',
            'description': 'Key nutrients to prevent muscle breakdown. EAAs are vital building blocks the body cannot produce on its own. Taking these during your workout helps maintain an anabolic state, preventing muscle catabolism.',
            'short_desc': 'Key nutrients to prevent muscle breakdown.',
            'prices': {'Blue Raspberry': 1200.00, 'Watermelon': 1350.00},
            'reviews': [
                {'user': 'Tina H.', 'rating': 4, 'comment': 'Great for endurance, subtle flavor which is nice.'}
            ]
        },
        'high-powered-pre-workout': {
            'name': 'High-Powered Pre-Workout',
            'image': 'prew.jpg',
            'description': 'Maximizes focus, energy, and endurance. This formula provides a clean, sustained energy boost without the jitters or crash, allowing you to hit your personal bests.',
            'short_desc': 'Maximizes focus, energy, and endurance.',
            'prices': {'Fruit Punch': 950.00, 'Lemonade': 1050.00},
            'reviews': []
        },
        'creatine-monohydrate': {
            'name': 'Creatine Monohydrate',
            'image': 'creas.jpg',
            'description': 'Pure creatine for strength and power endurance. The most researched and proven supplement for strength gains. Helps muscles produce energy during heavy lifting or high-intensity exercise.',
            'short_desc': 'Pure creatine for strength and power endurance.',
            'prices': {'Unflavored': 800.00, 'Grape': 900.00},
            'reviews': [
                {'user': 'Mike D.', 'rating': 5, 'comment': 'The gold standard. Simple, effective, and pure.'}
            ]
        },
        'advanced-fat-burner': {
            'name': 'Advanced Fat Burner',
            'image': 'fat.jpg',
            'description': 'Thermogenic formula to aid weight loss. Contains natural ingredients that boost metabolism and suppress appetite, helping you achieve a calorie deficit.',
            'short_desc': 'Thermogenic formula to aid weight loss.',
            'prices': {'60 Capsules': 1100.00, '90 Capsules': 1400.00},
            'reviews': [
                {'user': 'Jenna V.', 'rating': 4, 'comment': 'Definitely feel more energy throughout the day!'}
            ]
        }
    }


# --- ROUTES/VIEWS START HERE ---

@main.route('/')
def default_redirect():
    return redirect(url_for('login_page'))


# --- Authentication Routes ---
@main.route('/login', methods=['GET', 'POST'])
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for('index_page'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('index_page'))
        else:
            return render_template('login.html', login_error="Invalid email or password.")
    return render_template('login.html')


@main.route('/register', methods=['POST'])
def register_page():
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    if User.query.filter_by(email=email).first() or User.query.filter_by(username=username).first():
        return render_template('login.html', register_error="Email or username already taken.")
    hashed_password = generate_password_hash(password, method='scrypt')
    new_user = User(username=username, email=email, password=hashed_password)
    try:
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login_page'))
    except Exception as e:
        print(f"Error during registration: {e}")
        db.session.rollback()
        return render_template('login.html', register_error="A database error occurred during registration.")


@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login_page'))


# 🛒 ADD TO CART ACTION
@main.route('/add-to-cart/<string:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    try:
        quantity = int(request.form.get('quantity', 1))
        size = request.form.get('size')
        if quantity < 1:
            flash('Quantity must be at least 1.', 'danger')
            return redirect(request.referrer or url_for('shop_now_page'))
    except ValueError:
        flash('Invalid quantity.', 'danger')
        return redirect(request.referrer or url_for('shop_now_page'))

    products_data = get_product_data()
    product_info = products_data.get(product_id)

    if not product_info or size not in product_info['prices']:
        flash('Product or size not found.', 'danger')
        return redirect(request.referrer or url_for('shop_now_page'))

    price = product_info['prices'][size]
    item_name = product_info['name']

    cart_item = CartItem.query.filter_by(
        user_id=current_user.id,
        product_name=item_name,
        product_size=size
    ).first()

    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(
            user_id=current_user.id,
            product_name=item_name,
            product_size=size,
            product_price=price,
            quantity=quantity
        )
        db.session.add(cart_item)

    db.session.commit()
    flash(f'{quantity}x {item_name} ({size}) added to cart!', 'success')
    return redirect(url_for('cart_page'))


# 🗑️ REMOVE FROM CART ACTION
@main.route('/remove-from-cart/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(item_id):
    """Removes a specific CartItem from the database based on its ID."""

    item_to_remove = CartItem.query.get(item_id)

    if not item_to_remove or item_to_remove.user_id != current_user.id:
        flash('Item not found or unauthorized to remove.', 'danger')
        return redirect(url_for('cart_page'))

    item_name = item_to_remove.product_name
    item_size = item_to_remove.product_size

    db.session.delete(item_to_remove)
    db.session.commit()

    flash(f'Removed **{item_name} ({item_size})** from your cart.', 'success')
    return redirect(url_for('cart_page'))


# 💳 CHECKOUT AND PAYMENT SIMULATION (FINAL LOGIC)
@main.route('/checkout')
@login_required
def checkout_page():
    # 1. Fetch current user's cart items
    user_cart_items = CartItem.query.filter_by(user_id=current_user.id).all()

    if not user_cart_items:
        flash('Your cart is empty and cannot proceed to checkout.', 'warning')
        return redirect(url_for('shop_now_page'))

    # 2. Calculate final total
    final_total = sum(item.product_price * item.quantity for item in user_cart_items)

    # 3. Simulate a successful transaction ID
    transaction_id = f"LLOYD-{datetime.now().strftime('%Y%m%d%H%M%S')}-{current_user.id}"

    # 4. Clear the cart upon successful order
    for item in user_cart_items:
        db.session.delete(item)

    db.session.commit()

    flash('Order successfully placed and paid! Thank you for your purchase.', 'success')

    # 5. Redirects to the confirmation page
    return redirect(url_for('order_confirmed_page',
                            transaction_id=transaction_id,
                            total=final_total))


# 📄 ORDER CONFIRMATION PAGE
@main.route('/order-confirmed')
@login_required
def order_confirmed_page():
    # Retrieve data passed from the checkout_page redirect
    transaction_id = request.args.get('transaction_id')
    total = request.args.get('total')

    # Convert total back to float
    try:
        total = float(total)
    except (TypeError, ValueError):
        total = 0.00
        transaction_id = "N/A"

    # Pass datetime.now() to the template for the date processed
    return render_template('order_confirmed.html',
                           transaction_id=transaction_id,
                           total=total,
                           now=datetime.now())


# --- OTHER CORE PAGES ---

@main.route('/index')
@login_required
def index_page():
    return render_template('index.html')


@main.route('/shopnow')
@login_required
def shop_now_page():
    products = get_product_data()
    return render_template('shopnow.html', products=products)


# 📄 DYNAMIC PRODUCT DETAIL ROUTE
@main.route('/product/<string:product_id>')
@login_required
def product_detail_page(product_id):
    products_data = get_product_data()
    product = products_data.get(product_id)

    if product is None:
        flash('Sorry, the product you requested could not be found.', 'danger')
        return redirect(url_for('shop_now_page'))

    # Prepare data for the template
    product['id'] = product_id
    product['base_price'] = min(product['prices'].values())
    product['size_options'] = sorted(product['prices'].items(), key=lambda item: item[1])

    return render_template('product_detail.html', product=product)


@main.route('/cart')
@login_required
def cart_page():
    user_cart = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product_price * item.quantity for item in user_cart)
    return render_template('cart.html', cart_items=user_cart, total=total)


@main.route('/about')
def about_page():
    return render_template('about.html')


@main.route('/faq')
def faq_page():
    return render_template('faq.html')


# --- RUN SERVER ---
if __name__ == '__main__':
    main.run(debug=True)