import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm

# ===============================
# PATH SETUP (ROBUST)
# ===============================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INPUT_DIR = os.path.join(BASE_DIR, "data", "processed_faces")

features = []

# ===============================
# FEATURE EXTRACTION
# ===============================
for filename in tqdm(os.listdir(INPUT_DIR)):
    img_path = os.path.join(INPUT_DIR, filename)

    img = cv2.imread(img_path)
    if img is None:
        continue

    img = cv2.resize(img, (256, 256))

    # ---- CHEEK REGIONS (Skin Sampling) ----
    left_cheek = img[110:170, 50:110]
    right_cheek = img[110:170, 146:206]
    cheek_region = np.vstack((left_cheek, right_cheek))

    lab_skin = cv2.cvtColor(cheek_region, cv2.COLOR_BGR2LAB)
    mean_L = np.mean(lab_skin[:, :, 0])
    mean_A = np.mean(lab_skin[:, :, 1])
    mean_B = np.mean(lab_skin[:, :, 2])

    # ---- HAIR REGION (Top center band) ----
    hair_region = img[0:60, 80:176]
    lab_hair = cv2.cvtColor(hair_region, cv2.COLOR_BGR2LAB)
    hair_L = np.mean(lab_hair[:, :, 0])

    # ---- CONTRAST ----
    contrast_value = abs(mean_L - hair_L)

    features.append([mean_L, mean_A, mean_B, contrast_value])

features = np.array(features)

print("\nExtracted features shape:", features.shape)

# ===============================
# SPLIT FEATURES
# ===============================
L_values = features[:, 0]
A_values = features[:, 1]
B_values = features[:, 2]
contrast_values = features[:, 3]

print("L range:", np.min(L_values), "to", np.max(L_values))
print("B range:", np.min(B_values), "to", np.max(B_values))
print("Contrast range:", np.min(contrast_values), "to", np.max(contrast_values))

# ===============================
# UNDERTONE CLASSIFICATION
# ===============================
B_median = np.median(B_values)
print("\nB Median (Undertone Threshold):", B_median)

undertone_labels = ["Cool" if b < B_median else "Warm" for b in B_values]

# ===============================
# BRIGHTNESS CLASSIFICATION
# ===============================
L_low = np.percentile(L_values, 33)
L_high = np.percentile(L_values, 66)

print("Brightness thresholds:", L_low, L_high)

brightness_labels = []

for l in L_values:
    if l < L_low:
        brightness_labels.append("Deep")
    elif l > L_high:
        brightness_labels.append("Light")
    else:
        brightness_labels.append("Medium")

# ===============================
# CONTRAST CLASSIFICATION
# ===============================
C_low = np.percentile(contrast_values, 33)
C_high = np.percentile(contrast_values, 66)

print("Contrast thresholds:", C_low, C_high)

contrast_labels = []

for c in contrast_values:
    if c < C_low:
        contrast_labels.append("Low")
    elif c > C_high:
        contrast_labels.append("High")
    else:
        contrast_labels.append("Medium")



# ===============================
# SEASON MAPPING
# ===============================

season_labels = []

for i in range(len(features)):

    undertone = undertone_labels[i]
    brightness = brightness_labels[i]
    contrast = contrast_labels[i]

    # ---- COOL TYPES ----
    if undertone == "Cool":
        if brightness == "Deep" and contrast == "High":
            season = "Winter"
        else:
            season = "Summer"

    # ---- WARM TYPES ----
    else:
        if brightness == "Deep" and contrast == "Low":
            season = "Autumn"
        else:
            season = "Spring"

    season_labels.append(season)

print("\nSample Season Predictions:")
for i in range(5):
    print(
        undertone_labels[i],
        "-",
        brightness_labels[i],
        "-",
        contrast_labels[i],
        "→",
        season_labels[i]
    )

# ===============================
# SAMPLE OUTPUT
# ===============================
print("\nSample classifications:")
for i in range(5):
    print(
        undertone_labels[i],
        "-",
        brightness_labels[i],
        "-",
        contrast_labels[i]
    )

# ===============================
# OPTIONAL: PLOT DISTRIBUTIONS
# ===============================
plt.figure()
plt.hist(B_values, bins=40)
plt.title("B Channel (Undertone)")
plt.show()

plt.figure()
plt.hist(L_values, bins=40)
plt.title("L Channel (Brightness)")
plt.show()

plt.figure()
plt.hist(contrast_values, bins=40)
plt.title("Contrast Distribution")
plt.show()