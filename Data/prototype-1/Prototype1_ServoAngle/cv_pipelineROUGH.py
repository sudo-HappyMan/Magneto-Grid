import cv2
import numpy as np
import pandas as pd

# Load video
video_path = "CalibrationVideo1.mp4"
cap = cv2.VideoCapture(video_path)

fps = cap.get(cv2.CAP_PROP_FPS)
if fps == 0 or np.isnan(fps):
    fps = 30.0

ret, first_frame = cap.read()
if not ret:
    print("Error loading video.")
    exit()

gray_first = cv2.cvtColor(first_frame, cv2.COLOR_BGR2GRAY)

# Step 1: Interactive click collection (4 clicks: 2 for Line A, 2 for Line B)
points = []

def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN and len(points) < 4:
        points.append((x, y))
        labels = ["Line A (Start)", "Line A (End)", "Line B (Start)", "Line B (End)"]
        print(f"Captured {labels[len(points)-1]}: ({x}, {y})")

cv2.namedWindow("Define Counting Lines")
cv2.setMouseCallback("Define Counting Lines", mouse_callback)

print("Instructions:")
print("1. Click 2 points to draw the counting line across Branch A.")
print("2. Click 2 points to draw the counting line across Branch B.")
print("Press ESC or 'q' when finished selecting.")

while len(points) < 4:
    temp_img = first_frame.copy()
    
    # Draw Line A if points exist
    if len(points) >= 1:
        cv2.circle(temp_img, points[0], 4, (0, 0, 255), -1)
    if len(points) >= 2:
        cv2.line(temp_img, points[0], points[1], (0, 0, 255), 2)
        cv2.putText(temp_img, "Line A", points[0], cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
    # Draw Line B if points exist
    if len(points) >= 3:
        cv2.circle(temp_img, points[2], 4, (255, 0, 0), -1)
    if len(points) == 4:
        cv2.line(temp_img, points[2], points[3], (255, 0, 0), 2)
        cv2.putText(temp_img, "Line B", points[2], cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

    cv2.imshow("Define Counting Lines", temp_img)
    if cv2.waitKey(20) & 0xFF == 27:
        break

cv2.destroyWindow("Define Counting Lines")
if len(points) < 4:
    print("Error: You must select all 4 points.")
    exit()

line_A_start, line_A_end = points[0], points[1]
line_B_start, line_B_end = points[2], points[3]

# Helper function to extract all pixel coordinates along a line segment
fn_get_line_pixels = lambda pt1, pt2: list(zip(
    np.linspace(pt1[0], pt2[0], int(np.hypot(pt2[0]-pt1[0], pt2[1]-pt1[1])) + 1).astype(int),
    np.linspace(pt1[1], pt2[1], int(np.hypot(pt2[0]-pt1[0], pt2[1]-pt1[1])) + 1).astype(int)
))

pixels_A = fn_get_line_pixels(line_A_start, line_A_end)
pixels_B = fn_get_line_pixels(line_B_start, line_B_end)

# Get baseline intensity values for every pixel along both lines
baseline_A = [int(gray_first[y, x]) for x, y in pixels_A]
baseline_B = [int(gray_first[y, x]) for x, y in pixels_B]

# --- SENSITIVITY CONTROLS (Tuned to ignore shadows/noise) ---
DELTA_THRESH = 45          # High intensity change requirement (ignores shadows/lighting flickers)
MIN_BEAD_SPAN = max(3, int(len(pixels_A) * 0.20)) # Must cover at least 20% of the line width simultaneously
DEBOUNCE_FRAMES = int(fps * 0.08)  # Lockout window (80 ms) to prevent double-counting the same bead

counts = {"A": 0, "B": 0}
state = {"A": "CLEAR", "B": "CLEAR"}
lockout = {"A": 0, "B": 0}
events = []

frame_idx = 0
cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    t = frame_idx / fps

    # --- Evaluate Line A ---
    current_vals_A = [int(gray[y, x]) for x, y in pixels_A]
    diffs_A = [abs(curr - base) for curr, base in zip(current_vals_A, baseline_A)]
    changed_count_A = sum(1 for d in diffs_A if d > DELTA_THRESH)

    # --- Evaluate Line B ---
    current_vals_B = [int(gray[y, x]) for x, y in pixels_B]
    diffs_B = [abs(curr - base) for curr, base in zip(current_vals_B, baseline_B)]
    changed_count_B = sum(1 for d in diffs_B if d > DELTA_THRESH)

    # State Machine & Debounce for Branch A
    if lockout["A"] > 0:
        lockout["A"] -= 1
    else:
        if state["A"] == "CLEAR" and changed_count_A >= MIN_BEAD_SPAN:
            state["A"] = "BLOCKED"
            counts["A"] += 1
            events.append({"time_s": round(t, 3), "branch": "A", "count": counts["A"]})
            lockout["A"] = DEBOUNCE_FRAMES
        elif state["A"] == "BLOCKED" and changed_count_A < MIN_BEAD_SPAN:
            state["A"] = "CLEAR"

    # State Machine & Debounce for Branch B
    if lockout["B"] > 0:
        lockout["B"] -= 1
    else:
        if state["B"] == "CLEAR" and changed_count_B >= MIN_BEAD_SPAN:
            state["B"] = "BLOCKED"
            counts["B"] += 1
            events.append({"time_s": round(t, 3), "branch": "B", "count": counts["B"]})
            lockout["B"] = DEBOUNCE_FRAMES
        elif state["B"] == "BLOCKED" and changed_count_B < MIN_BEAD_SPAN:
            state["B"] = "CLEAR"

    # --- Visual Overlays ---
    color_A = (0, 0, 255) if state["A"] == "BLOCKED" else (0, 255, 0)
    color_B = (0, 0, 255) if state["B"] == "BLOCKED" else (255, 0, 0)
    
    cv2.line(frame, line_A_start, line_A_end, color_A, 2)
    cv2.line(frame, line_B_start, line_B_end, color_B, 2)
    
    cv2.putText(frame, f"Branch A Counts: {counts['A']}", (30, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.putText(frame, f"Branch B Counts: {counts['B']}", (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

    cv2.imshow("Robust Line-Crossing Detector", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    frame_idx += 1

cap.release()
cv2.destroyAllWindows()

# Export timestamped data
df = pd.DataFrame(events)
df.to_csv("particle_crossings.csv", index=False)
print("Execution complete. Data saved to particle_crossings.csv")
print(f"Final Count -> Branch A: {counts['A']}, Branch B: {counts['B']}")