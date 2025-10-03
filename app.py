from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
import os
import uuid
from datetime import datetime
import traceback

load_dotenv()

app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

db = SQLAlchemy(app)

# Models

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.String(100), primary_key=True)
    name = db.Column(db.String(255))

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.String(100), primary_key=True)
    name = db.Column(db.Text, nullable=False)
    brand = db.Column(db.String(100))
    price = db.Column(db.Integer)
    mrp = db.Column(db.Integer)
    discount = db.Column(db.String(50))
    rating = db.Column(db.Float)
    reviews = db.Column(db.Integer)
    image = db.Column(db.String(255))
    color = db.Column(db.String(100))
    earPlacement = db.Column(db.String(100))
    formFactor = db.Column(db.String(100))
    noiseControl = db.Column(db.String(100))
    category = db.Column(db.String(100))
    about = db.Column(db.Text)
    extra_attributes = db.Column(db.JSON)

class Banner(db.Model):
    __tablename__ = 'banners'
    id = db.Column(db.String(100), primary_key=True)
    image = db.Column(db.String(255))
    alt_text = db.Column(db.String(255))

class HomepageSection(db.Model):
    __tablename__ = 'homepage_sections'
    id = db.Column(db.String(100), primary_key=True)
    title = db.Column(db.String(255))
    see_more_text = db.Column(db.String(100))
    see_more_link = db.Column(db.String(255))

class HomepageSectionItem(db.Model):
    __tablename__ = 'homepage_section_items'
    id = db.Column(db.String(100), primary_key=True)
    homepage_section_id = db.Column(db.String(100), db.ForeignKey('homepage_sections.id'))
    image = db.Column(db.String(255))
    alt_text = db.Column(db.String(255))
    label = db.Column(db.String(255))

class RelatedItem(db.Model):
    __tablename__ = 'related_items'
    id = db.Column(db.String(100), primary_key=True)
    image = db.Column(db.String(255))
    alt_text = db.Column(db.String(255))

class MoreSection(db.Model):
    __tablename__ = 'more_sections'
    id = db.Column(db.String(100), primary_key=True)
    title = db.Column(db.String(255))
    see_more_text = db.Column(db.String(100))
    see_more_link = db.Column(db.String(255))

class MoreSectionItem(db.Model):
    __tablename__ = 'more_section_items'
    id = db.Column(db.String(100), primary_key=True)
    section_id = db.Column(db.String(100), db.ForeignKey('more_sections.id'))
    image = db.Column(db.String(255))
    alt_text = db.Column(db.String(255))
    label = db.Column(db.String(255))

class MoreItem(db.Model):
    __tablename__ = 'more_items'
    id = db.Column(db.String(100), primary_key=True)
    image = db.Column(db.String(255))
    alt_text = db.Column(db.String(255))

class TopPick(db.Model):
    __tablename__ = 'toppicks'
    id = db.Column(db.String(100), primary_key=True)
    image = db.Column(db.String(255))
    alt_text = db.Column(db.String(255))

class BestSeller(db.Model):
    __tablename__ = 'bestsellers'
    id = db.Column(db.String(100), primary_key=True)
    image = db.Column(db.String(255))
    alt_text = db.Column(db.String(255))

class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.String(100), primary_key=True)
    product_id = db.Column(db.String(100), db.ForeignKey('products.id'), nullable=False)
    user_id = db.Column(db.String(100))
    user_name = db.Column(db.String(255))
    rating = db.Column(db.Float)
    title = db.Column(db.String(255))
    comment = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    helpful = db.Column(db.Integer, default=0)
    verified = db.Column(db.Boolean, default=False)

class Wishlist(db.Model):
    __tablename__ = 'wishlist'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.String(100), db.ForeignKey('users.id'), nullable=True)
    product_id = db.Column(db.String(100), db.ForeignKey('products.id'), nullable=True)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.String(100), primary_key=True)
    username = db.Column(db.String(255), unique=False, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Cart(db.Model):
    __tablename__ = 'cart'
    id = db.Column(db.String(100), primary_key=True)
    user_id = db.Column(db.String(100))
    product_id = db.Column(db.String(100))
    quantity = db.Column(db.Integer)

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.String(100), primary_key=True)
    user_id = db.Column(db.String(100))
    total_amount = db.Column(db.Integer)  
    status = db.Column(db.String(50))
    order_date = db.Column(db.DateTime, server_default=db.func.current_timestamp())

    # New shipping address fields
    full_name = db.Column(db.String(255))
    phone = db.Column(db.String(20))
    pincode = db.Column(db.String(20))
    address = db.Column(db.Text)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.String(100), primary_key=True)
    order_id = db.Column(db.String(100), db.ForeignKey('orders.id'))
    product_id = db.Column(db.String(100))
    quantity = db.Column(db.Integer)
    price = db.Column(db.Integer)

class Address(db.Model):
    __tablename__ = 'addresses'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.String(100), nullable=True)
    fullName = db.Column('full_name', db.String(255), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    pincode = db.Column(db.String(20), nullable=True)
    address = db.Column(db.Text, nullable=True)
    city = db.Column(db.String(100), nullable=True)
    state = db.Column(db.String(100), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "userId": self.user_id,
            "fullName": self.fullName,
            "phone": self.phone,
            "pincode": self.pincode,
            "address": self.address,
            "city": self.city,
            "state": self.state
        }

# Routes

@app.route('/api/categories')
def get_categories():
    categories = Category.query.all()
    return jsonify([{'id': c.id, 'name': c.name} for c in categories])

@app.route('/api/products')
def get_products():
    products = Product.query.all()
    return jsonify([
        {
            'id': p.id,
            'name': p.name,
            'brand': p.brand,
            'price': p.price,
            'mrp': p.mrp,
            'discount': p.discount,
            'rating': p.rating,
            'reviews': p.reviews,
            'image': p.image,
            'color': p.color,
            'earPlacement': p.earPlacement,
            'formFactor': p.formFactor,
            'noiseControl': p.noiseControl,
            'category': p.category,
            'about': p.about,
            'extra_attributes': p.extra_attributes
        } for p in products
    ])

@app.route('/api/banners')
def get_banners():
    banners = Banner.query.all()
    return jsonify([{'id': b.id, 'image': b.image, 'alt_text': b.alt_text} for b in banners])

@app.route('/api/homepage-sections')
def get_homepage_sections():
    sections = HomepageSection.query.all()
    result = []
    for section in sections:
        items = HomepageSectionItem.query.filter_by(homepage_section_id=section.id).all()
        result.append({
            'id': section.id,
            'title': section.title,
            'see_more_text': section.see_more_text,
            'see_more_link': section.see_more_link,
            'items': [{'id': i.id, 'image': i.image, 'alt_text': i.alt_text, 'label': i.label} for i in items]
        })
    return jsonify(result)

@app.route('/api/related-items')
def get_related_items():
    items = RelatedItem.query.all()
    return jsonify([{'id': i.id, 'image': i.image, 'alt_text': i.alt_text} for i in items])

@app.route('/api/more-sections')
def get_more_sections():
    sections = MoreSection.query.all()
    result = []
    for section in sections:
        items = MoreSectionItem.query.filter_by(section_id=section.id).all()
        result.append({
            'id': section.id,
            'title': section.title,
            'see_more_text': section.see_more_text,
            'see_more_link': section.see_more_link,
            'items': [{'id': i.id, 'image': i.image, 'alt_text': i.alt_text, 'label': i.label} for i in items]
        })
    return jsonify(result)

@app.route('/api/more-items')
def get_more_items():
    items = MoreItem.query.all()
    return jsonify([{'id': i.id, 'image': i.image, 'alt_text': i.alt_text} for i in items])

@app.route('/api/top-picks')
def get_top_picks():
    picks = TopPick.query.all()
    return jsonify([{'id': p.id, 'image': p.image, 'alt_text': p.alt_text} for p in picks])

@app.route('/api/best-sellers')
def get_best_sellers():
    sellers = BestSeller.query.all()
    return jsonify([{'id': s.id, 'image': s.image, 'alt_text': s.alt_text} for s in sellers])

@app.route('/api/reviews/<product_id>')
def get_reviews(product_id):
    reviews = Review.query.filter_by(product_id=product_id).all()
    return jsonify([
        {
            'id': r.id,
            'user_id': r.user_id,
            'user_name': r.user_name,
            'rating': r.rating,
            'title': r.title,
            'comment': r.comment,
            'date': r.date.isoformat() if r.date else None,
            'helpful': r.helpful,
            'verified': r.verified
        } for r in reviews
    ])

@app.route('/api/reviews', methods=['POST'])
def add_review():
    try:
        data = request.json
        required_fields = ['product_id', 'user_id', 'user_name', 'rating', 'title', 'comment']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        review_id = data.get('id') or str(uuid.uuid4())
        
        new_review = Review(
            id=review_id,
            product_id=data['product_id'],
            user_id=data['user_id'],
            user_name=data['user_name'],
            rating=float(data['rating']),
            title=data['title'],
            comment=data['comment'],
            helpful=data.get('helpful', 0),
            verified=data.get('verified', False)
        )
        
        db.session.add(new_review)
        db.session.commit()
        
        return jsonify({
            'id': new_review.id,
            'product_id': new_review.product_id,
            'user_id': new_review.user_id,
            'user_name': new_review.user_name,
            'rating': new_review.rating,
            'title': new_review.title,
            'comment': new_review.comment,
            'date': new_review.date.isoformat() if new_review.date else None,
            'helpful': new_review.helpful,
            'verified': new_review.verified
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to add review: {str(e)}'}), 500

@app.route('/api/wishlist')
def get_wishlist():
    user_id = request.args.get('userId')
    if not user_id:
        return jsonify([]), 200
    
    try:
        wishlist_query = db.session.query(Wishlist, Product).join(
            Product, Wishlist.product_id == Product.id
        ).filter(Wishlist.user_id == user_id)
        
        wishlist_items = wishlist_query.all()
        
        result = []
        for wishlist_item, product in wishlist_items:
            result.append({
                'id': wishlist_item.id,
                'userId': wishlist_item.user_id,
                'productId': wishlist_item.product_id,
                'name': product.name,
                'price': product.price,
                'image': product.image,
                'brand': product.brand
            })
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error fetching wishlist: {e}")
        return jsonify([]), 200

@app.route('/api/wishlist', methods=['POST'])
def add_to_wishlist():
    try:
        data = request.json
        if not data.get('userId') or not data.get('productId'):
            return jsonify({'error': 'Missing userId or productId'}), 400
        
        existing_item = Wishlist.query.filter_by(
            user_id=data['userId'], 
            product_id=data['productId']
        ).first()
        
        if existing_item:
            return jsonify({'error': 'Item already in wishlist'}), 400
        
        new_item = Wishlist(
            user_id=data['userId'],
            product_id=data['productId']
        )
        
        db.session.add(new_item)
        db.session.commit()
        
        product = Product.query.get(data['productId'])
        
        return jsonify({
            'id': new_item.id,
            'userId': new_item.user_id,
            'productId': new_item.product_id,
            'name': product.name if product else '',
            'price': product.price if product else 0,
            'image': product.image if product else '',
            'brand': product.brand if product else ''
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Error adding to wishlist: {e}")
        return jsonify({'error': f'Failed to add to wishlist: {str(e)}'}), 500

@app.route('/api/wishlist/<int:wishlist_id>', methods=['DELETE'])
def remove_from_wishlist(wishlist_id):
    try:
        wishlist_item = Wishlist.query.get(wishlist_id)
        if not wishlist_item:
            return jsonify({'error': 'Wishlist item not found'}), 404
        
        db.session.delete(wishlist_item)
        db.session.commit()
        
        return jsonify({'message': 'Item removed from wishlist'}), 200
        
    except Exception as e:
        db.session.rollback()
        print(f"Error removing from wishlist: {e}")
        return jsonify({'error': f'Failed to remove from wishlist: {str(e)}'}), 500

@app.route('/api/users/<user_id>')
def get_user(user_id):
    user = User.query.get(user_id)
    if user:
        return jsonify({
            'id': user.id, 
            'username': user.username, 
            'email': user.email,
            'phone': user.phone
        })
    return jsonify({'error': 'User not found'}), 404

@app.route('/api/users/<user_id>', methods=['PUT'])
def update_user(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        if 'username' in data:
            new_username = data['username']
            existing_user = User.query.filter(
                User.username == new_username, 
                User.id != user_id
            ).first()
            if existing_user:
                return jsonify({'error': 'Username already taken'}), 400
            user.username = new_username
        
        if 'email' in data:
            new_email = data['email']
            existing_user = User.query.filter(
                User.email == new_email, 
                User.id != user_id
            ).first()
            if existing_user:
                return jsonify({'error': 'Email already taken'}), 400
            user.email = new_email
        
        if 'phone' in data:
            phone_str = str(data['phone']).strip()
            if len(phone_str) > 20:
                return jsonify({'error': 'Phone number too long (max 20 characters)'}), 400
            user.phone = phone_str if phone_str else None
        
        if 'password' in data:
            user.set_password(data['password'])
        
        db.session.commit()
        
        return jsonify({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'phone': user.phone,
            'message': 'User updated successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update user: {str(e)}'}), 500

@app.route('/api/cart/<user_id>')
def get_cart(user_id):
    cart_items = Cart.query.filter_by(user_id=user_id).all()
    return jsonify([
        {
            'id': c.id,
            'product_id': c.product_id,
            'quantity': c.quantity
        } for c in cart_items
    ])

@app.route('/api/orders/<user_id>')
def get_orders(user_id):
    orders = Order.query.filter_by(user_id=user_id).all()
    result = []
    for order in orders:
        order_items = OrderItem.query.filter_by(order_id=order.id).all()
        result.append({
            'id': order.id,
            'date': order.order_date.isoformat() if order.order_date else None,
            'status': order.status,
            'fullName': order.full_name,
            'phone': order.phone,
            'pincode': order.pincode,
            'address': order.address,
            'city': order.city,
            'state': order.state,
            'items': [
                {
                    'product_id': item.product_id,
                    'quantity': item.quantity,
                    'price': item.price
                } for item in order_items
            ]
        })
    return jsonify(result)

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json
    user_id = data.get('id') or str(uuid.uuid4())
    if User.query.filter((User.email == data['email']) | (User.username == data['username'])).first():
        return jsonify({'error': 'User already exists'}), 400
    new_user = User(id=user_id, username=data['username'], email=data['email'])
    new_user.set_password(data['password'])
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully'})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    if user and user.check_password(data['password']):
        return jsonify({'message': 'Login successful', 'user_id': user.id})
    else:
        return jsonify({'error': 'Invalid email or password'}), 401

@app.route('/api/addresses')
def get_addresses():
    user_id = request.args.get('userId')
    if not user_id:
        return jsonify([]), 200
    addresses = Address.query.filter_by(user_id=user_id).all()
    return jsonify([addr.to_dict() for addr in addresses])

@app.route('/api/addresses', methods=['POST'])
def add_address():
    data = request.json
    new_addr = Address(
        user_id=data.get('userId'),
        fullName=data.get('fullName'),
        phone=data.get('phone'),
        pincode=data.get('pincode'),
        address=data.get('address'),
        city=data.get('city'),
        state=data.get('state')
    )
    db.session.add(new_addr)
    db.session.commit()
    return jsonify({'message': 'Address added.'}), 201

@app.route('/api/addresses/<int:address_id>', methods=['PUT'])
def update_address(address_id):
    data = request.json
    addr = Address.query.get(address_id)
    if not addr:
        return jsonify({'error': 'Address not found.'}), 404
    for key in ['fullName', 'phone', 'pincode', 'address', 'city', 'state']:
        if key in data:
            setattr(addr, key, data[key])
    db.session.commit()
    return jsonify({'message': 'Address updated.'})

@app.route('/api/addresses/<int:address_id>', methods=['DELETE'])
def delete_address(address_id):
    addr = Address.query.get(address_id)
    if not addr:
        return jsonify({'error': 'Address not found.'}), 404
    db.session.delete(addr)
    db.session.commit()
    return jsonify({'message': 'Address deleted.'})

@app.route('/api/orders', methods=['POST'])
def place_order():
    try:
        data = request.json
        user_id = data.get('userId')
        if not user_id:
            return jsonify({'error': 'Missing userId'}), 400
            
        items = data.get('items', [])
        if not items:
            return jsonify({'error': 'No items in order'}), 400
        total_amount = data.get('total', 0)
        address = data.get('address', {})

        order = Order(
            id=str(uuid.uuid4()),
            user_id=user_id,
            total_amount=int(total_amount) if total_amount else 0,
            status=data.get('status', 'Pending'),
            full_name=address.get('fullName'),
            phone=address.get('phone'),
            pincode=address.get('pincode'),
            address=address.get('address'),
            city=address.get('city'),
            state=address.get('state')
        )
        db.session.add(order)

        for item in items:
            product_id = item.get('productId') or item.get('id')
            if not product_id:
                raise ValueError(f"Missing product ID in item: {item}")
                
            order_item = OrderItem(
                id=str(uuid.uuid4()),
                order_id=order.id,
                product_id=str(product_id),
                quantity=int(item.get('quantity', 1)),
                price=int(item.get('price', 0))
            )
            db.session.add(order_item)

        db.session.commit()
        
        return jsonify({
            'message': 'Order placed successfully', 
            'orderId': order.id,
            'status': order.status
        }), 201
        
    except Exception as e:
        error_msg = f'Failed to place order: {str(e)}'
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'error': error_msg}), 500

if __name__ == '__main__':
    app.run(debug=True)
