import json
import os
import re
import sys
import tkinter as tk
from tkinter import ttk, messagebox

if getattr(sys, "frozen", False):
    SCRIPT_DIR = os.path.dirname(sys.executable)
else:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "custom_beds.json")
ICON_PATH = os.path.join(SCRIPT_DIR, "icon.png")


def load_config():
    if not os.path.exists(CONFIG_PATH):
        messagebox.showerror(
            "Missing Config",
            f"Could not find:\n{CONFIG_PATH}\n\nCreate custom_beds.json next to bed_picker.exe / bed_picker.py.",
        )
        sys.exit(1)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_gcode_info(lines):
    filament_type = "Unknown"
    first_layer_temp = None
    other_layer_temp = None
    print_start_idx = None

    # Find PRINT_START near the top
    for i, line in enumerate(lines[:500]):
        stripped = line.strip()
        if stripped.startswith("PRINT_START"):
            print_start_idx = i
            m = re.search(r"\bBED=([0-9]+(?:\.[0-9]+)?)", stripped)
            if m:
                first_layer_temp = int(float(m.group(1)))
            break

    # Look for the first non-zero M140/M190 after PRINT_START for other layers
    if print_start_idx is not None:
        for line in lines[print_start_idx + 1:]:
            stripped = line.strip()
            if stripped.startswith(";"):
                continue
            m = re.match(r"^(?:M140|M190)\s+S([0-9]+(?:\.[0-9]+)?)", stripped)
            if m:
                val = int(float(m.group(1)))
                if val > 0:
                    other_layer_temp = val
                    break

    # Find ; filament_type = ... in the footer
    for line in reversed(lines):
        stripped = line.strip()
        if stripped.startswith("; filament_type ="):
            filament_type = stripped.split("=", 1)[1].strip()
            break

    return filament_type, first_layer_temp, other_layer_temp, print_start_idx


def lookup_default_temps(bed_temps, filament_type, fallback_first, fallback_other):
    if not isinstance(bed_temps, dict) or not filament_type:
        return fallback_first, fallback_other

    ft_upper = filament_type.upper()

    match_val = None
    # Exact match first
    for key, val in bed_temps.items():
        if key.upper() == ft_upper:
            match_val = val
            break

    # Prefix match fallback (e.g., "PA-CF" -> "PA")
    if match_val is None:
        for key, val in bed_temps.items():
            if ft_upper.startswith(key.upper()):
                match_val = val
                break

    if match_val is None:
        return fallback_first, fallback_other

    # Support {"first": X, "other": Y} format or single-number fallback
    if isinstance(match_val, dict):
        first = int(match_val["first"]) if "first" in match_val else fallback_first
        other = (
            int(match_val["other"])
            if "other" in match_val
            else (fallback_other if fallback_other is not None else first)
        )
        return first, other

    val_int = int(match_val)
    return val_int, val_int


def show_dialog(config, filament_type, base_first_temp, base_other_temp):
    beds_dict = config.get("beds", {})
    bed_names = list(beds_dict.keys())
    if not bed_names:
        messagebox.showerror("Config Error", "No beds defined in custom_beds.json.")
        return None, None, None

    result = {"bed": None, "first_temp": None, "other_temp": None}

    # Dark theme palette
    BG = "#1e1e24"
    CARD = "#282832"
    FG = "#f0f0f5"
    MUTED = "#9898a8"
    ACCENT = "#ff6b2b"
    ACCENT_HOVER = "#ff854d"
    INPUT_BG = "#18181d"
    BORDER = "#3a3a48"

    root = tk.Tk()
    root.title("Bed Selector")
    root.configure(bg=BG)
    root.attributes("-topmost", True)
    root.resizable(False, False)

    # Center on screen
    w, h = 380, 275
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (w // 2)
    y = (root.winfo_screenheight() // 2) - (h // 2)
    root.geometry(f"{w}x{h}+{x}+{y}")

    # Allow dragging the frameless window by the header/outer area
    drag = {"x": 0, "y": 0}

    def start_drag(event):
        drag["x"] = event.x_root - root.winfo_x()
        drag["y"] = event.y_root - root.winfo_y()

    def do_drag(event):
        root.geometry(f"+{event.x_root - drag['x']}+{event.y_root - drag['y']}")

    # Styling
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        "Dark.TCombobox",
        fieldbackground=INPUT_BG,
        background=CARD,
        foreground=FG,
        arrowcolor=FG,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=6,
    )
    style.map(
        "Dark.TCombobox",
        fieldbackground=[("readonly", INPUT_BG)],
        foreground=[("readonly", FG)],
        selectbackground=[("readonly", ACCENT)],
        selectforeground=[("readonly", "#ffffff")],
    )
    root.option_add("*TCombobox*Listbox.background", INPUT_BG)
    root.option_add("*TCombobox*Listbox.foreground", FG)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
    root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 10))

    # Main container
    outer = tk.Frame(root, bg=BG, padx=20, pady=18, highlightbackground=BORDER, highlightthickness=1)
    outer.pack(fill="both", expand=True)
    outer.bind("<ButtonPress-1>", start_drag)
    outer.bind("<B1-Motion>", do_drag)

    # Header row with optional icon + title + filament badge
    header = tk.Frame(outer, bg=BG)
    header.pack(fill="x", pady=(0, 14))
    header.bind("<ButtonPress-1>", start_drag)
    header.bind("<B1-Motion>", do_drag)

    if os.path.exists(ICON_PATH):
        try:
            icon_img = tk.PhotoImage(file=ICON_PATH)
            icon_lbl = tk.Label(header, image=icon_img, bg=BG)
            icon_lbl.image = icon_img  # keep reference alive
            icon_lbl.pack(side="left", padx=(0, 8))
            icon_lbl.bind("<ButtonPress-1>", start_drag)
            icon_lbl.bind("<B1-Motion>", do_drag)
        except Exception:
            pass

    title_lbl = tk.Label(
        header,
        text="SELECT BUILD PLATE",
        bg=BG,
        fg=FG,
        font=("Segoe UI", 11, "bold"),
    )
    title_lbl.pack(side="left")
    title_lbl.bind("<ButtonPress-1>", start_drag)
    title_lbl.bind("<B1-Motion>", do_drag)

    tk.Label(
        header,
        text=filament_type,
        bg=ACCENT,
        fg="#ffffff",
        font=("Segoe UI", 9, "bold"),
        padx=9,
        pady=3,
    ).pack(side="right")

    # Card container for inputs
    card = tk.Frame(outer, bg=CARD, padx=14, pady=14, highlightbackground=BORDER, highlightthickness=1)
    card.pack(fill="x")
    card.columnconfigure(1, weight=1)

    # Build Plate dropdown
    tk.Label(card, text="Build Plate", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).grid(
        row=0, column=0, sticky="w", pady=(0, 12), padx=(0, 12)
    )
    bed_var = tk.StringVar(value=bed_names[0])
    bed_combo = ttk.Combobox(
        card,
        textvariable=bed_var,
        values=bed_names,
        state="readonly",
        style="Dark.TCombobox",
        font=("Segoe UI", 10),
    )
    bed_combo.grid(row=0, column=1, sticky="ew", pady=(0, 12))

    # First Layer Temp
    tk.Label(card, text="First Layer", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).grid(
        row=1, column=0, sticky="w", pady=(0, 10), padx=(0, 12)
    )
    first_frame = tk.Frame(card, bg=CARD)
    first_frame.grid(row=1, column=1, sticky="w", pady=(0, 10))

    first_temp_var = tk.StringVar()
    tk.Entry(
        first_frame,
        textvariable=first_temp_var,
        width=6,
        bg=INPUT_BG,
        fg=FG,
        insertbackground=FG,
        relief="flat",
        font=("Segoe UI", 11, "bold"),
        justify="center",
        highlightbackground=BORDER,
        highlightcolor=ACCENT,
        highlightthickness=1,
    ).pack(side="left", ipady=4)
    tk.Label(first_frame, text="°C", bg=CARD, fg=MUTED, font=("Segoe UI", 10)).pack(
        side="left", padx=(6, 0)
    )

    # Other Layers Temp
    tk.Label(card, text="Other Layers", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).grid(
        row=2, column=0, sticky="w", padx=(0, 12)
    )
    other_frame = tk.Frame(card, bg=CARD)
    other_frame.grid(row=2, column=1, sticky="w")

    other_temp_var = tk.StringVar()
    tk.Entry(
        other_frame,
        textvariable=other_temp_var,
        width=6,
        bg=INPUT_BG,
        fg=FG,
        insertbackground=FG,
        relief="flat",
        font=("Segoe UI", 11, "bold"),
        justify="center",
        highlightbackground=BORDER,
        highlightcolor=ACCENT,
        highlightthickness=1,
    ).pack(side="left", ipady=4)
    tk.Label(other_frame, text="°C", bg=CARD, fg=MUTED, font=("Segoe UI", 10)).pack(
        side="left", padx=(6, 0)
    )

    def update_temp_for_bed(*_args):
        bed_temps = beds_dict.get(bed_var.get(), {})
        default_first, default_other = lookup_default_temps(
            bed_temps, filament_type, base_first_temp, base_other_temp
        )
        first_temp_var.set("" if default_first is None else str(default_first))
        other_temp_var.set("" if default_other is None else str(default_other))

    bed_combo.bind("<<ComboboxSelected>>", update_temp_for_bed)
    update_temp_for_bed()

    # Buttons
    btn_frame = tk.Frame(outer, bg=BG)
    btn_frame.pack(fill="x", pady=(16, 0))

    def on_ok(event=None):
        chosen_bed = bed_var.get().strip()
        raw_first = first_temp_var.get().strip()
        raw_other = other_temp_var.get().strip()

        chosen_first = None
        chosen_other = None
        try:
            if raw_first:
                chosen_first = int(float(raw_first))
            if raw_other:
                chosen_other = int(float(raw_other))
        except ValueError:
            messagebox.showerror("Invalid Temperature", "Enter valid numbers for Bed Temps.", parent=root)
            return

        result["bed"] = chosen_bed
        result["first_temp"] = chosen_first
        result["other_temp"] = chosen_other
        root.destroy()

    def on_cancel(event=None):
        root.destroy()

    cancel_btn = tk.Button(
        btn_frame,
        text="Cancel",
        command=on_cancel,
        bg=CARD,
        fg=MUTED,
        activebackground=BORDER,
        activeforeground=FG,
        relief="flat",
        font=("Segoe UI", 9, "bold"),
        padx=14,
        pady=6,
        cursor="hand2",
        bd=0,
    )
    cancel_btn.pack(side="right", padx=(8, 0))

    apply_btn = tk.Button(
        btn_frame,
        text="Apply",
        command=on_ok,
        bg=ACCENT,
        fg="#ffffff",
        activebackground=ACCENT_HOVER,
        activeforeground="#ffffff",
        relief="flat",
        font=("Segoe UI", 9, "bold"),
        padx=20,
        pady=6,
        cursor="hand2",
        bd=0,
    )
    apply_btn.pack(side="right")

    apply_btn.bind("<Enter>", lambda _e: apply_btn.configure(bg=ACCENT_HOVER))
    apply_btn.bind("<Leave>", lambda _e: apply_btn.configure(bg=ACCENT))

    root.bind("<Return>", on_ok)
    root.bind("<Escape>", on_cancel)
    bed_combo.focus_set()

    # Remove OS title bar right before showing
    root.overrideredirect(True)

    root.mainloop()
    return result["bed"], result["first_temp"], result["other_temp"]


def apply_changes(lines, print_start_idx, chosen_bed, chosen_first, chosen_other):
    # Update BED=<temp> in PRINT_START for first layer
    if chosen_first is not None:
        start_line = lines[print_start_idx]
        if re.search(r"\bBED=[0-9]+(?:\.[0-9]+)?", start_line):
            start_line = re.sub(
                r"\bBED=[0-9]+(?:\.[0-9]+)?",
                f"BED={chosen_first}",
                start_line,
                count=1,
            )
            lines[print_start_idx] = start_line

    # Update the first non-zero M140/M190 after PRINT_START for other layers
    if chosen_other is not None:
        for i in range(print_start_idx + 1, len(lines)):
            stripped = lines[i].strip()
            if stripped.startswith(";"):
                continue
            m = re.match(r"^(M140|M190)\s+S([0-9]+(?:\.[0-9]+)?)(.*)$", stripped)
            if m and int(float(m.group(2))) > 0:
                lines[i] = f"{m.group(1)} S{chosen_other}{m.group(3)}\n"
                break

    mesh_cmd = f"BED_MESH_PROFILE LOAD={chosen_bed}\n"

    next_idx = print_start_idx + 1
    if next_idx < len(lines) and lines[next_idx].strip().startswith("BED_MESH_PROFILE LOAD="):
        lines[next_idx] = mesh_cmd
    else:
        lines.insert(next_idx, mesh_cmd)

    return lines


def main():
    if len(sys.argv) < 2:
        print("Usage: python bed_picker.py <path_to_gcode>")
        sys.exit(0)

    gcode_path = sys.argv[1]
    if not os.path.exists(gcode_path):
        sys.exit(0)

    config = load_config()

    with open(gcode_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    filament_type, base_first_temp, base_other_temp, print_start_idx = parse_gcode_info(lines)
    if print_start_idx is None:
        sys.exit(0)

    chosen_bed, chosen_first, chosen_other = show_dialog(
        config, filament_type, base_first_temp, base_other_temp
    )
    if not chosen_bed:
        sys.exit(0)

    updated_lines = apply_changes(lines, print_start_idx, chosen_bed, chosen_first, chosen_other)

    with open(gcode_path, "w", encoding="utf-8") as f:
        f.writelines(updated_lines)


if __name__ == "__main__":
    main()