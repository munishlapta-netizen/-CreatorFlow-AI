import cv2
import pytesseract
import re


def detect_video(video_path):
    capture = cv2.VideoCapture(video_path)

    if not capture.isOpened():
        raise ValueError("Could not open this video.")

    fps = capture.get(cv2.CAP_PROP_FPS)

    if not fps or fps <= 0:
        capture.release()
        raise ValueError("Invalid video frame rate.")

    duration = (
        capture.get(cv2.CAP_PROP_FRAME_COUNT) / fps
    )

    if duration > 600:
        capture.release()
        raise ValueError("Please upload a video under 10 minutes.")

    results = []
    second = 0

    while second < duration:
        capture.set(
            cv2.CAP_PROP_POS_MSEC,
            second * 1000
        )

        success, frame = capture.read()

        if not success:
            break

        height, width = frame.shape[:2]

        # Resize for OCR
        if width > 1280:
            scale = 1280 / width
            frame = cv2.resize(
                frame,
                (1280, int(height * scale))
            )

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        gray = cv2.threshold(
            gray,
            0,
            255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )[1]

        text = pytesseract.image_to_string(
            gray,
            config="--psm 11"
        )

        normalized = re.sub(
            r"[^A-Z]",
            "",
            text.upper()
        )

        if (
            "HEADSHOT" in normalized
            or "HEADSH" in normalized
        ):
            results.append({
                "time": second,
                "timestamp": (
                    f"{second // 60:02d}:"
                    f"{second % 60:02d}"
                ),
                "message": "Possible Headshot text detected"
            })

        second += 1

    capture.release()

    return results
