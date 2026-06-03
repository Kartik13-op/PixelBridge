import sys

from .geometry import rects_overlap


def validate_capture_output(args, capture_rect, target_rect):
    if args.allow_feedback_capture or not rects_overlap(capture_rect, target_rect):
        return

    if sys.platform == "win32" and not args.capture_overlay:
        print("Capture and output overlap. Windows overlay exclusion will be used to avoid black feedback.")
        return

    raise SystemExit(
        "The capture area overlaps the output area, so the app would capture its own window and turn black.\n"
        "On Windows, run without --capture-overlay so the overlay is excluded from capture.\n"
        "If you intentionally want recursive capture, add --allow-feedback-capture."
    )


def validate_backend(mode, args, capture_rect, target_rect):
    if mode == "cv2" and rects_overlap(capture_rect, target_rect) and not args.allow_feedback_capture:
        raise SystemExit("OpenCV mode cannot hide its overlay from capture. Use --mode sdl for same-monitor fullscreen.")

