#!/bin/bash
set -e

# Change to the script's directory
cd "$(dirname "$0")"

echo "Setting up Frogbit environment..."

# Check requirements
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Install dependencies
echo "Installing/Updating dependencies..."
.venv/bin/pip install --upgrade pip
if [ -f "requirements.txt" ]; then
    .venv/bin/pip install -r requirements.txt
else
    echo "Warning: requirements.txt not found."
fi

echo "Setup complete."
