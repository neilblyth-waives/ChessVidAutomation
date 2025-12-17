import pandas as pd

df = pd.read_csv("Existing.csv")

print(df.head())

print(df.columns)

print(df.shape)

print(df.info())

print(df.describe())

import os

# Path to your folder with YouTube Shorts
folder_path = "youtube_shorts"

# List all files in the folder
all_files = os.listdir(folder_path)

# Filter only video files (common extensions)
video_extensions = (".mp4", ".mov", ".avi", ".mkv", ".webm")
video_files = [f for f in all_files if f.lower().endswith(video_extensions)]

print("Videos in folder:")
for video in video_files:
    print(video)

# Example: compare with an existing list
existing_videos = [vid for vid in df.LIVE]
new_videos = [v for v in video_files if v not in existing_videos]

print("\nNew videos not in existing list:")
for video in new_videos:
    print(video)
