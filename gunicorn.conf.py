import multiprocessing
import os

port = os.environ.get("PORT", "5000")
bind = f"0.0.0.0:{port}"

# Worker settings based on Render guidelines
workers = 2
threads = 4

# Timeout and Keepalive
timeout = 120
keepalive = 5

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"
