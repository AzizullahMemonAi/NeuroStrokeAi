#!/usr/bin/env bash
# Exit on error
set -o errexit

echo "Starting Gunicorn server..."
# Using gunicorn config file for production-safe settings
exec gunicorn web.app:app -c gunicorn.conf.py
