import os
import sys
from pathlib import Path
from core.ai_engine.audio_extractor import export_active_timeline_audio, chunk_audio_wav
from core.ai_engine.formatter import format_audio_chunk

def generate_animated_subtitles():
    """
    Main pipeline entry point for the Animated Subtitling Plugin.
    Extracts audio, chunks it, queries Gemma 4 natively via Ollama, and 
    prepares the payload for Resolve injection.
    """
    print("Initiating Pipeline: Extract -> Chunk -> Gemma 4 -> TextPlus")
    
    # Define workspace directories
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    cache_dir = project_root / ".cache" / "audio_exports"
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # Step 1: Extract Audio
        print("[1/3] Extracting active timeline audio...")
        master_audio_path = export_active_timeline_audio(export_dir=str(cache_dir))
        
        # Step 2: Chunk Audio into 30s segments
        print("[2/3] Chunking audio into 30-second segments for Gemma 4...")
        chunk_paths = chunk_audio_wav(master_audio_path, output_dir=str(cache_dir))
        
        if not chunk_paths:
            print("Failed to chunk audio. Pipeline aborted.")
            return False

        # Step 3: Run Gemma 4 Analysis sequentially
        print("[3/3] Sending audio chunks natively to Gemma 4 (Ollama)...")
        all_subtitles = []
        for i, chunk_path in enumerate(chunk_paths):
            print(f"  -> Processing chunk {i+1}/{len(chunk_paths)}...")
            result = format_audio_chunk(chunk_path)
            
            if result.get("success"):
                all_subtitles.extend(result.get("data", []))
            else:
                print(f"Error processing chunk {i}: {result.get('error')}", file=sys.stderr)
                
        print("\n=== GENERATED SUBTITLE STRUCTS ===")
        import json
        print(json.dumps(all_subtitles, indent=2))
        
        # Step 4: Inject back to Resolve using TextPlus macro APIs
        from core.resolve_bridge.inject_subtitles import run_injection
        print("\n[4/4] Injecting JSON payload into DaVinci Resolve Text+ timeline...")
        injection_success = run_injection(all_subtitles)
        
        if injection_success:
            print("\nPipeline execution complete. Resolve timeline updated.")
            return True
        else:
            print("\nPipeline execution completed with injection warnings.")
            return False

    except Exception as e:
        print(f"Pipeline failed: {e}", file=sys.stderr)
        return False

if __name__ == "__main__":
    generate_animated_subtitles()

