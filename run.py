#!/usr/bin/env python3
"""
Cerebral Stroke Risk Prediction System
Web-based entry point - launches Flask web server
"""

import sys
import os
import webbrowser
import warnings
warnings.filterwarnings('ignore')

def main():
    print("=" * 40)
    print("  STROKE RISK CHECK")
    print("=" * 40)
    print()
    print("  Starting web server...")
    print("  Open: http://localhost:5000")
    print("  Press Ctrl+C to stop")
    print()

    # Open browser after a short delay
    import threading
    threading.Timer(2.0, lambda: webbrowser.open('http://localhost:5000')).start()

    from web.app import app
    app.run(debug=False, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    main()
