
import sys
import os
# --- THE FIX: Tell Python to look at the root project folder ---
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import cv2
import numpy as np
import pandas as pd
from src.pose_extractor import MediaPipeHandler

def extract_features_from_images(dataset_path, max_images_per_class=3000):
    print("Initializing Auto-Extractor Engine...")
    mp_engine = MediaPipeHandler()
    
    data = []
    labels = []
    
    # Kaggle dataset usually has a main folder, e.g., 'asl_alphabet_train'
    classes = [d for d in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, d))]
    print(f"Found {len(classes)} classes. Starting extraction...")
    
    for class_name in classes:
        class_dir = os.path.join(dataset_path, class_name)
        images = os.listdir(class_dir)[:max_images_per_class] # Limit for faster MVP testing
        
        print(f"Processing '{class_name}' ({len(images)} images)...")
        
        for img_name in images:
            img_path = os.path.join(class_dir, img_name)
            frame = cv2.imread(img_path)
            
            if frame is None: continue
                
            # Run the MediaPipe Engine
            keypoints, _, hand_landmarks = mp_engine.process(frame)
            
            # Only save the data if MediaPipe actually saw a hand in the image
            if hand_landmarks:
                data.append(keypoints)
                labels.append(class_name)

    # Save to a highly compressed CSV
    print("\nExtraction Complete! Saving to data/alphabet_math.csv...")
    os.makedirs('data', exist_ok=True)
    df = pd.DataFrame(data)
    df['label'] = labels
    df.to_csv('data/alphabet_math.csv', index=False)
    print("Data saved successfully.")

if __name__ == "__main__":
    # UPDATE THIS PATH to where you unzipped the Kaggle dataset
    KAGGLE_DIR = "data/raw/asl_alphabet_train/archive (3)/asl_alphabet_train/asl_alphabet_train" 
    extract_features_from_images(KAGGLE_DIR)