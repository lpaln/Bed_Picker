# Bed Selector for OrcaSlicer

A lightweight Windows post-processing popup for **OrcaSlicer** (Klipper printers). After slicing, it reads the filament type from your G-code and lets you pick your **Build Plate** (`BED\_MESH\_PROFILE`), **First Layer** bed temp, and **Other Layers** bed temp without maintaining duplicate filament profiles.

## Setup

1. Download **`bed\_picker.exe`** and **`custom\_beds.json`** from the Releases page.
2. Put both files together in the same folder (for example, `C:\\Tools\\BedSelector\\`).
3. Edit `custom\_beds.json` to match your Klipper bed mesh names and preferred temperatures (see below).
4. Open **OrcaSlicer**.
5. Go to **Process** → **Others** → **Post-processing Scripts**.
6. Paste the full path to `bed\_picker.exe`, wrapped in quotes:

```text
   "C:\\Tools\\BedSelector\\bed\_picker.exe"
   ```

7. Slice a model and export or send the G-code. The **Select Build Plate** window will pop up automatically.

> You can also drag and drop any `.gcode` file directly onto `bed\_picker.exe` to run it manually.

## Configuring Custom Beds (`custom\_beds.json`)

Open `custom\_beds.json` in any text editor. Each bed name **must exactly match** the saved mesh profile name in your Klipper configuration (`BED\_MESH\_PROFILE LOAD=<name>`).

```json
{
  "beds": {
    "Carbon Fiber": {
      "PLA": { "first": 60, "other": 55 },
      "PETG": { "first": 75, "other": 70 },
      "ABS": { "first": 100, "other": 100 }
    },
    "Textured PEI": {
      "PLA": { "first": 60, "other": 60 },
      "PETG": { "first": 80, "other": 75 },
      "ABS": { "first": 105, "other": 100 }
    }
  }
}
```

* **First \& Other layer temps:** Use `{ "first": 75, "other": 70 }` to set separate defaults for layer 1 and subsequent layers.
* **Single temp:** You can also use a single number (e.g., `"PLA": 60`), which applies to both fields.
* **Filament matching:** Matches the filament type in the G-code footer (`; filament\_type = ...`). If there is no exact match (e.g., `PA-CF`), it falls back to a prefix match (`PA`), or keeps the existing G-code temperature.
* **Manual override:** You can edit either temperature box in the popup before clicking **Apply**.

## How It Modifies G-code

* Updates `BED=<temp>` in `PRINT\_START` for the first layer.
* Updates only the **first** non-zero `M140`/`M190` command after `PRINT\_START` for other layers (later changes in the file are left alone).
* Inserts or replaces `BED\_MESH\_PROFILE LOAD=<plate>` directly below `PRINT\_START`.
* Clicking **Cancel** or pressing `Esc` leaves the G-code untouched.

## Requirements

* Your printer's start G-code in OrcaSlicer must include a `PRINT\_START` line with `BED=<temp>` (e.g., `PRINT\_START BED=\[bed\_temperature\_initial\_layer\_single]`).

## Building from Source (Optional)

Requires Python 3 on Windows:

```text
pip install pyinstaller
py -m PyInstaller --onefile --noconsole --clean bed\_picker.py
```

This creates **`dist\\bed\_picker.exe`**. Keep `custom\_beds.json` in the same folder as the `.exe`.



\## License



Licensed under the \[GNU General Public License v3.0](LICENSE).



