def has_opengl():
    try:
        import OpenGL.GL  # noqa: F401

        return True
    except Exception:
        return False


def has_pygame():
    try:
        import pygame  # noqa: F401

        return True
    except Exception:
        return False


def choose_mode(requested):
    if requested != "auto":
        return requested

    if has_opengl() and has_pygame():
        return "opengl"

    if has_pygame():
        return "sdl"

    return "cv2"


def resolve_mode(requested):
    if requested == "opengl" and not has_opengl():
        if has_pygame():
            print("PyOpenGL is not installed, so Resolution Enhancer is using SDL mode instead.")
            return "sdl"

        print("PyOpenGL is not installed, so Resolution Enhancer is using OpenCV mode instead.")
        return "cv2"

    return choose_mode(requested)

