# TODO: Fix and Connect Backend and Frontend

## Backend Fixes
- [ ] Fix Admin model inconsistency in models.py (duplicate class, use password_hash)
- [ ] Update auth.py to use password_hash consistently
- [ ] Fix app.py imports and blueprint registration for auth
- [ ] Update admin.py to use Flask-JWT-Extended properly
- [ ] Update orders.py to save order items (cart details)
- [ ] Add JWT authentication to protected admin routes

## Frontend Fixes
- [ ] Update Checkout.jsx to send cart items in order payload
- [ ] Ensure AdminAuth.jsx handles JWT token correctly

## Testing
- [ ] Run backend server
- [ ] Run frontend dev server
- [ ] Test product fetching, cart, checkout, contact form, admin login
