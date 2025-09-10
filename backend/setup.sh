#!/bin/bash
# Setup script for AWMP Backend

echo "Setting up AWMP Backend with uv..."

# Create virtual environment with uv
uv venv

# Activate virtual environment
source .venv/bin/activate

# Install dependencies from requirements.txt
uv pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file - please update with your database credentials"
fi

# Initialize database
echo "Initializing database..."
python init_db.py

echo "Setup complete! Run 'source .venv/bin/activate && python run.py' to start the server"
