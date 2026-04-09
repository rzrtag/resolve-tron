# DaVinci Resolve Plugin Launcher
import argparse
import sys
import importlib

def main():
    parser = argparse.ArgumentParser(description="DaVinci Resolve Plugin Launcher")
    parser.add_argument("plugin", help="Name of the plugin to run (e.g. animated_subtitles)")
    args = parser.parse_args()
    
    try:
        plugin_module = importlib.import_module(f"src.plugins.{args.plugin}.main")
        print(f"Launching plugin: {args.plugin}")
        plugin_module.run()
    except Exception as e:
        print(f"Failed to launch plugin '{args.plugin}': {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
