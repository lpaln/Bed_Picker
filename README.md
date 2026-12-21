# Bed Selector for OrcaSlicer

A lightweight Windows post-processing popup for **OrcaSlicer** (Klipper printers). After slicing, it reads the filament type from your G-code to retrieve your defaults and lets you pick your **Build Plate** (`BED_MESH_PROFILE`), **First Layer** bed temp, and **Other Layers** bed temp without maintaining duplicate filament profiles. The custom bed you choose will then be passed onto Klipper to select the correct bed mesh for your selected bed!!

## Setup
**If you already have "Support multi bed types" enabled in your ORCA printer configuration, you can go ahead and disable it as it is not needed for this app.**

<img width="660" height="305" alt="image" src="https://github.com/user-attachments/assets/c8cc8b70-42b4-4d40-a0f8-25834508621a" />

1. Download **`bed_picker.exe`** and **`custom_beds.json`** from the [Releases page](https://github.com/lpaln/Bed_Picker/releases).
2. Put both files together in the same folder (for example, `C:\Tools\BedSelector\`).
3. Edit `custom_beds.json` to add your custom bed names and preferred default temperatures (see below). The names you choose **MUST** match the names of bed mesh profiles you created in Klipper.
4. Open **OrcaSlicer**.
5. Go to **Process** → **Others** → **Post-processing Scripts**.
6. Enter the full path to `bed_picker.exe`, wrapped in quotes:

Example:
```text
   ""C:\Bed_Picker\bed_picker.exe""
   ```
<img width="632" height="411" alt="image" src="https://github.com/user-attachments/assets/0f5ecc35-2c0c-40d4-8d82-f9d6a29e616a" />

7. Slice a model and export or send the G-code. The **Select Build Plate** window will pop up automatically.

<img width="472" height="342" alt="image" src="https://github.com/user-attachments/assets/f58c7777-dc72-4650-acd6-688b2d666d49" />


## Configuring Custom Beds (`custom_beds.json`)

Open `custom_beds.json` in any text editor. Each bed name **must exactly match** the saved mesh profile name in your Klipper configuration (`BED_MESH_PROFILE LOAD=<name>`).

Sample Configuration:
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

### Supported Default Filament Types

OrcaSlicer reports the filament's base type in the G-code footer (`; filament_type = ...`). Using the base name in `custom_beds.json` will automatically match variants (like `-CF`, `-GF`, or `+`) via prefix matching:

`PLA`, `PETG`, `ABS`, `ASA`, `TPU`, `PA`, `PC`, `PVA`, `BVOH`, `HIPS`, `PP`, `PET`, `PCTG`, `PE`, `POM`, `PVB`, `PPS`, `SBS`, `PHA`, `EVA`

* **First & Other layer temps:** Use `{ "first": 75, "other": 70 }` to set separate defaults for layer 1 and subsequent layers.
* **Single temp:** You can also use a single number (e.g., `"PLA": 60`), which applies to both fields.
* **Filament matching:** Matches the filament type in the G-code footer (`; filament_type = ...`). If there is no exact match (e.g., `PA-CF`), it falls back to a prefix match (`PA`), or keeps the existing G-code temperature.
* **Manual override:** You can edit either temperature box in the popup before clicking **Apply**.

## How It Modifies G-code

* Updates `BED=<temp>` in `PRINT_START` for the first layer.
* Updates only the **first** non-zero `M140`\`M190` command after `PRINT_START` for other layers (later changes in the file are left alone).
* Inserts or replaces `BED_MESH_PROFILE LOAD=<your_custom_plate_name>` directly below `PRINT_START`.
* Clicking **Cancel** or pressing `Esc` leaves the G-code untouched.

## Requirements

* Your printer's start G-code in OrcaSlicer must include a `PRINT_START` line with `BED=<temp>` (e.g., `PRINT_START BED=[bed_temperature_initial_layer_single]`).

## Building from Source (Optional)

Requires Python 3 on Windows:

```text
pip install pyinstaller
py -m PyInstaller --onefile --noconsole --clean bed\_picker.py
```

This creates **`dist\bed_picker.exe`**. Keep `custom\_beds.json` in the same folder as the `.exe`.


## License

**Licensed under the \[GNU General Public License v3.0](LICENSE).**



