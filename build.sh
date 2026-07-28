#!/usr/bin/env bash
# Exit on error
set -o errexit

echo "Starting build process..."
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "Build completed successfully."
