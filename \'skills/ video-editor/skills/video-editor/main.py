import sys
import os
from skills.video_analyzer.analyzer import analyze_video

def run_pipeline(video_path):
    print(f"Analyzing {video_path}...")
    report = analyze_video(video_path)
    print("Analysis Report:", report)
    
    highlights = report.get("highlight_timestamps", [])
    if not highlights:
        print("No major highlights detected.")
        return
    
    print(f"Found {len(highlights)} highlight moments at seconds: {highlights}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_video>")
        sys.exit(1)
    run_pipeline(sys.argv[1])
