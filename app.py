import os
import tempfile
import cv2

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

ALLOWED = {".mp4", ".mov", ".avi", ".mkv", ".webm"}

@app.get("/")
def home():
    return jsonify({
        "app": "RAY-999",
        "version": "V8",
        "status": "running"
    })

@app.get("/health")
def health():
    return jsonify({
        "status": "online",
        "app": "RAY-999",
        "version": "V8",
        "ai_backend": "basic_video_api"
    }), 200

@app.post("/analyze")
def analyze():
    if "video" not in request.files:
        return jsonify({"error": "Video file missing"}), 400

    video = request.files["video"]

    if not video.filename:
        return jsonify({"error": "Select a video"}), 400

    ext = os.path.splitext(video.filename)[1].lower()

    if ext not in ALLOWED:
        return jsonify({"error": "Unsupported video format"}), 400

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=ext, delete=False
        ) as temp:
            temp_path = temp.name
            video.save(temp_path)

        cap = cv2.VideoCapture(temp_path)

        if not cap.isOpened():
            return jsonify({"error": "Cannot read video"}), 400

        fps = cap.get(cv2.CAP_PROP_FPS)
        frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        cap.release()

        duration = frames / fps if fps > 0 else 0

        return jsonify({
            "app": "RAY-999",
            "version": "V8",
            "status": "success",
            "analysis_type": "video_metadata",
            "platform": request.form.get("platform"),
            "editor": request.form.get("editor"),
            "mode": request.form.get("mode"),
            "video": {
                "duration_seconds": round(duration, 2),
                "width": width,
                "height": height,
                "fps": round(fps, 2),
                "frames": int(frames)
            },
            "ai_scene_analysis": "Not implemented yet",
            "recommendations": []
        })

    except Exception:
        app.logger.exception("Video processing failed")
        return jsonify({"error": "Video processing failed"}), 500

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

@app.errorhandler(413)
def too_large(error):
    return jsonify({"error": "Maximum upload size is 100 MB"}), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

