import os
import cv2
from tqdm import tqdm

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INPUT_DIR = os.path.join(BASE_DIR, "data", "raw_faces", "crop_part1")
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "processed_faces")

os.makedirs(OUTPUT_DIR, exist_ok=True)

saved_count = 0

for filename in tqdm(os.listdir(INPUT_DIR)[:500]):
    img_path = os.path.join(INPUT_DIR, filename)

    img = cv2.imread(img_path)
    if img is None:
        continue

    # Resize to standard size
    img = cv2.resize(img, (256, 256))

    save_path = os.path.join(OUTPUT_DIR, filename)
    cv2.imwrite(save_path, img)

    saved_count += 1

print(f"\nSaved {saved_count} processed faces.")
