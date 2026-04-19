import os
import urllib.request
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class MediaPipeHandler:
    def __init__(self):
        self.hand_model_path = 'models/hand_landmarker.task'
        self.face_model_path = 'models/face_landmarker.task' # NEW: Face Model
        self._ensure_models_exist()
        
        # Initialize Hand Tracker 
        hand_base = python.BaseOptions(model_asset_path=self.hand_model_path)
        hand_opts = vision.HandLandmarkerOptions(base_options=hand_base, num_hands=1)
        self.hand_detector = vision.HandLandmarker.create_from_options(hand_opts)

        # Initialize Face Tracker
        face_base = python.BaseOptions(model_asset_path=self.face_model_path)
        face_opts = vision.FaceLandmarkerOptions(base_options=face_base, num_faces=1)
        self.face_detector = vision.FaceLandmarker.create_from_options(face_opts)

        # The exact 21 points for Lips and Eyebrows. 
        # We sort them numerically because that is exactly how Pandas sorted them in your ETL pipeline.
        self.face_indices = sorted([
            61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, # Lips
            46, 53, 52, 65, 55, 276, 283, 282, 295, 285        # Eyebrows
        ])

    def _ensure_models_exist(self):
        os.makedirs('models', exist_ok=True)
        models = {
            self.hand_model_path: "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
            self.face_model_path: "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
        }
        for path, url in models.items():
            if not os.path.exists(path):
                print(f"Downloading {path}...")
                urllib.request.urlretrieve(url, path)

    def process(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # hand_result = self.hand_detector.detect(mp_image)
        # face_result = self.face_detector.detect(mp_image)
        
        hand_result = self.hand_detector.detect(mp_image)
        # face_result = self.face_detector.detect(mp_image)  # Disabled for speed
        
        face_data = np.zeros(63)  # Face data remains zeros since not detected
        lh_data = np.zeros(63)
        rh_data = np.zeros(63)
        
        # Face detection disabled, so face_data is zeros
            
        # Extract Hand Data with WRIST NORMALIZATION + SCALING
        if hand_result.hand_landmarks:
            for idx, hand_landmarks in enumerate(hand_result.hand_landmarks):
                hand_label = hand_result.handedness[idx][0].category_name
                
                wrist_x = hand_landmarks[0].x
                wrist_y = hand_landmarks[0].y
                wrist_z = hand_landmarks[0].z
                
                normalized_hand = []
                for lm in hand_landmarks:
                    normalized_hand.extend([lm.x - wrist_x, lm.y - wrist_y, lm.z - wrist_z])
                
                flattened_hand = np.array(normalized_hand)
                
                # --- THE NEW SCALING MATH ---
                # Find the largest coordinate value in the hand
                max_value = np.max(np.abs(flattened_hand))
                if max_value > 0:
                    # Divide everything by that value so the whole hand scales from -1.0 to 1.0
                    flattened_hand = flattened_hand / max_value
                
                if hand_label == "Left": lh_data = flattened_hand
                elif hand_label == "Right": rh_data = flattened_hand

        keypoints = np.concatenate([face_data, lh_data, rh_data])
            
        return keypoints, None, hand_result.hand_landmarks