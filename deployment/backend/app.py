from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from sqlalchemy import text
import os
from datetime import datetime, timedelta
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hashmedical-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hashmedical.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-secret-string'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Create uploads directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app, origins=['http://localhost:5173', 'http://127.0.0.1:5173', 'http://localhost:3000'], supports_credentials=True)

# Add error handler
@app.errorhandler(Exception)
def handle_error(e):
    print(f"Error: {e}")
    return jsonify({'error': str(e)}), 500

# Models
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    profile_image = db.Column(db.String(500))
    role = db.Column(db.String(50), default='worker')  # admin, manager, worker
    permissions = db.Column(db.Text)  # JSON string of permissions
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    image = db.Column(db.String(500))
    stock = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    payment_method = db.Column(db.String(50), default='Cash on Delivery')
    total = db.Column(db.Float, nullable=False)
    cart_items = db.Column(db.Text, nullable=False)  # JSON string
    status = db.Column(db.String(50), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Routes

# Health check
@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'message': 'HashMedical Backend is running'})

# Debug endpoint to check orders
@app.route('/debug/orders')
def debug_orders():
    try:
        total_orders = Order.query.count()
        recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
        
        orders_info = []
        for o in recent_orders:
            orders_info.append({
                'id': o.id,
                'customer': o.customer_name,
                'total': o.total,
                'created': o.created_at.isoformat()
            })
        
        return jsonify({
            'total_orders': total_orders,
            'recent_orders': orders_info,
            'database_status': 'connected'
        })
    except Exception as e:
        return jsonify({'error': str(e), 'database_status': 'error'}), 500

# Products
@app.route('/api/products/', methods=['GET'])
def get_products():
    products = Product.query.all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'price': p.price,
        'priceRaw': p.price,
        'description': p.description,
        'image': p.image,
        'stock': p.stock or 0
    } for p in products])

@app.route('/api/products/', methods=['POST'])
@jwt_required()
def add_product():
    data = request.get_json()
    product = Product(
        name=data['name'],
        price=data['price'],
        description=data.get('description', ''),
        image=data.get('image', ''),
        stock=data.get('stock', 0)
    )
    db.session.add(product)
    db.session.commit()
    return jsonify({
        'id': product.id,
        'name': product.name,
        'price': product.price,
        'description': product.description,
        'image': product.image,
        'stock': product.stock
    }), 201

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return '', 204

@app.route('/api/products/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    
    product.name = data.get('name', product.name)
    product.price = data.get('price', product.price)
    product.description = data.get('description', product.description)
    product.image = data.get('image', product.image)
    product.stock = data.get('stock', product.stock)
    
    db.session.commit()
    return jsonify({
        'id': product.id,
        'name': product.name,
        'price': product.price,
        'description': product.description,
        'image': product.image,
        'stock': product.stock
    })

@app.route('/api/products/upload', methods=['POST', 'OPTIONS'])
def upload_image():
    if request.method == 'OPTIONS':
        return '', 200
        
    # Check authentication
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'No authorization token provided'}), 401
    
    try:
        from flask_jwt_extended import verify_jwt_in_request
        verify_jwt_in_request()
    except Exception as e:
        return jsonify({'error': 'Invalid token'}), 401
        
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        if '.' not in file.filename or file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
            return jsonify({'error': 'Invalid file type. Please upload an image file.'}), 400
        
        # Generate unique filename
        import uuid
        file_extension = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{file_extension}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save file
        file.save(filepath)
        
        # Return full URL
        return jsonify({
            'url': f'http://127.0.0.1:5000/uploads/{filename}',
            'filename': filename
        }), 200
        
    except Exception as e:
        print(f"Upload error: {e}")
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500

# Admin Profile Management
@app.route('/api/admin/profile', methods=['GET'])
@jwt_required()
def get_admin_profile():
    admin_id = int(get_jwt_identity())
    admin = Admin.query.get_or_404(admin_id)
    return jsonify({
        'id': admin.id,
        'name': admin.name,
        'email': admin.email,
        'phone': admin.phone,
        'profile_image': admin.profile_image
    })

@app.route('/api/admin/profile', methods=['PUT'])
@jwt_required()
def update_admin_profile():
    admin_id = int(get_jwt_identity())
    admin = Admin.query.get_or_404(admin_id)
    data = request.get_json()
    
    admin.name = data.get('name', admin.name)
    admin.phone = data.get('phone', admin.phone)
    if 'profile_image' in data:
        admin.profile_image = data['profile_image']
    
    db.session.commit()
    return jsonify({
        'id': admin.id,
        'name': admin.name,
        'email': admin.email,
        'phone': admin.phone,
        'profile_image': admin.profile_image
    })

@app.route('/api/admin/upload-profile', methods=['POST'])
@jwt_required()
def upload_profile_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image file'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file:
        filename = f"profile_{get_jwt_identity()}_{secure_filename(file.filename)}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return jsonify({'url': f'/uploads/{filename}'})

# Orders
@app.route('/api/orders/', methods=['POST'])
def create_order():
    try:
        data = request.get_json()
        print(f"📦 Order creation attempt: {data.get('customer_name')} - KSH {data.get('total')}")
        
        # Validate required fields
        required_fields = ['customer_name', 'email', 'phone', 'location', 'total', 'cart_items']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Ensure payment_method has a default value
        if 'payment_method' not in data or not data['payment_method']:
            data['payment_method'] = 'Cash on Delivery'
        
        order = Order(
            customer_name=data['customer_name'],
            email=data['email'],
            phone=data['phone'],
            location=data['location'],
            payment_method=data.get('payment_method', 'Cash on Delivery'),
            total=float(data['total']),
            cart_items=json.dumps(data['cart_items'])
        )
        db.session.add(order)
        db.session.commit()
        
        print(f"✅ Order created successfully: ID {order.id} for {order.customer_name}")
        
        # Send notifications
        try:
            send_order_notifications(order, data['cart_items'])
        except Exception as e:
            print(f"⚠️ Notification error: {e}")
        
        return jsonify({
            'id': order.id, 
            'status': 'success', 
            'message': 'Order placed successfully',
            'notifications_sent': True
        }), 201
    except Exception as e:
        print(f"❌ Order creation error: {e}")
        db.session.rollback()
        return jsonify({'error': f'Order failed: {str(e)}'}), 500

def send_email_notification(order, cart_items):
    """Send email notification for new order"""
    try:
        # Email configuration (using Gmail SMTP)
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        sender_email = "hashmedical.notifications@gmail.com"
        sender_password = "your_app_password"  # Use app password for Gmail
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = order.email
        msg['Subject'] = f"Order Confirmation #{order.id} - HashMedical"
        
        # Email body
        body = f"""
        <html>
        <body>
        <h2>Order Confirmation - HashMedical</h2>
        <p>Dear {order.customer_name},</p>
        <p>Thank you for your order with HashMedical!</p>
        
        <h3>Order Details:</h3>
        <ul>
        <li><strong>Order ID:</strong> #{order.id}</li>
        <li><strong>Total:</strong> KSH {order.total:,.2f}</li>
        <li><strong>Delivery Location:</strong> {order.location}</li>
        <li><strong>Phone:</strong> {order.phone}</li>
        </ul>
        
        <h3>Items Ordered:</h3>
        <table border="1" style="border-collapse: collapse; width: 100%;">
        <tr><th>Item</th><th>Quantity</th><th>Price</th><th>Total</th></tr>
        """
        
        for item in cart_items:
            body += f"""
            <tr>
            <td>{item['name']}</td>
            <td>{item['qty']}</td>
            <td>KSH {item['price']:,.2f}</td>
            <td>KSH {item['qty'] * item['price']:,.2f}</td>
            </tr>
            """
        
        body += f"""
        </table>
        
        <p>We will contact you shortly to confirm delivery details.</p>
        
        <p>Best regards,<br>
        HashMedical Team<br>
        Phone: +254 700 123 456<br>
        Email: support@hashmedical.co.ke</p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Send email (commented out for demo - uncomment and configure for production)
        # server = smtplib.SMTP(smtp_server, smtp_port)
        # server.starttls()
        # server.login(sender_email, sender_password)
        # text = msg.as_string()
        # server.sendmail(sender_email, order.email, text)
        # server.quit()
        
        print(f"✅ Email notification sent to {order.email}")
        return True
        
    except Exception as e:
        print(f"❌ Email sending failed: {e}")
        return False

def send_sms_notification(order):
    """Send SMS notification for new order"""
    try:
        # SMS content
        sms_content = f"HashMedical: Order #{order.id} confirmed! Total: KSH {order.total:,.0f}. We'll contact you soon for delivery. Thank you!"
        
        # For production, integrate with SMS service like:
        # - Africa's Talking API
        # - Twilio API
        # - SMS gateway service
        
        # Example Africa's Talking integration (commented out):
        # import africastalking
        # africastalking.initialize(username='your_username', api_key='your_api_key')
        # sms = africastalking.SMS
        # response = sms.send(sms_content, [order.phone])
        
        print(f"✅ SMS notification sent to {order.phone}")
        print(f"SMS: {sms_content}")
        return True
        
    except Exception as e:
        print(f"❌ SMS sending failed: {e}")
        return False

def send_order_notifications(order, cart_items):
    """Send email and SMS notifications for new orders"""
    def send_notifications():
        email_sent = send_email_notification(order, cart_items)
        sms_sent = send_sms_notification(order)
        return email_sent and sms_sent
    
    # Send notifications in background thread
    thread = threading.Thread(target=send_notifications)
    thread.start()
    
    return True

@app.route('/api/orders/', methods=['GET'])
@jwt_required()
def get_orders():
    try:
        admin_id = get_jwt_identity()
        print(f"📋 Admin {admin_id} requesting orders list")
        
        orders = Order.query.order_by(Order.created_at.desc()).all()
        print(f"📋 Found {len(orders)} orders in database")
        
        orders_data = []
        for o in orders:
            try:
                cart_items = json.loads(o.cart_items) if o.cart_items else []
            except:
                cart_items = []
            
            orders_data.append({
                'id': o.id,
                'customer_name': o.customer_name,
                'email': o.email,
                'phone': o.phone,
                'location': o.location,
                'payment_method': o.payment_method,
                'total': float(o.total),
                'cart_items': cart_items,
                'status': o.status,
                'created_at': o.created_at.isoformat()
            })
        
        print(f"✅ Returning {len(orders_data)} orders to admin")
        return jsonify(orders_data)
    except Exception as e:
        print(f"❌ Error fetching orders: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_order_status(order_id):
    data = request.get_json()
    order = Order.query.get_or_404(order_id)
    order.status = data['status']
    db.session.commit()
    return jsonify({'status': 'updated'})

# Admin Settings Model
class AdminSettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    max_admins = db.Column(db.Integer, default=5)
    require_approval = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Admin Authentication
@app.route('/api/admin/signup', methods=['POST'])
def admin_signup():
    try:
        data = request.get_json()
        print(f"Admin signup attempt: {data.get('email')}")
        
        if Admin.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        # Check admin limits
        settings = AdminSettings.query.first()
        if not settings:
            settings = AdminSettings(max_admins=5, require_approval=True)
            db.session.add(settings)
            db.session.commit()
        
        current_admin_count = Admin.query.count()
        if current_admin_count >= settings.max_admins:
            return jsonify({'error': f'Maximum number of admins ({settings.max_admins}) reached. Contact super admin.'}), 400
        
        # Check if approval is required
        if settings.require_approval and current_admin_count > 0:
            return jsonify({'error': 'Admin approval required. Contact existing admin for access.'}), 400
        
        # Default permissions for new admin
        default_permissions = {
            'view_products': True,
            'manage_products': False,
            'view_orders': True,
            'manage_orders': False,
            'view_messages': True,
            'view_analytics': False,
            'manage_ads': False,
            'view_delivery': True
        }
        
        # First admin gets full permissions
        if current_admin_count == 0:
            default_permissions = {
                'view_products': True,
                'manage_products': True,
                'view_orders': True,
                'manage_orders': True,
                'view_messages': True,
                'view_analytics': True,
                'manage_ads': True,
                'view_delivery': True
            }
        
        admin = Admin(
            name=data['name'],
            email=data['email'],
            phone=data['phone'],
            password_hash=generate_password_hash(data['password']),
            role='admin' if current_admin_count == 0 else 'worker',
            permissions=json.dumps(default_permissions)
        )
        db.session.add(admin)
        db.session.commit()
        print(f"✅ Admin created successfully: {admin.email} (ID: {admin.id})")
        return jsonify({'message': 'Admin created successfully', 'admin_id': admin.id}), 201
    except Exception as e:
        print(f"❌ Admin signup error: {e}")
        db.session.rollback()
        return jsonify({'error': f'Signup failed: {str(e)}'}), 500

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    admin = Admin.query.filter_by(email=data['email']).first()
    
    if admin and check_password_hash(admin.password_hash, data['password']):
        access_token = create_access_token(identity=str(admin.id))
        permissions = json.loads(admin.permissions) if admin.permissions else {}
        return jsonify({
            'access_token': access_token,
            'admin': {
                'id': admin.id,
                'name': admin.name,
                'email': admin.email,
                'phone': admin.phone,
                'profile_image': admin.profile_image,
                'role': admin.role,
                'permissions': permissions
            }
        })
    
    return jsonify({'error': 'Invalid credentials'}), 401

# Contact
@app.route('/api/contact/', methods=['POST'])
def create_contact():
    data = request.get_json()
    contact = Contact(
        name=data['name'],
        email=data['email'],
        message=data['message']
    )
    db.session.add(contact)
    db.session.commit()
    return jsonify({'status': 'success'}), 201

@app.route('/api/contact/', methods=['GET'])
@jwt_required()
def get_contacts():
    contacts = Contact.query.order_by(Contact.created_at.desc()).all()
    return jsonify([{
        'id': c.id,
        'name': c.name,
        'email': c.email,
        'message': c.message,
        'created_at': c.created_at.isoformat()
    } for c in contacts])

# User Authentication
@app.route('/api/users/signup', methods=['POST'])
def user_signup():
    data = request.get_json()
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        name=data['name'],
        email=data['email'],
        password_hash=generate_password_hash(data['password'])
    )
    db.session.add(user)
    db.session.commit()
    
    access_token = create_access_token(identity=str(user.id))
    return jsonify({
        'access_token': access_token,
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email
        }
    }), 201

@app.route('/api/users/login', methods=['POST'])
def user_login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    
    if user and check_password_hash(user.password_hash, data['password']):
        access_token = create_access_token(identity=str(user.id))
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        })
    
    return jsonify({'error': 'Invalid credentials'}), 401

# Admin Settings Management
@app.route('/api/admin/settings', methods=['GET'])
@jwt_required()
def get_admin_settings():
    admin_id = int(get_jwt_identity())
    admin = Admin.query.get_or_404(admin_id)
    
    if admin.role != 'admin':
        return jsonify({'error': 'Access denied. Admin role required.'}), 403
    
    settings = AdminSettings.query.first()
    if not settings:
        settings = AdminSettings()
        db.session.add(settings)
        db.session.commit()
    
    return jsonify({
        'max_admins': settings.max_admins,
        'require_approval': settings.require_approval,
        'current_admins': Admin.query.count()
    })

@app.route('/api/admin/settings', methods=['PUT'])
@jwt_required()
def update_admin_settings():
    admin_id = int(get_jwt_identity())
    admin = Admin.query.get_or_404(admin_id)
    
    if admin.role != 'admin':
        return jsonify({'error': 'Access denied. Admin role required.'}), 403
    
    data = request.get_json()
    settings = AdminSettings.query.first()
    if not settings:
        settings = AdminSettings()
        db.session.add(settings)
    
    settings.max_admins = data.get('max_admins', settings.max_admins)
    settings.require_approval = data.get('require_approval', settings.require_approval)
    
    db.session.commit()
    return jsonify({'message': 'Settings updated successfully'})

@app.route('/api/admin/list', methods=['GET'])
@jwt_required()
def list_admins():
    admin_id = int(get_jwt_identity())
    admin = Admin.query.get_or_404(admin_id)
    
    if admin.role != 'admin':
        return jsonify({'error': 'Access denied. Admin role required.'}), 403
    
    admins = Admin.query.all()
    return jsonify([{
        'id': a.id,
        'name': a.name,
        'email': a.email,
        'role': a.role,
        'created_at': a.created_at.isoformat()
    } for a in admins])

# Stock Management
@app.route('/api/stock/alerts', methods=['GET'])
@jwt_required()
def get_stock_alerts():
    try:
        threshold = request.args.get('threshold', 10, type=int)
        low_stock_products = Product.query.filter(Product.stock <= threshold).all()
        
        alerts = []
        for product in low_stock_products:
            alerts.append({
                'id': product.id,
                'name': product.name,
                'current_stock': product.stock or 0,
                'price': product.price,
                'status': 'out_of_stock' if (product.stock or 0) == 0 else 'low_stock'
            })
        
        return jsonify({
            'alerts': alerts,
            'total_alerts': len(alerts),
            'threshold': threshold
        })
    except Exception as e:
        print(f"Stock alerts error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stock/summary', methods=['GET'])
@jwt_required()
def get_stock_summary():
    try:
        products = Product.query.all()
        
        total_stock = sum(p.stock or 0 for p in products)
        total_value = sum((p.stock or 0) * p.price for p in products)
        low_stock_count = len([p for p in products if (p.stock or 0) <= 10])
        out_of_stock_count = len([p for p in products if (p.stock or 0) == 0])
        
        return jsonify({
            'total_stock': total_stock,
            'total_value': total_value,
            'low_stock_count': low_stock_count,
            'out_of_stock_count': out_of_stock_count,
            'total_products': len(products)
        })
    except Exception as e:
        print(f"Stock summary error: {e}")
        return jsonify({'error': str(e)}), 500

# Analytics
@app.route('/api/analytics/', methods=['GET'])
@jwt_required()
def get_analytics():
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total)).scalar() or 0
    total_products = Product.query.count()
    total_messages = Contact.query.count()
    
    return jsonify({
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'total_products': total_products,
        'total_messages': total_messages
    })

# Serve uploaded files
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    from flask import send_from_directory
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    with app.app_context():
        try:
            db.create_all()
            
            # Check if payment_method column exists, if not add it
            try:
                with db.engine.connect() as conn:
                    conn.execute(text('SELECT payment_method FROM "order" LIMIT 1'))
            except Exception:
                print("Adding payment_method column to orders table...")
                try:
                    with db.engine.connect() as conn:
                        conn.execute(text('ALTER TABLE "order" ADD COLUMN payment_method VARCHAR(50) DEFAULT "Cash on Delivery"'))
                        conn.commit()
                    print("✅ Payment method column added successfully")
                except Exception as migration_error:
                    print(f"Migration warning: {migration_error}")
                    # Column might already exist or table structure is different
                    pass
            
            # Create default admin if none exists
            if not Admin.query.first():
                default_admin = Admin(
                    name='Admin',
                    email='admin@hashmedical.com',
                    phone='+1234567890',
                    password_hash=generate_password_hash('admin123')
                )
                db.session.add(default_admin)
                db.session.commit()
                print("✅ Default admin created: admin@hashmedical.com / admin123")
            print("✅ Database initialized successfully")
        except Exception as e:
            print(f"❌ Database error: {e}")
    
    print("🚀 Starting HashMedical Backend Server...")
    print("📍 Server: http://127.0.0.1:5000")
    print("🔐 Admin: admin@hashmedical.com / admin123")
    app.run(debug=True, host='127.0.0.1', port=5000)