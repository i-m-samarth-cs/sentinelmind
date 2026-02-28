import sys, os

# Ensure the project root is on the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.api.server import app, socketio
from app.utils.config import config

if __name__ == "__main__":
    # Use PORT from environment (for Render/Heroku) or fallback to config
    port = int(os.getenv("PORT", config.PORT))
    host = os.getenv("HOST", config.HOST)
    
    print("")
    print("  =========================================")
    print("   SentinelMind Vision Agent")
    print(f"   http://{host}:{port}")
    print("  =========================================")
    print("")
    socketio.run(app, host=host, port=port,
                 debug=False, allow_unsafe_werkzeug=True)
