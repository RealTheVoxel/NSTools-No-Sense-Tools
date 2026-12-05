# NSTools — No Sense Tools

A collection of useless but fun desktop effects for Windows: icons run away from your cursor, fall under gravity, get pulled into a black hole, or line up into a snake. Pixel geese roam the screen, and clicking anywhere cracks "glass" into flying shards.

![Main window](screenshots/main.png)

## Modes

| Mode | What it does |
|---|---|
| **Runaway Icons** | Desktop icons flee from the cursor within a radius |
| **Gravity Icons** | Icons fall, collide, bounce and spin |
| **Black Hole** | A vortex pulls and swirls icons; drag it around |
| **Icon Snake** | Icons form a snake and slither around the screen |
| **Pixel Geese** | Pixel geese walk along the screen edges; grab and throw them |
| **Screen Trip** | Rainbow strobes and phantom icon clones |
| **Break Screen** | Click anywhere to crack and shatter glass |

<p align="center">
  <img src="screenshots/welcome.png" width="49%" alt="Welcome screen">
</p>

## Requirements

- Windows 10/11
- Python 3.10+ (tested on Python 3.13)
- Dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

## Run from source

```bash
python nstools.py
```

On first run, `nstools.ico` is created next to the script if it is missing.

## Build the .exe

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --icon="nstools.ico" --add-data "nstools.ico;." --name="NSTools" --collect-all customtkinter nstools.py
```

The finished file lands in `dist\NSTools.exe`. You can also use `build.bat`.

> For GitHub, attach the `.exe` to **Releases** instead of committing it: `build/` and `dist/` are already ignored via `.gitignore`.

## First run and troubleshooting

The standalone `.exe` bundles Python and all libraries — users do not need to install anything. However:

- **Windows SmartScreen** may show "Windows protected your PC" for unsigned builds. Click **More info → Run anyway**.
- **Antivirus false positives** are common for one-file PyInstaller binaries (even a clean build). Add an exception for the file if needed.
- **Do not run two instances** at the same time — they control the same desktop icons.
- Administrator rights are not required.

## How it works

- The app finds the desktop icons list (`SHELLDLL_DefView` → `SysListView32`) and reads/moves icon positions via `LVM_GETITEMPOSITION` / `LVM_SETITEMPOSITION`.
- The overlay is a transparent window covering the whole virtual screen (including negative origins for monitors on the left/top).
- Icon positions are saved when a mode starts and restored when it stops — including `Reset`, `Reset All`, and closing the app. The `LVS_EX_SNAPTOGRID` style is restored as well.
- The "floor" height comes from the primary monitor's work area (`SPI_GETWORKAREA`), so effects never go under the taskbar.
- The UI and overlay are built for Windows scaling 125–200%, Full HD/2K/4K and multi-monitor setups.

This project uses semi-documented Windows shell mechanisms; behavior may change in future Windows builds.

## Notes

- **Photosensitivity.** Screen Trip contains frequent flashing and rapid color changes. Do not enable it if there is a risk of photosensitive epilepsy.
- If the process is killed forcibly, icons may stay in their new positions — restart `explorer.exe` or re-enable auto-arrange icons. Normal close restores everything.

## Repository layout

```
nstools.py          source code
nstools.ico         application icon
requirements.txt    dependencies
build.bat           exe build script
screenshots/        screenshots for the README
```

## License

Not specified. If you plan an open-source project, add a `LICENSE` file (e.g., MIT) — without one the code defaults to "all rights reserved".