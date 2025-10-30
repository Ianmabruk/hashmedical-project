# HashMedical - Hospital Equipment E-commerce Platform

A complete full-stack e-commerce platform for selling hospital equipment with admin dashboard, built with React frontend and Flask backend.

## 🏥 Features

### Customer Features
- Browse hospital equipment catalog
- Add items to cart and checkout
- Contact form for inquiries
- Responsive design for all devices

### Admin Features
- Secure admin authentication (JWT)
- Product management (add, edit, delete)
- Order management and status updates
- Customer message management
- Analytics dashboard with charts
- Image upload for products

## 🚀 Quick Start

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Run the setup script:**
   ```bash
   ./run.sh
   ```
   
   This will:
   - Create a Python virtual environment
   - Install all dependencies
   - Seed the database with sample products
   - Start the Flask server on http://127.0.0.1:5000

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd hash
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```
   
   The frontend will be available at http://localhost:5173

## 🔐 Default Admin Credentials

- **Email:** admin@hashmedical.com
- **Password:** admin123

## 📁 Project Structure

```
hashmedical/
├── backend/                 # Flask backend
│   ├── app.py              # Main Flask application
│   ├── requirements.txt    # Python dependencies
│   ├── seed_data.py       # Database seeding script
│   ├── run.sh             # Setup and run script
│   └── hashmedical.db     # SQLite database (created automatically)
├── hash/                   # React frontend
│   ├── src/
│   │   ├── admin/         # Admin dashboard components
│   │   ├── components/    # Reusable components
│   │   ├── context/       # React context (cart)
│   │   ├── pages/         # Main pages
│   │   └── assets/        # Static assets
│   ├── public/            # Public assets
│   └── package.json       # Node.js dependencies
└── README.md              # This file
```

## 🛠 API Endpoints

### Public Endpoints
- `GET /api/products/` - Get all products
- `POST /api/orders/` - Create new order
- `POST /api/contact/` - Send contact message

### Admin Endpoints (JWT Required)
- `POST /api/admin/signup` - Admin registration
- `POST /api/admin/login` - Admin login
- `POST /api/products/` - Add new product
- `DELETE /api/products/:id` - Delete product
- `POST /api/products/upload` - Upload product image
- `GET /api/orders/` - Get all orders
- `PUT /api/orders/:id/status` - Update order status
- `GET /api/contact/` - Get contact messages
- `GET /api/analytics/` - Get dashboard analytics

## 🎨 Tech Stack

### Frontend
- **React 19** - UI framework
- **React Router** - Client-side routing
- **Recharts** - Charts and analytics
- **CSS3** - Custom styling with modern design

### Backend
- **Flask** - Python web framework
- **SQLAlchemy** - Database ORM
- **Flask-JWT-Extended** - JWT authentication
- **SQLite** - Database
- **Flask-CORS** - Cross-origin resource sharing

## 🔧 Development

### Adding New Products
1. Login to admin dashboard at `/admin-auth`
2. Navigate to Products section
3. Fill out the product form with name, price, description
4. Upload an image (optional)
5. Click "Add Product"

### Managing Orders
1. Go to Orders section in admin dashboard
2. View customer details and order items
3. Update order status (pending/completed)
4. Track order analytics

### Customizing Styles
- Main styles are in `hash/src/index.css`
- Admin-specific styles included for dark theme
- Responsive design for mobile devices

## 🚀 Production Deployment

### Backend
1. Use a production WSGI server like Gunicorn
2. Set up a proper database (PostgreSQL recommended)
3. Configure environment variables for secrets
4. Set up file storage (AWS S3, Cloudinary, etc.)

### Frontend
1. Build the production bundle: `npm run build`
2. Serve static files with nginx or similar
3. Update API URL in environment variables

## 📝 Environment Variables

Create a `.env` file in the root directory:

```env
VITE_API_URL=http://127.0.0.1:5000
```

For production, update this to your backend URL.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For support or questions:
- Email: support@hashmedical.com
- Create an issue in the repository
- Check the documentation

---

**HashMedical** - Trusted hospital equipment, delivered fast. 🏥✨