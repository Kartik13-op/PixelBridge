import time


def sleep_for_frame(started_at, fps):
    if fps <= 0:
        return

    frame_time = 1.0 / fps
    remaining = frame_time - (time.perf_counter() - started_at)
    if remaining > 0:
        time.sleep(remaining)

