import os
import sys
import wave
import uuid
import time
from pathlib import Path

# Try importing the resolve API bridge
try:
    from core.resolve_bridge.api import get_resolve
except ImportError:
    # If not running from root, fallback or try to print error
    get_resolve = lambda: None

def export_active_timeline_audio(export_dir: str, file_name: str = "timeline_audio.wav") -> str:
    """
    Exports the active timeline's audio using DaVinci Resolve Scripting API.
    Utilizes the RenderQueue to trigger an audio-only render.
    """
    resolve = get_resolve()
    if not resolve:
        print("WARNING: DaVinci Resolve not found. Returning mock file path.", file=sys.stderr)
        # Mock behavior for testing offline
        return os.path.join(export_dir, file_name)

    project_manager = resolve.GetProjectManager()
    project = project_manager.GetCurrentProject()
    
    if not project:
        raise RuntimeError("No active project found in Resolve.")

    # Create target directory if it doesn't exist
    os.makedirs(export_dir, exist_ok=True)
    target_path = os.path.join(export_dir, file_name)

    # Resolve Render Settings for Audio Only export
    # We attempt a basic audio-only render preset.
    settings = {
        "SelectAllFrames": True,
        "TargetDir": export_dir,
        "CustomName": file_name.replace(".wav", ""),
        "FormatWidth": 1920, # Resolve sometimes requires arbitrary video data even for audio
        "FormatHeight": 1080 
    }
    
    project.DeleteAllRenderJobs()
    # Depending on Resolve version, you might need to load "Audio Only" preset first
    # project.LoadRenderPreset("Audio Only") 
    
    project.SetRenderSettings(settings)
    job_id = project.AddRenderJob()
    
    if not job_id:
        raise RuntimeError("Failed to add render job.")
        
    print("Starting render job for audio extraction...")
    project.StartRendering(job_id)
    
    # Wait for completion
    while project.IsRenderingInProgress():
        time.sleep(1)
        
    print(f"Render complete: {target_path}")
    return target_path


def chunk_audio_wav(input_wav: str, output_dir: str, chunk_length_sec: int = 30) -> list[str]:
    """
    Slices a .wav file into multiple smaller .wav chunks.
    Gemma 4 native audio supports up to 30 second lengths.
    """
    if not os.path.exists(input_wav):
        print(f"WARNING: File {input_wav} does not exist. (Dry run mode?)")
        return []

    os.makedirs(output_dir, exist_ok=True)
    chunked_files = []

    try:
        with wave.open(input_wav, 'rb') as wav_in:
            params = wav_in.getparams()
            channels, sampwidth, framerate, nframes = params[:4]

            frames_per_chunk = chunk_length_sec * framerate
            total_chunks = (nframes + frames_per_chunk - 1) // frames_per_chunk

            for i in range(total_chunks):
                out_name = f"chunk_{i:04d}.wav"
                out_path = os.path.join(output_dir, out_name)
                
                # Check how many frames we can actually read for this chunk
                frames_to_read = min(frames_per_chunk, nframes - (i * frames_per_chunk))
                data = wav_in.readframes(frames_to_read)

                with wave.open(out_path, 'wb') as wav_out:
                    wav_out.setparams((channels, sampwidth, framerate, frames_to_read, params[4], params[5]))
                    wav_out.writeframes(data)
                
                chunked_files.append(out_path)

        return chunked_files
    except Exception as e:
        print(f"Error chunking audio: {e}", file=sys.stderr)
        return []

