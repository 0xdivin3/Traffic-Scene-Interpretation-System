"""
test_detection.py
------------------
Quick sanity check — run this BEFORE launching the Streamlit app to confirm
YOLO, OpenCV, and the detector module are all working correctly.

It tries to download a small sample traffic image, runs detection on it,
and saves the annotated result so you can open it and look at it.

If you already have a photo with cars/people in it, just save it into this
folder as "sample_input.jpg" before running — the script will use that
instead of hitting the network at all, which avoids any download issues.

Usage:
    python test_detection.py
"""

import urllib.request
from pathlib import Path

import cv2
from PIL import Image

from detector import TrafficDetector

# A couple of mirrors to try, in order, in case one is unreachable/redirected.
# NOTE: some GitHub-hosted images are stored via Git LFS, which means the
# "raw" URL can return a small text pointer file instead of real image bytes.
# We validate every download below (full decode, not just a header check) to
# catch that case as well as truncated/interrupted downloads.
SAMPLE_IMAGE_URLS = [
    "https://github.com/ultralytics/assets/releases/download/v0.0.0/bus.jpg",
    "https://raw.githubusercontent.com/ultralytics/assets/main/im/bus.jpg",
]
SAMPLE_IMAGE_PATH = Path("sample_input.jpg")
RESULT_IMAGE_PATH = Path("sample_result.jpg")


def _looks_like_real_image(path: Path) -> bool:
    """Fully decode the file to catch truncated downloads and LFS pointer stubs,
    not just check the header bytes (a partial download can still start with
    a valid JPEG header but fail partway through decoding)."""
    try:
        with Image.open(path) as img:
            img.verify()  # raises if the file is corrupt/incomplete
        return True
    except Exception:
        return False


def _download_once(url: str, dest: Path, timeout: int = 20) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        expected_size = response.getheader("Content-Length")
        data = response.read()
        if expected_size is not None and len(data) != int(expected_size):
            raise IOError(
                f"Incomplete download: got {len(data)} bytes, expected {expected_size}"
            )
    with open(dest, "wb") as f:
        f.write(data)


def ensure_sample_image():
    """Make sure sample_input.jpg exists and is a real image, downloading if needed."""
    if SAMPLE_IMAGE_PATH.exists():
        if _looks_like_real_image(SAMPLE_IMAGE_PATH):
            print(f"  Found existing image at {SAMPLE_IMAGE_PATH.resolve()}, using that.")
            return
        else:
            print("  Existing sample_input.jpg doesn't look like a valid image — replacing it.")
            SAMPLE_IMAGE_PATH.unlink()

    for url in SAMPLE_IMAGE_URLS:
        for attempt in (1, 2):  # one retry per URL, in case of a dropped connection
            try:
                print(f"  Trying to download from {url} (attempt {attempt}) ...")
                _download_once(url, SAMPLE_IMAGE_PATH)

                if _looks_like_real_image(SAMPLE_IMAGE_PATH):
                    print(f"  Saved a valid image to {SAMPLE_IMAGE_PATH.resolve()}")
                    return
                else:
                    print("  Downloaded file failed validation (corrupt/incomplete). Retrying...")
                    SAMPLE_IMAGE_PATH.unlink(missing_ok=True)
            except Exception as e:
                print(f"  Download attempt failed ({e}).")
                SAMPLE_IMAGE_PATH.unlink(missing_ok=True)

    raise RuntimeError(
        "Could not automatically download a working sample image after retries. "
        "Please save any .jpg photo with cars or people into this folder, "
        "name it 'sample_input.jpg', and run this script again."
    )


def main():
    print("Step 1/4: Getting a sample test image...")
    ensure_sample_image()

    print("Step 2/4: Loading YOLO model (downloads weights on first run, ~6MB)...")
    detector = TrafficDetector()

    print("Step 3/4: Running detection...")
    image = cv2.imread(str(SAMPLE_IMAGE_PATH))
    if image is None:
        raise RuntimeError("Could not read the sample image — check the download worked.")

    import time
    start = time.time()
    annotated, stats = detector.detect_image(image)
    elapsed = time.time() - start
    # Run a second time — the first call includes one-off model warmup, so the
    # second call is a more honest measure of real per-image speed.
    start2 = time.time()
    detector.detect_image(image)
    elapsed2 = time.time() - start2

    cv2.imwrite(str(RESULT_IMAGE_PATH), annotated)

    print("Step 4/4: Done.")
    print(f"  Annotated image saved to: {RESULT_IMAGE_PATH.resolve()}")
    print(f"  Detected counts: {dict(stats.counts)}")
    print(f"  Scene status: {stats.congestion_label()}")
    print(f"  Detection time (1st run, includes warmup): {elapsed:.2f}s")
    print(f"  Detection time (2nd run, steady-state):    {elapsed2:.2f}s  <-- use this one for video FPS estimate")
    if elapsed2 > 0:
        print(f"  Estimated video speed at this rate: ~{1/elapsed2:.1f} FPS")
    print("\nOpen sample_result.jpg to see the bounding boxes.")
    print("If you see boxes with labels like 'Cars' or 'Pedestrians', the pipeline works.")


if __name__ == "__main__":
    main()