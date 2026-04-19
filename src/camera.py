import cv2

class CameraHandler:
    def __init__(self, camera_id=0):
        self.camera_id = camera_id
        self.cap = None

    def __enter__(self):
        self.cap = cv2.VideoCapture(self.camera_id)
        if not self.cap.isOpened():
            raise RuntimeError("Camera unavailable.")
        return self

    def get_frame(self):
        if not self.cap or not self.cap.isOpened(): return None
        success, frame = self.cap.read()
        if not success: return None
        return cv2.flip(frame, 1) # Return mirrored frame

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.cap: self.cap.release()