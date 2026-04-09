import os
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import sys

# Append the src directory to path so we can import core
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))
from src.core.resolve_bridge.api import get_active_timeline_name

app = FastAPI(title="Resilient Animated Subtitling")

# Mount the web_ui directory to serve static HTML/JS/CSS
base_dir = os.path.dirname(os.path.abspath(__file__))
ui_dir = os.path.join(base_dir, "web_ui")
app.mount("/ui", StaticFiles(directory=ui_dir, html=True), name="ui")

@app.get("/api/status")
async def status():
    timeline = get_active_timeline_name()
    if timeline:
        return {"status": "connected", "timeline": timeline}
    return {"status": "disconnected", "message": "DaVinci Resolve not found or no active timeline."}

@app.post("/api/generate")
async def generate_subtitles():
    # Placeholder for the actual generation logic
    timeline = get_active_timeline_name()
    if not timeline:
        return JSONResponse(status_code=400, content={"error": "DaVinci Resolve is not active."})
    
    return {"status": "success", "message": f"Successfully injected AI Subtitles into timeline: {timeline}"}

def run():
    print("Initializing Resilient Animated Subtitles...")
    print("Starting FastAPI Server on http://localhost:8080/ui")
    uvicorn.run(app, host="127.0.0.1", port=8080)
