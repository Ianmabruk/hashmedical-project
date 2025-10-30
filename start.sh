#!/bin/bash

echo "🏥 HashMedical - Starting Full Stack Application"
echo "=============================================="

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "Shutting down servers..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Start backend in background
echo "🔧 Starting Backend Server..."
cd backend
./run.sh &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend in background
echo "🎨 Starting Frontend Server..."
cd ../hash
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ HashMedical is now running!"
echo ""
echo "🌐 Frontend: http://localhost:5173"
echo "🔧 Backend:  http://127.0.0.1:5000"
echo "🔐 Admin:    http://localhost:5173/admin-auth"
echo ""
echo "Default admin login:"
echo "Email:    admin@hashmedical.com"
echo "Password: admin123"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID