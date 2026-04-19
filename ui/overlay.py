import cv2

class UIOverlay:
    # The standard 21 joints of a human hand
    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),         # Thumb
        (0, 5), (5, 6), (6, 7), (7, 8),         # Index Finger
        (5, 9), (9, 10), (10, 11), (11, 12),    # Middle Finger
        (9, 13), (13, 14), (14, 15), (15, 16),  # Ring Finger
        (13, 17), (17, 18), (18, 19), (19, 20), # Pinky Finger
        (0, 17)                                 # Base of Palm
    ]

    @staticmethod
    def draw_skeleton(frame, face_landmarks_list, hand_landmarks_list):
        """Draws the tracking skeleton on the video frame."""
        h, w, _ = frame.shape
        
        # We are ignoring face_landmarks_list for the Alphabet UI to keep it clean.
        # You can add them back later if you scale up to full ASL words!

        # Draw Hands
        if hand_landmarks_list:
            for hand_landmarks in hand_landmarks_list:
                
                # 1. Draw the "Bones" (Connecting lines)
                for connection in UIOverlay.HAND_CONNECTIONS:
                    start_idx = connection[0]
                    end_idx = connection[1]
                    
                    # Safety check to prevent crashing if the AI glitches
                    if start_idx < len(hand_landmarks) and end_idx < len(hand_landmarks):
                        start_lm = hand_landmarks[start_idx]
                        end_lm = hand_landmarks[end_idx]
                        
                        # Draw a clean white line
                        cv2.line(frame, 
                                 (int(start_lm.x * w), int(start_lm.y * h)), 
                                 (int(end_lm.x * w), int(end_lm.y * h)), 
                                 (200, 200, 200), 2)
                
                # 2. Draw the "Joints" (The 21 specific coordinates)
                for landmark in hand_landmarks:
                    # Draw bright green dots over the joints
                    cv2.circle(frame, (int(landmark.x * w), int(landmark.y * h)), 5, (0, 255, 0), -1)
                    
        return frame