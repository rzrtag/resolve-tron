# Session Resume: DaVinci Resolve AI Plugin Monorepo

## 1. Project Objective & Strategy
**Goal:** Build a suite of local, offline, hardware-optimized AI plugins for DaVinci Resolve (starting with "Resilient Animated Subtitling" to replace Submagic).
**The Workaround:** Resolve 19.1 paywalled the UI Manager. We bypass this entirely by using a local FastAPI server + Web browser UI that connects to the DaVinci Resolve Scripting API under the hood.
**Hardware Strategy:** VRAM is limited strictly to 8GB for the MVP. This is accomplished by running tasks sequentially: `Extract Audio` -> `Transcribe via Faster-Whisper` -> `FLUSH VRAM` -> `Format via Gemma 4 E4B` -> `Inject TextPlus Macros via Resolve API`.

## 2. Current State (What We Have Built)
We are currently operating inside of a **Monorepo** architecture in `C:\code`.
- **Phase 1 (Scaffolding):** Complete. `.venv` is set up, `launch.py` is ready, and the directory tree strictly separates `core/` (shared libraries) from `plugins/` (individual products).
- **Phase 2 (Control Panel & Bridge):** Complete. 
  - The `FastAPI` instance is built in `src/plugins/animated_subtitles/main.py`.
  - The Frontend Web UI (Avant-Garde Dark Mode) is built in `src/plugins/animated_subtitles/web_ui/`.
  - The bridging script to fetch the active timeline via `DaVinciResolveScript` is located in `src/core/resolve_bridge/api.py`.

## 3. Next Immediate Steps (Phase 3)
In the next session, development immediately transitions to the heavy-lifting AI engine in `src/core/ai_engine/`:
1. Implement the local audio extraction logic (exporting dialogue from the active timeline).
2. Wire up `Faster-Whisper (Int8)` to transcribe the audio into timestamped chunks.
3. Validate the `torch.cuda.empty_cache()` function to ensure the 8GB limit is respected immediately after transcription.
4. Integrate `Gemma 4` (via Ollama or direct quantization) with the prompt instruction to stylistically chunk the subtitles and identify "emphasis" words.

## 4. How to Resume
To start a new conversation and instantly pick up where we left off, use the following prompt:
> **Prompt:** "@workspace Please review `C:\code\.agents\context\session_resume.md`. We are resuming work on the DaVinci Resolve AI Monorepo. Phase 1 and 2 are complete. Please initiate Planning Mode for Phase 3: AI Engine Integration (Whisper & Gemma 4) based on the next steps in the resume doc."
