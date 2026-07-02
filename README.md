# Traffic Scene Interpretation System

A Streamlit application that uses a pretrained YOLOv8 model to detect vehicles
and pedestrians in images and videos, and produces a simple interpretation of
the traffic scene (Free flowing / Moderate / Congested).

## Scope of this build

| Feature | Status |
|---|---|
| Image upload + detection | ✅ Included |
| Video upload + detection | ✅ Included |
| Vehicle counting | ✅ Included |
| Scene interpretation (congestion label) | ✅ Included |
| Result download (image/video) | ✅ Included |
| Live webcam detection | ⏸️ Not included — see `webcam_stub.py` if needed later |

This scope was chosen deliberately: image + video detection covers the
core project requirement ("traffic scene interpretation"), is far more
reliable to demo during a defense than a live webcam, and can be extended
later without changing the existing code.

## Project structure

```
traffic_scene_app/
├── app.py            # Streamlit UI — run this
├── detector.py        # Core AI module (YOLO wrapper + scene stats)
├── webcam_stub.py     # Optional starting point if webcam is later required
├── requirements.txt
└── README.md
```

## Setup

1. Create a virtual environment (recommended):
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Run the app:
   ```
   streamlit run app.py
   ```

   On first run, `ultralytics` will automatically download the YOLOv8n
   weights (`yolov8n.pt`, ~6MB) — no manual dataset download needed, since
   this uses a pretrained model on the COCO dataset (which already includes
   car, bus, truck, motorcycle, bicycle, and person classes).

## How it works (for the project report / defense)

1. **Image mode**: the uploaded image is converted to a format OpenCV
   understands, passed to the YOLO model, which returns bounding boxes,
   class labels, and confidence scores. These are drawn on the image and
   counted per class.
2. **Video mode**: OpenCV reads the video frame by frame. Each frame goes
   through the same YOLO detection step as image mode, and the annotated
   frames are written back into a new output video. Counts are accumulated
   across all frames and averaged.
3. **Scene interpretation**: the average number of detected vehicles per
   frame is compared against simple thresholds (see `CONGESTION_THRESHOLDS`
   in `detector.py`) to produce a "Free flowing / Moderate / Congested"
   label. This is intentionally simple — it does not attempt actual
   autonomous-driving-level scene understanding, which is appropriate for
   an undergraduate project.

## Testing suggestions (for the report's Testing chapter)

Test with:
- Daytime and night images
- Busy vs empty roads
- Short clips (10-30s) to keep processing time reasonable when demoing

Recommended metrics to report: precision, recall, F1-score (if you have
ground-truth labels for a small test set), plus processing FPS (already
shown in the app after a video finishes).

## Notes on model size

Using `yolov8n.pt` (Nano, ~6MB) keeps things fast on a normal laptop.
If detection accuracy needs to be higher and speed is less of a concern,
swap `DEFAULT_MODEL` in `detector.py` to `yolov8s.pt` (Small, ~22MB) —
no other code changes needed.
