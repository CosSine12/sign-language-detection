from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

# CHANGED: num_coordinates is now 189 to match our data pipeline exactly
def build_sign_language_model(sequence_length=30, num_coordinates=189, num_classes=3):
    """
    Builds an LSTM Neural Network designed for time-series coordinate tracking.
    """
    model = Sequential()
    
    # Layer 1: The first Memory block
    model.add(LSTM(64, return_sequences=True, activation='relu', input_shape=(sequence_length, num_coordinates)))
    model.add(Dropout(0.2)) 
    
    # Layer 2: The second Memory block
    model.add(LSTM(128, return_sequences=False, activation='relu'))
    model.add(Dropout(0.2))
    
    # Layer 3: The Decision block
    model.add(Dense(64, activation='relu'))
    
    # Layer 4: The Output 
    model.add(Dense(num_classes, activation='softmax'))
    
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['categorical_accuracy'])
    
    return model