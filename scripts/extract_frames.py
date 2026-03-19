#!/usr/bin/env python3
"""
Extract key frames from videos for analysis
"""

import cv2
import os
from pathlib import Path

def extract_frames(video_path, output_dir, num_frames=8):
    """
    Extract evenly spaced frames from a video.
    According to guidelines, each video has 8 frames.
    """
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"Error opening video: {video_path}")
        return False

    # Get total frame count
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # Calculate frame indices to extract (evenly spaced)
    if total_frames <= num_frames:
        frame_indices = list(range(total_frames))
    else:
        frame_indices = [int(i * total_frames / num_frames) for i in range(num_frames)]

    video_name = Path(video_path).stem
    video_output_dir = Path(output_dir) / video_name
    video_output_dir.mkdir(parents=True, exist_ok=True)

    extracted_frames = []

    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()

        if ret:
            frame_path = video_output_dir / f"frame_{idx:03d}.jpg"
            cv2.imwrite(str(frame_path), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
            extracted_frames.append(str(frame_path))
        else:
            print(f"  Warning: Could not read frame {idx}")

    cap.release()
    return extracted_frames

def main():
    videos_dir = "videos"
    output_dir = "extracted_frames"

    # Create output directory
    Path(output_dir).mkdir(exist_ok=True)

    # Get all video files
    video_files = sorted(Path(videos_dir).glob("*.mp4"))

    print(f"Found {len(video_files)} videos")
    print(f"Extracting frames to: {output_dir}/\n")

    for i, video_path in enumerate(video_files):
        print(f"[{i+1:3d}/{len(video_files)}] Processing {video_path.name} ... ", end="", flush=True)
        frames = extract_frames(str(video_path), output_dir)
        if frames:
            print(f"OK ({len(frames)} frames)")
        else:
            print("FAILED")

    print(f"\nDone! Frames saved to: {output_dir}/")

if __name__ == "__main__":
    main()
