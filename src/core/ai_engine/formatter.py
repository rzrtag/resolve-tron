import os
import json
import base64
import requests
from typing import List, Dict, Any

# Required VRAM optimization flags for Ollama + Gemma 4 26B MoE on 8GB Hardware
OLLAMA_ENV_FLAGS = {
    "OLLAMA_FLASH_ATTENTION": "1",
    "OLLAMA_KV_CACHE_TYPE": "q8_0",
    "OLLAMA_NUM_CTX": "8192", # Restrict context window to save memory
    "OLLAMA_NUM_PARALLEL": "1",
    "OLLAMA_MAX_LOADED_MODELS": "1"
}

OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "gemma4:26b"

# Inject into current environment
for k, v in OLLAMA_ENV_FLAGS.items():
    os.environ[k] = v

def _encode_audio_to_base64(filepath: str) -> str:
    """Read a .wav file and return its base64 string representation."""
    with open(filepath, "rb") as audio_file:
        return base64.b64encode(audio_file.read()).decode('utf-8')

def format_audio_chunk(audio_file_path: str) -> Dict[str, Any]:
    """
    Sends a 30-second audio chunk directly to Gemma 4 via Ollama.
    The prompt enforces valid JSON extraction of subtitled sequences prioritizing "emphasis".
    """
    if not os.path.exists(audio_file_path):
        raise FileNotFoundError(f"Audio file not found: {audio_file_path}")

    audio_b64 = _encode_audio_to_base64(audio_file_path)
    
    # Prompt explicitly requesting JSON schema
    prompt = (
        "You are an expert subtitle formatter. Transcribe the audio exactly. "
        "Group the transcribed words into highly readable chunks of 3-5 words. "
        "Identify and wrap exactly one 'emphasis' word per chunk in asterisks *like this* (prioritize strong verbs or nouns). "
        "Return ONLY a valid JSON array of objects with 'chunk' and 'emphasis'. "
        "Example Output:\n"
        "[\n"
        "  {\"chunk\": \"This is the *ultimate* test\", \"emphasis\": \"ultimate\"},\n"
        "  {\"chunk\": \"for our *new* pipeline\", \"emphasis\": \"new\"}\n"
        "]"
    )

    payload = {
        "model": DEFAULT_MODEL,
        "prompt": prompt,
        "images": [audio_b64], # Ollama currently accepts audio in the 'images' array for multimodality
        "stream": False,
        "options": {
            "num_ctx": 4096,
            "num_predict": 512, # Cap generation to prevent runaways
            "temperature": 0.0  # Zero temperature for deterministic JSON structuring
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        
        # Parse output from the 'response' block
        raw_text = result.get('response', '')
        
        # The model may output markdown json blocks, let's strip them
        clean_text = raw_text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]
        if clean_text.startswith("```"):
            clean_text = clean_text[3:]
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]
            
        json_data = json.loads(clean_text)
        return {"success": True, "data": json_data}
        
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"Failed to parse model output as JSON: {raw_text}"}

