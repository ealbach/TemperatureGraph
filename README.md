# TemperatureGraph

A simple Python GUI application showing live simulated temperature data in a plot that can be zoomed and panned.

## Setup

1. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Run

```bash
python main.py
```

## Standalone Executable

A standalone executable (`main.exe`) is available in the `dist/` folder. This can be run on any Windows computer without requiring Python installation.

Simply double-click `main.exe` or run it from the command line:

```bash
.\dist\main.exe
```

The executable includes all necessary dependencies and is portable. It runs as a GUI application without a console window.

## Features

- Live simulated temperature curve
- Auto-updating chart every 500ms
- Interactive pan and zoom using the Matplotlib toolbar
- Displays the last 60 seconds of data by default
