#!/bin/bash

# Learning Management System Setup Script

echo "Setting up Learning Management System..."

# Create data directory if it doesn't exist
mkdir -p data

# Copy environment file if it doesn't exist
if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    echo "Created backend/.env from example"
fi

# Install root dependencies
echo "Installing root dependencies..."
npm install

# Install frontend dependencies
echo "Installing frontend dependencies..."
cd frontend && npm install && cd ..

# Install backend dependencies
echo "Installing backend dependencies..."
cd backend && pip install -r requirements.txt && cd ..

echo "Setup complete!"
echo ""
echo "To start the development environment:"
echo "  docker-compose up --build"
echo ""
echo "Or run services individually:"
echo "  Backend: cd backend && uvicorn app.main:app --reload"
echo "  Frontend: cd frontend && npm run dev"