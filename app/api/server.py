import os, threading, time, random
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename
import uuid

from app.cognition.behavior_engine import BehaviorEngine
from app.vision.detector           import ObjectDetector
from app.vision.pose               import PoseDetector
from app.vision.face_analyzer      import FaceAnalyzer
from app.vision.video_processor    import VideoProcessor
from app.analytics.stats           import StatsEngine
from app.alerts.notifier           import Notifier
from app.utils.config              import config

# ── Flask init ───────────────────────────────────────────────
app      = Flask(__name__,
                 template_folder="../../templates",
                 static_folder="../../static")
app.config["SECRET_KEY"] = "sentinelmind-2025"
app.config["UPLOAD_FOLDER"] = "data/uploads"
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500MB max file size
app.config["ALLOWED_EXTENSIONS"] = {"mp4", "avi", "mov", "mkv", "webm", "flv"}

socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# Ensure upload directory exists
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# ── ML pipeline ──────────────────────────────────────────────
engine   = BehaviorEngine()
detector = ObjectDetector(config.MODEL_PATH)
pose_det = PoseDetector()
face_det = FaceAnalyzer()
stats    = StatsEngine()
notifier = Notifier(socketio)

alert_log  = []
is_running = False
lock       = threading.Lock()
ZONES      = list(config.ZONES.keys())

# ── Inference loop ───────────────────────────────────────────
def inference_loop():
    global is_running
    while True:
        with lock:
            if not is_running:
                break
        dets  = detector.detect()
        poses = pose_det.detect()
        face  = face_det.analyze()
        snap  = engine.tick(dets, poses)
        risk  = snap["risk"]
        zone  = random.choice(ZONES)

        hazard = engine.pick_hazard(risk)
        if hazard:
            alert = {
                "id":           len(alert_log) + 1,
                "timestamp":    datetime.now().strftime("%H:%M:%S"),
                "type":         hazard["type"],
                "icon":         hazard["icon"],
                "color":        hazard["color"],
                "msg":          hazard["msg"],
                "severity":     hazard["severity"],
                "risk_score":   risk,
                "zone":         f"Zone {zone} - {config.ZONES[zone]['name']}",
                "action_taken": random.choice([
                    "Audio Warning Issued", "Machine Auto-Paused",
                    "Supervisor Alerted",   "System Override",
                    "Worker Notified"]),
                "detections":   len(dets),
                "faces":        face["dominant_emotion"],
            }
            alert_log.insert(0, alert)
            if len(alert_log) > config.MAX_ALERT_LOG:
                alert_log.pop()
            stats.record(alert)
            notifier.fire(alert)

        if snap.get("seq_event"):
            sv = snap["seq_event"]
            seq_alert = {
                "id":           len(alert_log) + 1,
                "timestamp":    datetime.now().strftime("%H:%M:%S"),
                "type":         "PROCEDURE_SKIP",
                "icon":         ">>",
                "color":        "#f43f5e",
                "msg":          f"Procedure step '{sv['missed_step']}' was skipped",
                "severity":     "HIGH",
                "risk_score":   risk,
                "zone":         f"Zone {zone} - {config.ZONES[zone]['name']}",
                "action_taken": "Workflow Halted",
                "detections":   len(dets),
                "faces":        face["dominant_emotion"],
            }
            alert_log.insert(0, seq_alert)
            stats.record(seq_alert)
            notifier.fire(seq_alert)

        socketio.emit("frame_update", {
            "risk":          risk,
            "fatigue":       round(snap["fatigue"]["fatigue_score"] * 100, 1),
            "attention":     snap["attention"]["attention_score"],
            "anomaly":       snap["anomaly"],
            "eye_state":     snap["fatigue"]["eye_state"],
            "gaze_state":    snap["attention"]["state"],
            "emotion":       face["dominant_emotion"],
            "detections":    len(dets),
            "trend":         engine.trend(20),
            "seq_progress":  snap["sequence"]["progress"],
            "seq_step":      snap["sequence"]["current_step"],
            "stats":         stats.summary(),
            "zone":          zone,
        })
        time.sleep(1.2)

# ── Routes ───────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/status")
def api_status():
    return jsonify({"running": is_running, "stats": stats.summary()})

@app.route("/api/alerts")
def api_alerts():
    return jsonify(alert_log[:50])

@app.route("/api/zones")
def api_zones():
    return jsonify(config.ZONES)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]

@app.route("/api/upload-video", methods=["POST"])
def upload_video():
    """Handle video file upload and start processing"""
    if "video" not in request.files:
        return jsonify({"error": "No video file provided"}), 400
    
    file = request.files["video"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Allowed: mp4, avi, mov, mkv, webm, flv"}), 400
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    filename = secure_filename(file.filename)
    ext = filename.rsplit(".", 1)[1].lower()
    saved_filename = f"{file_id}.{ext}"
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], saved_filename)
    
    try:
        file.save(filepath)
        
        # Start processing in background thread
        def process_video_thread():
            processor = VideoProcessor()
            
            def progress_callback(frame_num, total_frames, frame_result):
                progress = int((frame_num / total_frames) * 100)
                socketio.emit("video_progress", {
                    "file_id": file_id,
                    "progress": progress,
                    "frame": frame_num,
                    "total_frames": total_frames,
                    "current_risk": frame_result.get("risk", 0)
                })
            
            try:
                results = processor.process_video(filepath, progress_callback)
                
                # Emit completion
                socketio.emit("video_complete", {
                    "file_id": file_id,
                    "filename": filename,
                    "results": results
                })
            except Exception as e:
                socketio.emit("video_error", {
                    "file_id": file_id,
                    "error": str(e)
                })
            finally:
                # Clean up uploaded file after processing
                try:
                    if os.path.exists(filepath):
                        os.remove(filepath)
                except:
                    pass
        
        thread = threading.Thread(target=process_video_thread, daemon=True)
        thread.start()
        
        return jsonify({
            "success": True,
            "file_id": file_id,
            "filename": filename,
            "message": "Video upload successful. Processing started."
        })
    
    except Exception as e:
        return jsonify({"error": f"Upload failed: {str(e)}"}), 500

# ── Socket events ─────────────────────────────────────────────
@socketio.on("start")
def on_start():
    global is_running
    with lock:
        already = is_running
        if not already:
            is_running = True
    if not already:
        t = threading.Thread(target=inference_loop, daemon=True)
        t.start()
    emit("status", {"running": True})

@socketio.on("stop")
def on_stop():
    global is_running
    with lock:
        is_running = False
    emit("status", {"running": False})

if __name__ == "__main__":
    port = config.PORT
    print(f"\n  SentinelMind -> http://localhost:{port}\n")
    socketio.run(app, host=config.HOST, port=port,
                 debug=False, allow_unsafe_werkzeug=True)
