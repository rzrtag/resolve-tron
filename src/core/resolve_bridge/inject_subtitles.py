import sys
from typing import List, Dict, Any
from core.resolve_bridge.api import get_resolve

class TextPlusInjector:
    def __init__(self):
        self.resolve = get_resolve()
        if not self.resolve:
            print("WARNING: Resolve API not found. TextPlus injection will run in dry-run mode.", file=sys.stderr)
            self.project_manager = None
            self.project = None
            self.timeline = None
        else:
            self.project_manager = self.resolve.GetProjectManager()
            self.project = self.project_manager.GetCurrentProject()
            self.timeline = self.project.GetCurrentTimeline()

    def inject_animated_subtitles(self, payload: List[Dict[str, Any]]) -> bool:
        """
        Takes the JSON subtitle payload from Gemma 4 and injects it onto the Resolve timeline 
        using Text+ composition nodes.
        Payload format expects: [{"chunk": "text", "emphasis": "word", "start_frame": int, "end_frame": int}, ...]
        """
        if not self.timeline:
            print("DRY RUN: Would inject the following payload into Resolve Timeline:")
            import json
            print(json.dumps(payload, indent=2))
            return True
            
        print(f"Injecting {len(payload)} subtitle chunks into DaVinci Resolve Text+ track...")
        
        # In a real fusion script, we would iterate, calculate SMPTE timecode 
        # based on timeline framerate, and call InsertTitleIntoTimeline
        
        for index, sub in enumerate(payload):
            chunk_text = sub.get("chunk", "")
            emphasis = sub.get("emphasis", "")
            
            # Basic validation
            if not chunk_text:
                continue
                
            # Create a Text+ item (Appends to the selected video track)
            # Note: Requires Resolve 18.1+ API
            try:
                title_item = self.timeline.InsertTitleIntoTimeline("Text+")
                if title_item:
                    # Rename the clip for timeline clarity
                    title_item.SetClipColor("Orange")
                    
                    # Fetching the comp to manipulate the styled text
                    comp = title_item.GetFusionCompByIndex(1)
                    if comp:
                        tool_list = comp.GetToolList(False, "TextPlus")
                        if tool_list and len(tool_list) > 0:
                            text_tool = tool_list[1] 
                            
                            # Intentional Minimalism: Style the text properties natively
                            # If an emphasis word is passed, we could theoretically script Fusion modifiers, 
                            # but for POC we inject raw text.
                            styled_text = chunk_text
                            text_tool.SetInput("StyledText", styled_text)
                            text_tool.SetInput("Size", 0.05)
                            text_tool.SetInput("Font", "Inter") 
                            text_tool.SetInput("Style", "Bold")
                            
            except Exception as e:
                print(f"Failed to inject chunk {index}: {e}", file=sys.stderr)
                
        print("Injection complete.")
        return True

def run_injection(payload: List[Dict[str, Any]]) -> bool:
    injector = TextPlusInjector()
    return injector.inject_animated_subtitles(payload)
