# Render Deployment Guide

This repository has been prepared for one-click deployment to [Render](https://render.com/).

## Steps to Deploy

1. Ensure all changes are committed and pushed to your GitHub repository.
2. Log in to Render.
3. Go to **Dashboard** -> **New** -> **Blueprint**.
4. Connect your GitHub repository.
5. Render will automatically detect the `render.yaml` file and configure the service.
6. Click **Apply** to start the deployment.

## Included Files
- `render.yaml`: Blueprint specification for automated Render setup.
- `Procfile` / `start.sh`: Entry points for running the web server using Gunicorn.
- `build.sh`: Build script for dependency installation.
- `requirements.txt`: Python package dependencies for production.
- `runtime.txt`: Specifies the Python version to use.
- `gunicorn.conf.py`: Production configuration for the Gunicorn WSGI server.
- `.env.example`: Template for environment variables.
