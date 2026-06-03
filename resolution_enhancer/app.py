import cv2
import mss

from .backends import resolve_mode
from .cli import parse_args
from .geometry import list_monitors, output_rect, source_rect
from .platform_windows import make_dpi_aware
from .renderers import run_cv2, run_opengl, run_sdl
from .validation import validate_backend, validate_capture_output


def main():
    make_dpi_aware()
    args = parse_args()

    with mss.mss() as sct:
        monitors = sct.monitors
        if args.list_monitors:
            list_monitors(monitors)
            return

        target_rect = output_rect(args, monitors)
        capture_rect = source_rect(args, monitors)

    mode = resolve_mode(args.mode)
    validate_capture_output(args, capture_rect, target_rect)
    validate_backend(mode, args, capture_rect, target_rect)
    print(
        f"Capture: {capture_rect.width}x{capture_rect.height} at {capture_rect.left},{capture_rect.top} | "
        f"Output: {target_rect.width}x{target_rect.height} at {target_rect.left},{target_rect.top} | "
        f"Fit: {args.fit} | Filter: {args.filter}"
    )

    try:
        if mode == "opengl":
            run_opengl(args, capture_rect, target_rect)
        elif mode == "sdl":
            run_sdl(args, capture_rect, target_rect)
        else:
            run_cv2(args, capture_rect, target_rect)
    finally:
        cv2.destroyAllWindows()
        try:
            import pygame

            pygame.quit()
        except Exception:
            pass

