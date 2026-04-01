import cv2
import numpy as np
from utils.color_palettes import SEASON_PALETTES

# ===============================
# FIXED THRESHOLDS (FROM DATASET)
# ===============================

B_MEDIAN = 146.90006944444445

L_LOW = 150.3078277777778
L_HIGH = 178.54305555555555

C_LOW = 8.038398611111106
C_HIGH = 19.763875000000002


# ===============================
# PREDICTION FUNCTION
# ===============================

def predict_season(image_path):

    img = cv2.imread(image_path)
    if img is None:
        print("Could not read image.")
        return

    img = cv2.resize(img, (256, 256))

    # ---- SKIN (CHEEKS) ----
    left_cheek = img[110:170, 50:110]
    right_cheek = img[110:170, 146:206]
    cheek_region = np.vstack((left_cheek, right_cheek))

    lab_skin = cv2.cvtColor(cheek_region, cv2.COLOR_BGR2LAB)
    mean_L = np.mean(lab_skin[:, :, 0])
    mean_A = np.mean(lab_skin[:, :, 1])
    mean_B = np.mean(lab_skin[:, :, 2])

    # ---- HAIR REGION ----
    hair_region = img[0:60, 80:176]
    lab_hair = cv2.cvtColor(hair_region, cv2.COLOR_BGR2LAB)
    hair_L = np.mean(lab_hair[:, :, 0])

    contrast_value = abs(mean_L - hair_L)

    # ===============================
    # UNDERTONE
    # ===============================

    undertone = "Cool" if mean_B < B_MEDIAN else "Warm"

    # ===============================
    # BRIGHTNESS
    # ===============================

    if mean_L < L_LOW:
        brightness = "Deep"
    elif mean_L > L_HIGH:
        brightness = "Light"
    else:
        brightness = "Medium"

    # ===============================
    # CONTRAST
    # ===============================

    if contrast_value < C_LOW:
        contrast = "Low"
    elif contrast_value > C_HIGH:
        contrast = "High"
    else:
        contrast = "Medium"

    # ===============================
    # SEASON MAPPING
    # ===============================

    if undertone == "Cool":
        if brightness == "Deep" and contrast == "High":
            season = "Winter"
        else:
            season = "Summer"
    else:
        if brightness == "Deep" and contrast == "Low":
            season = "Autumn"
        else:
            season = "Spring"

    # ===============================
    # PRINT RESULTS
    # ===============================

    print("\nPrediction Results:")
    print("Undertone:", undertone)
    print("Brightness:", brightness)
    print("Contrast:", contrast)
    print("Final Season:", season)

    palette = SEASON_PALETTES[season]

    print("\nBest Colors:")
    for color in palette["best_colors"]:
        print("-", color)

    print("\nColors To Avoid:")
    for color in palette["avoid_colors"]:
        print("-", color)

    return season



# ===============================
# TEST WITH IMAGE
# ===============================

import os

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    test_image = os.path.join(BASE_DIR, "test.jpg")
    predict_season(test_image)