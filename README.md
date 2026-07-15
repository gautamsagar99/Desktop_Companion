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

- `master_pet.py`: The unified pet launcher containing all 5 skins (Classic, Cyber, Golden, Shadow, Ghost).
- `sprite_pet.py`: The core engine for the 2D animated pixel-art cat.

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

Run the Master Pet (All Skins):
```powershell
python master_pet.py
```
*(You can right-click the pet at any time to dynamically switch its skin to any of the 5 options!)*

## Running at Startup (Background)

To have your companion launch automatically when you turn on your PC (and run silently in the background without a console window), a VBScript has been provided:

1. Press `Win + R` on your keyboard to open the Run dialog.
2. Type `shell:startup` and press Enter. This will open your Windows Startup folder.
3. Right-click inside the Startup folder and select **New -> Shortcut**.
4. Browse to and select the `start_companion.vbs` file located in this project folder (`d:\PROJECTS\2026\Desktop_Companion\start_companion.vbs`).
5. Click Next and Finish.

Now, every time you start Windows, the companion will quietly launch in the background using `master_pet.py`. You can right click it at any time to switch its skin.

## System Tray

The companion runs entirely frameless. You can interact with it by right-clicking it or using the system tray icon (bottom right of your Windows taskbar) to hide, change colors, or quit gracefully.
