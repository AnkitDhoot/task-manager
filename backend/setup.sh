#!/bin/bash

echo "Setting up Task Manager Backend..."

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please update .env file with your configuration"
fi

echo "Initializing database..."
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

echo "Setup complete! Run 'source venv/bin/activate' and 'python run.py' to start the server"
