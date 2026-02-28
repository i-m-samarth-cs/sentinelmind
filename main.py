import sys, os

# Ensure the project root is on the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.api.server import app, socketio
from app.utils.config import config

if __name__ == "__main__":
    print("")
    print("  =========================================")
    print("   SentinelMind Vision Agent")
    print(f"   http://localhost:{config.PORT}")
    print("  =========================================")
    print("")
    socketio.run(app, host=config.HOST, port=config.PORT,
                 debug=False, allow_unsafe_werkzeug=True)
