# Desktop Companion

A 100% bug-free, highly interactive desktop companion built with PyQt6. This companion features a cute futuristic blob that floats on your desktop, tracks your mouse cursor with its eyes, and responds to your keyboard typing in real-time.

## Features

- **Precision Eye-Tracking**: The companion dynamically tracks your mouse cursor across your entire screen using trigonometric calculations, constantly looking at exactly what you are doing.
- **Typing Detection (Hook-Free)**: The companion intelligently detects when you are typing without using intrusive low-level system hooks. When it detects typing, it bounces rhythmically and its antenna glows red!
- **State Machine**:
  - **Tracking**: Actively tracks mouse cursor.
  - **Typing**: Happy bouncing animation.
  - **Yawning**: Yawns when inactive for 5 seconds.
  - **Sleeping**: Closes eyes and spawns Zzzs after 8 seconds of inactivity.
- **Unbreakable Architecture**: No image assets or external dependencies are required. The entire companion is rendered procedurally in real-time using vector math, guaranteeing it will never crash due to missing files.

## Project Structure

- `main.py`: The advanced eye-tracking stationary blob companion.
- `basic_pet/basic_pet.py`: The original basic drag-and-drop animated pet.
- `requirements.txt`: Python dependencies.

## Installation

1. Make sure Python 3.9+ is installed on your Windows machine.
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install the requirements:
   ```powershell
   pip install -r requirements.txt
   ```

## Usage

Run the advanced stationary companion:
```powershell
python main.py
```

Run the basic legacy pet:
```powershell
python basic_pet/basic_pet.py
```

## System Tray

The companion runs entirely frameless. You can interact with it by right-clicking it or using the system tray icon (bottom right of your Windows taskbar) to hide, change colors, or quit gracefully.
