from dataclasses import dataclass


@dataclass(frozen=True)
class Rect:
    left: int
    top: int
    width: int
    height: int

    @property
    def size(self):
        return self.width, self.height


def monitor_rect(monitors, index):
    if index < 1 or index >= len(monitors):
        raise SystemExit(f"Monitor {index} was not found. Use --list-monitors to see available monitors.")

    monitor = monitors[index]
    return Rect(monitor["left"], monitor["top"], monitor["width"], monitor["height"])


def source_rect(args, monitors):
    if args.source:
        return Rect(*args.source)

    source_index = args.source_monitor if args.source_monitor is not None else args.monitor
    return monitor_rect(monitors, source_index)


def output_rect(args, monitors):
    if args.output:
        return Rect(*args.output)

    return monitor_rect(monitors, args.monitor)


def rects_overlap(a, b):
    return not (
        a.left + a.width <= b.left
        or b.left + b.width <= a.left
        or a.top + a.height <= b.top
        or b.top + b.height <= a.top
    )


def frame_destination(src_size, dst_size, fit):
    src_w, src_h = src_size
    dst_w, dst_h = dst_size

    if fit == "stretch":
        return 0, 0, dst_w, dst_h

    scale = min(dst_w / src_w, dst_h / src_h) if fit == "fit" else max(dst_w / src_w, dst_h / src_h)
    width = max(1, int(round(src_w * scale)))
    height = max(1, int(round(src_h * scale)))
    return (dst_w - width) // 2, (dst_h - height) // 2, width, height


def list_monitors(monitors):
    for index, monitor in enumerate(monitors[1:], start=1):
        print(
            f"{index}: left={monitor['left']} top={monitor['top']} "
            f"width={monitor['width']} height={monitor['height']}"
        )

