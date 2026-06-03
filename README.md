# Resolution Enhancer

Resolution Enhancer is a Python prototype that captures a screen region, scales the captured frames, and displays them as a borderless fullscreen overlay. It is meant for experimenting with real-time screen upscaling behavior on Windows, especially the idea of presenting generated or enhanced frames over the original display.

This is an early prototype, not a finished commercial scaler. It currently uses `mss` for screen capture and `pygame`/SDL, OpenCV, or optional OpenGL for presentation.

# Important NOTE

I would not count on this bypassing anticheats or antiviruses running in background. It does not intentionally bypass anything, and trying to bypass anticheat systems in games is not something I can help with. Also, fullscreen overlays, global hotkeys, screen capture, and click-through windows can look suspicious to some anticheat systems even if your intent is harmless. For testing, use offline games, DRM-free games, emulators, benchmark tools, or your own demo apps.

## What It Does

- Captures a monitor or a custom screen rectangle.
- Displays the captured frame as a topmost overlay.
- Stretches, fits, or fills the output area.
- Uses nearest-neighbor scaling for sharp low-latency output by default.
- Supports linear filtering for smoother output.
- On Windows, attempts to exclude the overlay window from capture so same-monitor overlay mode does not immediately capture itself.
- Can pass mouse input through the overlay so the app underneath remains usable.

## Current Project Structure

```text
.
├── generator.py                     # Backward-compatible launcher
├── main.py                          # Clean launcher for GitHub use
├── requirements.txt                 # Core dependencies
├── requirements-opengl.txt          # Optional OpenGL dependencies
├── LICENSE
├── README.md
└── resolution_enhancer/
    ├── __init__.py                  # App constants
    ├── app.py                       # Main app orchestration
    ├── backends.py                  # Backend selection
    ├── capture.py                   # Screen capture helper
    ├── cli.py                       # Command-line arguments
    ├── geometry.py                  # Monitor and rectangle math
    ├── platform_windows.py          # Windows DPI and overlay behavior
    ├── renderers.py                 # SDL, OpenCV, and OpenGL renderers
    ├── timing.py                    # Optional FPS pacing
    └── validation.py                # Safety checks
```

## Requirements

- Windows is strongly recommended for same-monitor overlay mode.
- Python 3.10 or newer.
- A GPU/display driver that supports normal desktop composition.
- Administrator access may be needed for the global keyboard shortcut depending on your system.

The prototype was tested against Python 3.13, but Python 3.10+ should work.

## Installation

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the core dependencies:

```powershell
python -m pip install -r requirements.txt
```

Optional OpenGL backend:

```powershell
python -m pip install -r requirements-opengl.txt
```

If `OpenGL` cannot be imported, the app will automatically fall back to SDL mode when possible.

## Quick Start

List detected monitors:

```powershell
python main.py --list-monitors
```

Run the default overlay:

```powershell
python main.py --mode sdl --fit stretch --filter nearest
```

Quit:

```text
Ctrl+Q
```

The old launcher still works:

```powershell
python generator.py --mode sdl --fit stretch --filter nearest
```

## Command Walkthrough

### Basic Fullscreen Overlay

```powershell
python main.py --mode sdl --fit stretch --filter nearest
```

This captures monitor 1 and displays the scaled result over monitor 1. On Windows, the overlay is marked as excluded from capture so the app tries to capture the display underneath instead of capturing its own overlay.

### Limit to 60 FPS

```powershell
python main.py --mode sdl --fit stretch --filter nearest --fps 60
```

This can reduce CPU/GPU usage and may make the app feel more stable on slower systems. Leaving `--fps` at `0` runs uncapped.

### Capture a Custom Region

```powershell
python main.py --source 0 0 1280 720 --mode sdl --fit stretch
```

This captures a `1280x720` region from the top-left corner and stretches it to the output area.

### Output to a Custom Rectangle

```powershell
python main.py --source 0 0 960 540 --output 960 0 960 540 --mode sdl --fit stretch
```

This is useful for debugging on a single monitor because the capture and output areas do not overlap.

### Preserve Aspect Ratio

```powershell
python main.py --mode sdl --fit fit
```

`fit` preserves the source aspect ratio and may add black bars.

### Fill and Crop

```powershell
python main.py --mode sdl --fit fill
```

`fill` preserves the source aspect ratio but crops edges if the source and display aspect ratios differ.

### Smoother Scaling

```powershell
python main.py --mode sdl --filter linear
```

`linear` looks smoother but can be slightly softer and may cost more latency than `nearest`.

### OpenCV Fallback

```powershell
python main.py --mode cv2
```

OpenCV is useful for debugging, but it cannot hide its own fullscreen overlay from capture. For same-monitor fullscreen overlay use SDL.

### Optional OpenGL

```powershell
python main.py --mode opengl
```

This requires `PyOpenGL`. The current OpenGL backend is experimental and exists as a starting point for GPU rendering work.

## Important Behavior Notes

### Same-Monitor Overlay

Same-monitor overlay is tricky. The app displays a fullscreen overlay on the same display it captures. Without special handling, the capture sees the overlay itself and the result becomes black or recursively broken.

On Windows, Resolution Enhancer calls `SetWindowDisplayAffinity` with `WDA_EXCLUDEFROMCAPTURE` to ask Windows to exclude the overlay from screen capture. If Windows, the driver, or the capture path does not honor that flag, the screen may still turn black or behave incorrectly.

### Click-Through Overlay

By default, the overlay is configured to pass input through to the window underneath. This is closer to how an enhancer overlay should feel: the generated frames sit above the real display while the real app still receives input.

To let the overlay receive focus and input:

```powershell
python main.py --interactive-window
```

### Why It May Still Feel Laggy

The current prototype has a CPU-bound capture and scaling path:

1. Capture frame with `mss`.
2. Move/copy frame data through Python.
3. Scale frame.
4. Present frame through SDL/OpenCV/OpenGL.

That is useful for experimentation, but it is not the lowest-latency architecture. A production-grade version should move toward Windows Graphics Capture or DXGI Desktop Duplication and GPU-side scaling/presentation.

## Benefits

- Simple Python prototype that is easy to modify.
- Works with common packages and does not require a full native build chain.
- SDL mode is available without installing OpenGL.
- Clear command-line controls for source region, output region, scaling mode, filter, and FPS cap.
- Windows overlay behavior is isolated in one file for easier future improvement.
- Good base for experimenting with frame generation, sharpening, interpolation, or custom scaling algorithms.

## Cons and Limitations

- Not a true native GPU capture pipeline yet.
- Same-monitor overlay depends on Windows honoring overlay capture exclusion.
- `mss` capture can add latency and may not work well with protected or exclusive fullscreen content.
- OpenCV mode is mainly a fallback and debugging path.
- OpenGL mode requires extra dependencies and is still experimental.
- No real AI upscaling, temporal reconstruction, frame interpolation, or sharpening pipeline is included yet.
- Global hotkey behavior depends on the `keyboard` package and may require elevated permissions.
- Some games or fullscreen apps may block capture, behave differently, or show black frames.

## Troubleshooting

### `ModuleNotFoundError: No module named 'OpenGL'`

Use SDL mode:

```powershell
python main.py --mode sdl
```

Or install the optional OpenGL dependencies:

```powershell
python -m pip install -r requirements-opengl.txt
```

### Black Screen

Use SDL mode first:

```powershell
python main.py --mode sdl --fit stretch --filter nearest
```

If it is still black, your system may not be honoring overlay capture exclusion. Try a non-overlapping debug run:

```powershell
python main.py --source 0 0 960 540 --output 960 0 960 540 --mode sdl
```

If the debug run works, the capture path is working and the issue is same-monitor overlay exclusion.

### High Input Latency

Try:

```powershell
python main.py --mode sdl --filter nearest --fps 60
```

Also avoid unnecessary smoothing. `nearest` is usually cheaper than `linear`.

### Window Does Not Quit

Press:

```text
Ctrl+Q
```

If the global shortcut does not work, run the terminal as administrator or use `Esc` when the overlay can receive focus.

## Development Roadmap

Good next steps:

- Replace `mss` with Windows Graphics Capture or DXGI Desktop Duplication.
- Move scaling fully onto the GPU.
- Add a shader-based sharpening pass.
- Add better frame pacing and present timing.
- Add a GUI for choosing source/output monitor and scaling mode.
- Add logging and runtime diagnostics.
- Add tests for geometry and backend selection.
- Package as a Windows executable.

## License

MIT License. See [LICENSE](LICENSE).

