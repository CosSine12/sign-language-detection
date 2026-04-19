# Sign Language Detection

A real-time sign language detection application using computer vision and machine learning to recognize American Sign Language (ASL) alphabet gestures.

## Features

- Real-time hand gesture recognition for ASL alphabet
- Live video feed with hand landmark visualization
- Text-to-speech output for recognized letters
- Interactive UI with clear and reset functionality
- Optimized for performance with MediaPipe and TensorFlow

## Requirements

- Python 3.8+
- Webcam
- Windows (for speech functionality)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/CosSin12/sign-language-detection.git
   cd sign-language-detection
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Download the required models (they will be downloaded automatically on first run)

## Usage

Run the application:
```bash
python app.py
```

- Make hand signs in front of the camera
- The app will detect and display recognized letters
- Use 'c' key or click the CLEAR button to reset
- Press 'q' to quit

## Project Structure

```
├── app.py                 # Main application
├── requirements.txt       # Python dependencies
├── src/
│   ├── camera.py         # Camera handling
│   ├── pose_extractor.py # MediaPipe integration
│   ├── model.py          # Model utilities
│   └── ...
├── ui/
│   └── overlay.py        # UI drawing functions
├── models/               # Pre-trained models
├── data/                 # Dataset and training data
└── utils/                # Utility functions
```

## Model Training

The model is trained on ASL alphabet gestures using MediaPipe hand landmarks. To retrain:

1. Prepare dataset in `data/` directory
2. Run training scripts in `src/train_*.py`
3. Update model paths in `app.py`

## Technologies Used

- **MediaPipe**: Hand and pose detection
- **TensorFlow/Keras**: Neural network model
- **OpenCV**: Computer vision and video processing
- **PyWin32**: Windows speech synthesis

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Acknowledgments

- MediaPipe for hand tracking
- TensorFlow for machine learning framework
- ASL dataset contributors