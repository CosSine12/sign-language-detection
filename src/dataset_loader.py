import pandas as pd
import numpy as np
import os

# We only want the specific MediaPipe indices for lips and eyebrows to prevent overfitting
LIPS_AND_BROWS = [
    61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, # Lips
    46, 53, 52, 65, 55, 276, 283, 282, 295, 285        # Eyebrows
]

def process_sign_video(file_path, target_frames=30):
    """Extracts, cleans, and formats a single Kaggle Parquet file for the Neural Network."""
    
    # 1. EXTRACT: Load the raw data
    df = pd.read_parquet(file_path)

    # 2. FILTER: Drop the body, keep only Hands and our specific Face points
    df = df[
        (df['type'].isin(['left_hand', 'right_hand'])) |
        ((df['type'] == 'face') & (df['landmark_index'].isin(LIPS_AND_BROWS)))
    ]

    # 3. TRANSFORM: Pivot the data
    # Instead of a massive vertical list, we make each row equal ONE frame of video.
    # The columns become the X, Y, Z coordinates for that specific frame.
    pivot_df = df.pivot(index='frame', columns=['type', 'landmark_index'], values=['x', 'y', 'z'])

    # 4. CLEAN: Handle missing data (NaNs)
    # If a hand drops out of frame, we use 'ffill' (Forward Fill) to copy its last known position.
    # If it was missing from the very first frame, we fill it with 0.0.
    pivot_df = pivot_df.ffill().fillna(0.0)

    # Convert the clean Pandas table into a raw Math Matrix (NumPy Array)
    video_data = pivot_df.to_numpy()

    # 5. STANDARDIZE: Force the video to be exactly 30 frames long
    current_frames = video_data.shape[0]

    if current_frames < target_frames:
        # If the video is too short, pad the end with zeros
        padding = np.zeros((target_frames - current_frames, video_data.shape[1]))
        video_data = np.vstack((video_data, padding))
    
    elif current_frames > target_frames:
        # If the video is too long, chop off the extra frames
        video_data = video_data[:target_frames, :]

    return video_data

if __name__ == "__main__":
    # UPDATE THIS to the name of the file you downloaded
    FILE_PATH = "data/raw/100015657.parquet" 
    
    try:
        print(f"Processing {FILE_PATH}...")
        clean_data = process_sign_video(FILE_PATH)
        
        print("\nSUCCESS! Data Pipeline Output:")
        print(f"Final Tensor Shape: {clean_data.shape}")
        print("(Format: [Number of Frames, Number of Coordinates per frame])")
        
    except FileNotFoundError:
        print("Error: Could not find the file. Check your FILE_PATH.")
    except Exception as e:
        print(f"An error occurred: {e}")