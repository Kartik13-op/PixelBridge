import os
import sys
import time

import cv2
import keyboard
import mss
import numpy as np

from . import APP_NAME, QUIT_HOTKEY
from .capture import grab_frame
from .geometry import frame_destination, rects_overlap
from .platform_windows import configure_windows_overlay
from .timing import sleep_for_frame


def should_quit():
    return keyboard.is_pressed(QUIT_HOTKEY)


def ensure_overlay_ready(args, capture_rect, target_rect, hwnd):
    overlay_ready = True
    if hwnd:
        overlay_ready = configure_windows_overlay(
            hwnd,
            target_rect,
            click_through=not args.interactive_window,
            exclude_from_capture=not args.capture_overlay,
        )
    elif sys.platform == "win32" and not args.capture_overlay:
        overlay_ready = False

    if rects_overlap(capture_rect, target_rect) and not args.allow_feedback_capture and not overlay_ready:
        raise SystemExit("The overlay could not be excluded from capture, so fullscreen same-monitor mode would go black.")


def run_sdl(args, capture_rect, target_rect):
    import pygame

    os.environ["SDL_VIDEO_WINDOW_POS"] = f"{target_rect.left},{target_rect.top}"
    pygame.init()
    pygame.display.set_caption(APP_NAME)

    flags = pygame.NOFRAME | pygame.HWSURFACE | pygame.DOUBLEBUF
    screen = pygame.display.set_mode(target_rect.size, flags)
    ensure_overlay_ready(args, capture_rect, target_rect, pygame.display.get_wm_info().get("window"))
    dst = frame_destination(capture_rect.size, target_rect.size, args.fit)

    print(f"{APP_NAME} running in SDL mode. Press {QUIT_HOTKEY.upper()} to quit.")

    with mss.mss() as sct:
        while True:
            started_at = time.perf_counter()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

            if should_quit():
                return

            raw = grab_frame(sct, capture_rect)
            surface = pygame.image.frombuffer(raw.bgra, raw.size, "BGRA")

            if args.fit != "stretch":
                screen.fill((0, 0, 0))

            if args.filter == "linear":
                scaled = pygame.transform.smoothscale(surface, (dst[2], dst[3]))
            else:
                scaled = pygame.transform.scale(surface, (dst[2], dst[3]))

            screen.blit(scaled, (dst[0], dst[1]))
            pygame.display.flip()
            sleep_for_frame(started_at, args.fps)


def run_cv2(args, capture_rect, target_rect):
    window_name = APP_NAME
    interpolation = cv2.INTER_LINEAR if args.filter == "linear" else cv2.INTER_NEAREST
    dst = frame_destination(capture_rect.size, target_rect.size, args.fit)

    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.moveWindow(window_name, target_rect.left, target_rect.top)
    cv2.resizeWindow(window_name, target_rect.width, target_rect.height)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    print(f"{APP_NAME} running in OpenCV mode. Press {QUIT_HOTKEY.upper()} to quit.")

    with mss.mss() as sct:
        while True:
            started_at = time.perf_counter()
            raw = grab_frame(sct, capture_rect)
            frame = np.asarray(raw)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
            scaled = cv2.resize(frame, (dst[2], dst[3]), interpolation=interpolation)

            if args.fit == "stretch":
                output = scaled
            else:
                output = np.zeros((target_rect.height, target_rect.width, 3), dtype=np.uint8)
                x, y, width, height = dst
                crop_x = max(0, -x)
                crop_y = max(0, -y)
                paste_x = max(0, x)
                paste_y = max(0, y)
                paste_w = min(width - crop_x, target_rect.width - paste_x)
                paste_h = min(height - crop_y, target_rect.height - paste_y)
                output[paste_y : paste_y + paste_h, paste_x : paste_x + paste_w] = scaled[
                    crop_y : crop_y + paste_h, crop_x : crop_x + paste_w
                ]

            cv2.imshow(window_name, output)

            if should_quit() or (cv2.waitKey(1) & 0xFF) == 27:
                return

            sleep_for_frame(started_at, args.fps)


def run_opengl(args, capture_rect, target_rect):
    try:
        import pygame
        from OpenGL import GL
    except Exception as exc:
        raise SystemExit(
            "OpenGL mode needs PyOpenGL installed. Run with --mode sdl for the built-in hardware path."
        ) from exc

    os.environ["SDL_VIDEO_WINDOW_POS"] = f"{target_rect.left},{target_rect.top}"
    pygame.init()
    pygame.display.set_caption(APP_NAME)
    pygame.display.gl_set_attribute(pygame.GL_SWAP_CONTROL, 0)
    pygame.display.set_mode(target_rect.size, pygame.OPENGL | pygame.NOFRAME | pygame.DOUBLEBUF)
    ensure_overlay_ready(args, capture_rect, target_rect, pygame.display.get_wm_info().get("window"))

    GL.glViewport(0, 0, target_rect.width, target_rect.height)
    GL.glMatrixMode(GL.GL_PROJECTION)
    GL.glLoadIdentity()
    GL.glOrtho(0, target_rect.width, target_rect.height, 0, -1, 1)
    GL.glMatrixMode(GL.GL_MODELVIEW)
    GL.glLoadIdentity()
    GL.glDisable(GL.GL_DEPTH_TEST)
    GL.glEnable(GL.GL_TEXTURE_2D)

    texture = GL.glGenTextures(1)
    GL.glBindTexture(GL.GL_TEXTURE_2D, texture)
    filter_mode = GL.GL_LINEAR if args.filter == "linear" else GL.GL_NEAREST
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, filter_mode)
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, filter_mode)
    GL.glTexImage2D(
        GL.GL_TEXTURE_2D,
        0,
        GL.GL_RGBA,
        capture_rect.width,
        capture_rect.height,
        0,
        GL.GL_BGRA,
        GL.GL_UNSIGNED_BYTE,
        None,
    )

    dst = frame_destination(capture_rect.size, target_rect.size, args.fit)
    print(f"{APP_NAME} running in OpenGL mode. Press {QUIT_HOTKEY.upper()} to quit.")

    with mss.mss() as sct:
        while True:
            started_at = time.perf_counter()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

            if should_quit():
                return

            raw = grab_frame(sct, capture_rect)
            GL.glClearColor(0.0, 0.0, 0.0, 1.0)
            GL.glClear(GL.GL_COLOR_BUFFER_BIT)
            GL.glBindTexture(GL.GL_TEXTURE_2D, texture)
            GL.glTexSubImage2D(
                GL.GL_TEXTURE_2D,
                0,
                0,
                0,
                capture_rect.width,
                capture_rect.height,
                GL.GL_BGRA,
                GL.GL_UNSIGNED_BYTE,
                raw.bgra,
            )

            x, y, width, height = dst
            GL.glBegin(GL.GL_QUADS)
            GL.glTexCoord2f(0.0, 0.0)
            GL.glVertex2f(x, y)
            GL.glTexCoord2f(1.0, 0.0)
            GL.glVertex2f(x + width, y)
            GL.glTexCoord2f(1.0, 1.0)
            GL.glVertex2f(x + width, y + height)
            GL.glTexCoord2f(0.0, 1.0)
            GL.glVertex2f(x, y + height)
            GL.glEnd()

            pygame.display.flip()
            sleep_for_frame(started_at, args.fps)

