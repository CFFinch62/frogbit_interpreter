#!/bin/bash

# Change to the script's directory
cd "$(dirname "$0")"

# Function to run the app
run_app() {
    if [ -f ".venv/bin/python3" ]; then
        .venv/bin/python3 frogbit.py "$@"
    else
        # Fallback if venv is missing (though setup should fix this)
        return 1
    fi
}

echo "Starting Frogbit..."

# Attempt to run. If run_app returns non-zero, or the executed python script returns non-zero...
run_app "$@"
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
    echo ""
    echo "Application failed or environment missing (Exit code: $EXIT_CODE)."
    echo "Running setup script to attempt repair..."
    
    chmod +x setup.sh
    ./setup.sh
    
    SETUP_CODE=$?
    
    if [ $SETUP_CODE -eq 0 ]; then
        echo "Setup successful. Retrying application..."
        run_app "$@"
    else
        echo "Setup failed. Unable to launch application."
        exit $SETUP_CODE
    fi
fi
