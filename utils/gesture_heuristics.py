def is_open_palm(landmarks):
    """Checks if all 5 fingertips are extended above their lower joints."""
    tips = [4, 8, 12, 16, 20]
    pips = [2, 6, 10, 14, 18]
    fingers_up = 0
    
    if landmarks[tips[0]].x > landmarks[pips[0]].x: fingers_up += 1
    for i in range(1, 5):
        if landmarks[tips[i]].y < landmarks[pips[i]].y: fingers_up += 1
        
    return fingers_up == 5