#!/bin/bash

echo "🏥 HashMedical Backend Setup"
echo "=========================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Install dependencies using venv pip
echo "Installing dependencies..."
/home/ian-mabruk/hashmedical/backend/venv/bin/pip install -r requirements.txt

# Handle database setup
if [ ! -f "hashmedical.db" ]; then
    echo "Creating fresh database..."
    /home/ian-mabruk/hashmedical/backend/venv/bin/python reset_db.py
    if [ -f "seed_data.py" ]; then
        echo "Seeding database with sample data..."
        /home/ian-mabruk/hashmedical/backend/venv/bin/python seed_data.py
    fi
else
    echo "Database exists. If you encounter schema errors, run: python reset_db.py"
fi

echo ""
echo "🚀 Starting HashMedical Backend Server..."
echo "Backend will be available at: http://127.0.0.1:5000"
echo "Default admin login: admin@hashmedical.com / admin123"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the Flask app
/home/ian-mabruk/hashmedical/backend/venv/bin/python app.py