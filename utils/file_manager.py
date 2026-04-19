import os
from datetime import datetime

def save_transcript(sentence, output_dir="outputs", filename="transcripts.txt"):
    if not sentence.strip(): return
    
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(filepath, "a") as file:
        file.write(f"[{timestamp}] {sentence}\n")
    print(f"Saved: {sentence}")