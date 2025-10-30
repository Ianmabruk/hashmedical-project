#!/bin/bash

echo "🏥 HashMedical Quick Start"
echo "========================="

# Check if backend is running
echo "🔍 Checking backend status..."
if curl -s http://127.0.0.1:5000/api/products/ > /dev/null; then
    echo "✅ Backend is already running on port 5000"
else
    echo "🚀 Starting backend server..."
    cd backend
    /home/ian-mabruk/hashmedical/backend/venv/bin/python app.py &
    BACKEND_PID=$!
    cd ..
    
    # Wait for backend to start
    echo "⏳ Waiting for backend to initialize..."
    sleep 3
    
    if curl -s http://127.0.0.1:5000/api/products/ > /dev/null; then
        echo "✅ Backend started successfully"
    else
        echo "❌ Backend failed to start"
        exit 1
    fi
fi

# Start frontend
echo "🎨 Starting frontend..."
cd hash
npm run dev &
FRONTEND_PID=$!

echo ""
echo "🎉 HashMedical is now running!"
echo ""
echo "🌐 Frontend: http://localhost:5173"
echo "🔧 Backend:  http://127.0.0.1:5000"
echo "🔐 Admin:    http://localhost:5173/admin-auth"
echo ""
echo "Default admin credentials:"
echo "Email:    admin@hashmedical.com"
echo "Password: admin123"
echo ""
echo "Press Ctrl+C to stop servers"

# Wait for user to stop
wait