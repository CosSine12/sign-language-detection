import pandas as pd
import numpy as np
import json
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.utils import to_categorical

def augment_data(X, y, noise_factor=0.02):
    """
    Clones the dataset and injects random mathematical noise.
    This simulates bad lighting, tilted hands, and webcam glitches.
    """
    print("Injecting synthetic noise to harden the AI...")
    # Create a slightly scrambled copy of the data
    X_noisy = X + np.random.normal(0, noise_factor, X.shape)
    
    # Combine the original perfect data with the messy data
    X_combined = np.vstack((X, X_noisy))
    y_combined = np.concatenate((y, y))
    
    return X_combined, y_combined

def main():
    print("Loading mathematical data...")
    df = pd.read_csv('data/alphabet_math.csv')
    
    X = df.drop('label', axis=1).values
    y_text = df['label'].values
    
    encoder = LabelEncoder()
    y_encoded = encoder.fit_transform(y_text)
    y_categorical = to_categorical(y_encoded)
    
    class_names = encoder.classes_.tolist()
    with open('models/class_names.json', 'w') as f:
        json.dump(class_names, f)
    
    # Split the data FIRST
    X_train, X_test, y_train, y_test = train_test_split(X, y_categorical, test_size=0.1)
    
    # --- APPLY THE JITTER ENGINE ONLY TO TRAINING DATA ---
    # This instantly doubles our dataset size and makes it battle-hardened
    X_train, y_train = augment_data(X_train, y_train)
    
    print(f"Training on {len(X_train)} battle-hardened samples. Total Classes: {len(class_names)}")
    
    # The Brain (Slightly wider to handle the harder data)
    model = Sequential([
        Dense(512, activation='relu', input_shape=(X_train.shape[1],)),
        Dropout(0.4),
        Dense(256, activation='relu'),
        Dropout(0.3),
        Dense(128, activation='relu'),
        Dropout(0.2),
        Dense(len(class_names), activation='softmax')
    ])
    
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    
    print("\n--- STARTING TRAINING ---")
    model.fit(X_train, y_train, epochs=25, validation_data=(X_test, y_test), batch_size=64)
    
    model.save('models/alphabet_dense.h5')
    print("\nBrain saved to models/alphabet_dense.h5")

if __name__ == "__main__":
    main()