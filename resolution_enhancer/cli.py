import argparse

from . import QUIT_HOTKEY


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Capture a screen region and present it edge-to-edge on a monitor. "
            f"Press {QUIT_HOTKEY.upper()} to quit."
        )
    )
    parser.add_argument("--monitor", type=int, default=1, help="mss monitor index to capture and display on.")
    parser.add_argument(
        "--source-monitor",
        type=int,
        default=None,
        help="mss monitor index to capture from. Defaults to --monitor.",
    )
    parser.add_argument(
        "--source",
        nargs=4,
        type=int,
        metavar=("LEFT", "TOP", "WIDTH", "HEIGHT"),
        help="capture a specific screen region instead of a whole monitor.",
    )
    parser.add_argument(
        "--output",
        nargs=4,
        type=int,
        metavar=("LEFT", "TOP", "WIDTH", "HEIGHT"),
        help="display into a specific screen rectangle instead of filling --monitor.",
    )
    parser.add_argument(
        "--allow-feedback-capture",
        action="store_true",
        help="allow capture and output rectangles to overlap. This usually creates a black/recursive image.",
    )
    parser.add_argument(
        "--capture-overlay",
        action="store_true",
        help="do not hide the overlay from Windows capture. Mostly useful for debugging.",
    )
    parser.add_argument(
        "--interactive-window",
        action="store_true",
        help="let the overlay receive mouse focus instead of passing input through to the app below.",
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "sdl", "opengl", "cv2"),
        default="auto",
        help="render backend. auto prefers OpenGL when available, then SDL, then OpenCV.",
    )
    parser.add_argument(
        "--fit",
        choices=("stretch", "fit", "fill"),
        default="stretch",
        help="stretch fills every pixel; fit preserves aspect with bars; fill preserves aspect and crops.",
    )
    parser.add_argument(
        "--filter",
        choices=("nearest", "linear"),
        default="nearest",
        help="nearest is sharp and lowest-latency; linear is smoother.",
    )
    parser.add_argument("--fps", type=int, default=0, help="optional frame cap. 0 means uncapped.")
    parser.add_argument("--list-monitors", action="store_true", help="print detected monitors and exit.")
    return parser.parse_args()

