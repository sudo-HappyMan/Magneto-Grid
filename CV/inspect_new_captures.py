"""Create compact contact sheets for the November 2026 phone recordings."""
from pathlib import Path
import cv2
import numpy as np

SOURCE = Path(__file__).resolve().parent.parent / "Data" / "captures"
OUT = Path(__file__).resolve().parent / "inspection_20261120"
OUT.mkdir(exist_ok=True)
videos = sorted(SOURCE.glob("VID_202611*.mp4"))
fractions = (0.02, 0.30, 0.65, 0.96)
rows = []
for video in videos:
    cap = cv2.VideoCapture(str(video))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"{video.name}: {w}x{h}, {n} frames, {fps:.2f} playback fps, {n/fps:.2f} playback s")
    thumbs = []
    for fraction in fractions:
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, min(n-1, round(n*fraction))))
        ok, frame = cap.read()
        if not ok:
            frame = np.zeros((h, w, 3), np.uint8)
        if fraction in (0.02, 0.96):
            cv2.imwrite(str(OUT / f"{video.stem}_{round(fraction*100):02d}.jpg"), frame)
        scale = min(350/w, 310/h)
        thumb = cv2.resize(frame, (round(w*scale), round(h*scale)))
        tile = np.full((345, 360, 3), 25, np.uint8)
        x = (360-thumb.shape[1])//2
        tile[30:30+thumb.shape[0], x:x+thumb.shape[1]] = thumb
        cv2.putText(tile, f"{video.stem[:23]}  {fraction:.0%}", (8, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, .44, (230, 230, 230), 1, cv2.LINE_AA)
        thumbs.append(tile)
    cap.release()
    rows.append(np.hstack(thumbs))
for k in range(0, len(rows), 4):
    cv2.imwrite(str(OUT / f"sheet_{k//4+1}.jpg"), np.vstack(rows[k:k+4]))
