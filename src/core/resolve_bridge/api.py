import os
import sys

def get_bmd_script_path():
    """Locate the DaVinciResolveScript module path based on typical installations."""
    if sys.platform.startswith("win32"):
        expected_path = os.getenv("RESOLVE_SCRIPT_API", r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules")
        if not expected_path:
            expected_path = os.getenv("RESOLVE_SCRIPT_LIB", r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules")
        return expected_path
    elif sys.platform.startswith("darwin"):
        return os.getenv("RESOLVE_SCRIPT_API", "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules")
    elif sys.platform.startswith("linux"):
        return os.getenv("RESOLVE_SCRIPT_API", "/opt/resolve/Developer/Scripting/Modules")
    return None

def get_resolve():
    """Attempt to safely load the DaVinci Resolve scripting engine."""
    script_path = get_bmd_script_path()
    if script_path and script_path not in sys.path:
        sys.path.append(script_path)
    
    try:
        import DaVinciResolveScript as dvr_script
        resolve = dvr_script.scriptapp("Resolve")
        return resolve
    except ImportError:
        print("WARNING: DaVinciResolveScript failing to import. Proceeding in dry-run mode.", file=sys.stderr)
        return None

def get_active_timeline_name():
    resolve = get_resolve()
    if not resolve:
        return None
    
    project_manager = resolve.GetProjectManager()
    project = project_manager.GetCurrentProject()
    if not project:
        return None
        
    timeline = project.GetCurrentTimeline()
    if not timeline:
        return None
        
    return timeline.GetName()
