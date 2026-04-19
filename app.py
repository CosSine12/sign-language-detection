import cv2
import numpy as np
import os
import json
import threading
import time
import queue
import pythoncom
import win32com.client 
from collections import deque, Counter

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 
from tensorflow.keras.models import load_model
from src.camera import CameraHandler
from src.pose_extractor import MediaPipeHandler
from ui.overlay import UIOverlay

# --- THE NATIVE WINDOWS AUDIO ARCHITECTURE ---
speech_queue = queue.Queue()

def speech_worker():
    pythoncom.CoInitialize()
    speaker = win32com.client.Dispatch("SAPI.SpVoice")
    while True:
        text = speech_queue.get()
        if text is None: break
        speaker.Speak(text.lower()) 
        speech_queue.task_done()

threading.Thread(target=speech_worker, daemon=True).start()

def speak_text(text):
    speech_queue.put(text)

# --- HUD DRAWING HELPERS ---
def draw_hud_corners(frame, x_min, y_min, x_max, y_max, color=(0, 255, 255), length=20, thickness=3):
    cv2.line(frame, (x_min, y_min), (x_min + length, y_min), color, thickness)
    cv2.line(frame, (x_min, y_min), (x_min, y_min + length), color, thickness)
    cv2.line(frame, (x_max, y_min), (x_max - length, y_min), color, thickness)
    cv2.line(frame, (x_max, y_min), (x_max, y_min + length), color, thickness)
    cv2.line(frame, (x_min, y_max), (x_min + length, y_max), color, thickness)
    cv2.line(frame, (x_min, y_max), (x_min, y_max - length), color, thickness)
    cv2.line(frame, (x_max, y_max), (x_max - length, y_max), color, thickness)
    cv2.line(frame, (x_max, y_max), (x_max, y_max - length), color, thickness)


def main():
    print("Initializing Cyber-HUD Translator with UI Controls...")
    
    try:
        model = load_model('models/alphabet_dense.h5')
        with open('models/class_names.json', 'r') as f:
            actions = json.load(f)
    except Exception as e:
        print(f"Error loading model: {e}")
        return
        
    mp_engine = MediaPipeHandler()
    
    # Core Variables
    current_word = ""
    saved_sentence = ""
    cooldown = 0
    pTime = 0 
    
    VOTE_WINDOW = 15
    prediction_history = deque(maxlen=VOTE_WINDOW)

    # FPS Optimization Variables
    frame_count = 0
    PROCESS_EVERY_N_FRAMES = 1  # Process every frame
    MAX_PROCESS_WIDTH = 320  # Max width for processing
    MAX_PROCESS_HEIGHT = 240  # Max height for processing

    # --- THE MOUSE CLICK LISTENER ---
    button_rect = [0, 0, 0, 0] # Holds the [x1, y1, x2, y2] coordinates of the button
    
    def process_click(event, x, y, flags, param):
        """Fires whenever the mouse is clicked."""
        nonlocal current_word, saved_sentence # Allows us to modify the text variables
        
        if event == cv2.EVENT_LBUTTONDOWN:
            bx1, by1, bx2, by2 = button_rect
            # Collision detection: Did they click inside the rectangle?
            if bx1 <= x <= bx2 and by1 <= y <= by2:
                current_word = ""
                saved_sentence = ""
                prediction_history.clear()
                speak_text("cleared") # AI audio confirms the deletion

    
    cv2.namedWindow("A.I. Sign Language Matrix")
    cv2.setMouseCallback("A.I. Sign Language Matrix", process_click)

    with CameraHandler(camera_id=0) as cam:
        while True:
            frame = cam.get_frame()
            if frame is None: continue
            
            cTime = time.time()
            fps = 1 / (cTime - pTime) if (cTime - pTime) > 0 else 0
            pTime = cTime
            
            h, w, _ = frame.shape
            
            # FPS Optimization: Process every Nth frame and resize
            frame_count += 1
            if frame_count % PROCESS_EVERY_N_FRAMES != 0:
                # Skip processing, just display the frame with UI
                overlay = frame.copy()
                cv2.rectangle(overlay, (0, h - 160), (w, h), (15, 15, 20), -1) 
                frame = cv2.addWeighted(overlay, 0.85, frame, 0.15, 0)
                
                cv2.putText(frame, f"FPS: {int(fps)}", (w - 140, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 100), 2)
                cv2.putText(frame, f"TARGET: SCANNING...", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                cv2.putText(frame, f"CONF: 0%", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                
                # ... rest of UI ...
                bar_y = h - 150
                cv2.rectangle(frame, (20, bar_y), (w - 20, bar_y + 8), (50, 50, 50), 2) 
                
                cursor = "_" if (int(time.time() * 2) % 2 == 0) else ""
                cv2.putText(frame, "INPUT:", (20, h - 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 2)
                cv2.putText(frame, f"{current_word}{cursor}", (100, h - 95), cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 255, 255), 2)
                
                cv2.putText(frame, "SYS_LOG:", (20, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 2)
                cv2.putText(frame, f"> {saved_sentence}", (120, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

                # Render the CLEAR button
                btn_w, btn_h = 100, 40
                bx1, by1 = w - btn_w - 20, h - 60
                bx2, by2 = bx1 + btn_w, by1 + btn_h
                
                button_rect[0], button_rect[1], button_rect[2], button_rect[3] = bx1, by1, bx2, by2 
                
                cv2.rectangle(frame, (bx1, by1), (bx2, by2), (30, 30, 150), -1)
                cv2.rectangle(frame, (bx1, by1), (bx2, by2), (50, 50, 255), 2)
                cv2.putText(frame, "CLEAR", (bx1 + 18, by1 + 27), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

                cv2.imshow("A.I. Sign Language Matrix", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'): 
                    break
                elif key == ord('c'):
                    current_word = ""
                    saved_sentence = ""
                    prediction_history.clear()
                    speak_text("cleared")
                continue
            
            # Resize frame for processing while maintaining aspect ratio
            scale = min(MAX_PROCESS_WIDTH / w, MAX_PROCESS_HEIGHT / h)
            new_w = int(w * scale)
            new_h = int(h * scale)
            processing_frame = cv2.resize(frame, (new_w, new_h))
            
            keypoints, face_landmarks, hand_landmarks_list = mp_engine.process(processing_frame)
            
            frame = UIOverlay.draw_skeleton(frame, face_landmarks, hand_landmarks_list)
            
            if not hand_landmarks_list:
                prediction_history.clear()
            
            live_guess = "SCANNING..."
            confidence = 0.0

            # --- AI LOGIC ---
            if hand_landmarks_list:
                for hand_landmarks in hand_landmarks_list:
                    x_coords = [lm.x for lm in hand_landmarks]
                    y_coords = [lm.y for lm in hand_landmarks]
                    x_min, y_min = int(min(x_coords) * w) - 20, int(min(y_coords) * h) - 20
                    x_max, y_max = int(max(x_coords) * w) + 20, int(max(y_coords) * h) + 20
                    draw_hud_corners(frame, max(0, x_min), max(0, y_min), min(w, x_max), min(h, y_max))

                input_data = np.expand_dims(keypoints, axis=0)
                predictions = model.predict(input_data, verbose=0)[0]
                
                best_guess_index = np.argmax(predictions)
                confidence = predictions[best_guess_index]
                live_guess = actions[best_guess_index]
                
                if confidence > 0.70:
                    prediction_history.append(live_guess)
                
                if cooldown == 0 and len(prediction_history) == VOTE_WINDOW:
                    most_common_pred, vote_count = Counter(prediction_history).most_common(1)[0]
                    
                    if vote_count >= int(VOTE_WINDOW * 0.8):
                        if most_common_pred == 'space': 
                            if current_word:
                                speak_text(current_word) 
                                saved_sentence += current_word + " "
                                current_word = ""
                                cooldown = 40
                        elif most_common_pred == 'del':
                            current_word = current_word[:-1]
                            cooldown = 20
                        elif most_common_pred != 'nothing':
                            current_word += most_common_pred
                            cooldown = 20
                            
                        prediction_history.clear()

            if cooldown > 0: cooldown -= 1
            
            # --- THE CYBER-HUD UI ---
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, h - 160), (w, h), (15, 15, 20), -1) 
            frame = cv2.addWeighted(overlay, 0.85, frame, 0.15, 0)
            
            cv2.putText(frame, f"FPS: {int(fps)}", (w - 140, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 100), 2)
            cv2.putText(frame, f"TARGET: {live_guess.upper()}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.putText(frame, f"CONF: {int(confidence*100)}%", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            bar_y = h - 150
            cv2.rectangle(frame, (20, bar_y), (w - 20, bar_y + 8), (50, 50, 50), 2) 
            
            fill_percentage = len(prediction_history) / VOTE_WINDOW
            bar_fill_width = int((w - 40) * fill_percentage)
            
            if cooldown > 0:
                cv2.rectangle(frame, (22, bar_y + 2), (w - 22, bar_y + 6), (0, 0, 255), -1) 
            elif bar_fill_width > 0:
                cv2.rectangle(frame, (22, bar_y + 2), (22 + bar_fill_width, bar_y + 6), (0, 255, 100), -1)
            
            cursor = "_" if (int(time.time() * 2) % 2 == 0) else ""
            cv2.putText(frame, "INPUT:", (20, h - 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 2)
            cv2.putText(frame, f"{current_word}{cursor}", (100, h - 95), cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 255, 255), 2)
            
            cv2.putText(frame, "SYS_LOG:", (20, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 2)
            cv2.putText(frame, f"> {saved_sentence}", (120, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            # --- RENDER THE CLEAR BUTTON ---
            btn_w, btn_h = 100, 40
            bx1, by1 = w - btn_w - 20, h - 60
            bx2, by2 = bx1 + btn_w, by1 + btn_h
            
            # Update the collision coordinates for the mouse listener
            button_rect[0], button_rect[1], button_rect[2], button_rect[3] = bx1, by1, bx2, by2 
            
            # Draw the button (Dark Red background, Bright Red border)
            cv2.rectangle(frame, (bx1, by1), (bx2, by2), (30, 30, 150), -1)
            cv2.rectangle(frame, (bx1, by1), (bx2, by2), (50, 50, 255), 2)
            cv2.putText(frame, "CLEAR", (bx1 + 18, by1 + 27), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            # --- KEYBOARD SHORTCUTS ---
            cv2.imshow("A.I. Sign Language Matrix", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'): 
                break
            elif key == ord('c'): # Press 'c' to clear via keyboard
                current_word = ""
                saved_sentence = ""
                prediction_history.clear()
                speak_text("cleared")
                
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()