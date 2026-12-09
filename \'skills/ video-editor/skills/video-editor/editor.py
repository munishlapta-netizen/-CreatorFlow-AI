import sys
import os
from moviepy.editor import VideoFileClip

def create_short_clip(input_path, start_sec, end_sec, output_path):
    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found.")
        return

    clip = VideoFileClip(input_path).subclip(float(start_sec), float(end_sec))
    
    # Crop center to 9:16 vertical aspect ratio
    w, h = clip.size
    target_ratio = 9 / 16
    new_w = int(h * target_ratio)
    
    if new_w < w:
        x_center = w / 2
        clip = clip.crop(x1=x_center - new_w / 2, x2=x_center + new_w / 2)

    clip_resized = clip.resize(height=1920)
    clip_resized.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=30)
    clip.close()
    print(f"Saved vertical clip to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python editor.py <input_video> <start_sec> <end_sec> <output_video>")
        sys.exit(1)
    create_short_clip(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
