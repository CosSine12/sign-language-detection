import os
import numpy as np
from dataset_loader import process_sign_video
from model import build_sign_language_model
from tensorflow.keras.utils import to_categorical
from sklearn.model_selection import train_test_split

def load_mini_dataset():
    """
    Mock loader for MVP. We will load a few files and assign them labels.
    In reality, you will loop through the train.csv file here.
    """
    print("Loading data pipeline...")
    X, y = [], []
    
    # --- TEMPORARY MOCK DATA LOOP ---
    # For now, we will just pretend you have 3 different words, 
    # and we will feed it that one file you downloaded to test the plumbing.
    file_path = "data/raw/100015657.parquet" # UPDATE THIS!
    
    if os.path.exists(file_path):
        # Let's pretend this file is the word "Hello" (Label 0)
        clean_data = process_sign_video(file_path)
        
        # We duplicate it a few times just so TensorFlow has enough rows to not crash during this test
        for _ in range(10): 
            X.append(clean_data)
            y.append(0) 
            
    else:
        raise FileNotFoundError(f"Could not find {file_path}")

    # Convert to NumPy arrays for TensorFlow
    X = np.array(X)
    y = to_categorical(y).astype(int) # Converts label 0 into [1, 0, 0]
    
    return X, y

def main():
    # 1. Load the structured data
    X, y = load_mini_dataset()
    print(f"Dataset shape: {X.shape}") 
    
    # 2. Split into Training and Testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1)
    
    # 3. Build the Neural Network
    # We set num_classes to 1 because our mock data only has 1 word right now.
    model = build_sign_language_model(num_classes=y.shape[1]) 
    
    # 4. Train the AI
    print("\n--- STARTING TRAINING ---")
    model.fit(X_train, y_train, epochs=10, validation_data=(X_test, y_test))
    
    # 5. Save the Brain
    model.save('models/sign_language_lstm.h5')
    print("\nModel saved to models/sign_language_lstm.h5")

if __name__ == "__main__":
    main()