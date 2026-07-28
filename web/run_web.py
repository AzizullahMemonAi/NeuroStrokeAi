import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from web.app import app

if __name__ == '__main__':
    print("=" * 60)
    print("  Cerebral Stroke Risk Prediction - Web Server Starting...")
    print("  Access at: http://localhost:5000")
    print("  For mobile/Android: use your network IP")
    print("  PWA supported: Add to Home Screen on Android")
    print("=" * 60)
    app.run(debug=False, host='0.0.0.0', port=5000)
