from app import app, db, Product, Admin
from werkzeug.security import generate_password_hash

def seed_database():
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        # Create default admin
        admin = Admin(
            name='Admin',
            email='admin@hashmedical.com',
            phone='+1234567890',
            password_hash=generate_password_hash('admin123')
        )
        db.session.add(admin)
        
        # Add sample products
        products = [
            {
                'name': 'Hospital Bed - Electric',
                'price': 2500.00,
                'description': 'Premium electric hospital bed with adjustable height and positioning. Includes side rails and IV pole attachment.',
                'image': '/images/bed.png'
            },
            {
                'name': 'Patient Monitor - Vital Signs',
                'price': 3200.00,
                'description': 'Advanced patient monitoring system with ECG, blood pressure, oxygen saturation, and temperature monitoring.',
                'image': '/images/monitor.png'
            },
            {
                'name': 'MRI Scanner - 1.5T',
                'price': 850000.00,
                'description': 'High-field MRI scanner with advanced imaging capabilities. Includes installation and training.',
                'image': '/images/mri.png'
            },
            {
                'name': 'Surgical Light - LED',
                'price': 4500.00,
                'description': 'LED surgical lighting system with adjustable intensity and color temperature. Shadow-free illumination.',
                'image': '/images/lamp.png'
            },
            {
                'name': 'Ultrasound Machine - Portable',
                'price': 15000.00,
                'description': 'Portable ultrasound system with multiple probes. Perfect for bedside diagnostics.',
                'image': 'https://via.placeholder.com/300x200?text=Ultrasound'
            },
            {
                'name': 'Defibrillator - AED',
                'price': 1800.00,
                'description': 'Automated external defibrillator with voice prompts and LCD display. Battery included.',
                'image': 'https://via.placeholder.com/300x200?text=Defibrillator'
            },
            {
                'name': 'X-Ray Machine - Digital',
                'price': 125000.00,
                'description': 'Digital radiography system with high-resolution imaging and PACS integration.',
                'image': 'https://via.placeholder.com/300x200?text=X-Ray'
            },
            {
                'name': 'Ventilator - ICU Grade',
                'price': 25000.00,
                'description': 'Advanced mechanical ventilator for critical care with multiple ventilation modes.',
                'image': 'https://via.placeholder.com/300x200?text=Ventilator'
            }
        ]
        
        for product_data in products:
            product = Product(**product_data)
            db.session.add(product)
        
        db.session.commit()
        print("Database seeded successfully!")
        print("Default admin: admin@hashmedical.com / admin123")
        print(f"Added {len(products)} sample products")

if __name__ == '__main__':
    seed_database()