#!/usr/bin/env python3
"""
Icon Batch Resizer GUI
Outputs PNGs for sizes [16,32,48,64,128,256,512] and a multi-size .ico file.
PNG filenames follow the user's template: "<Title><Size>-Icon-.png"
The .ico is created as "<Title>-Icon.ico" containing all sizes.
"""

import os
import sys
import traceback
from tkinter import Tk, StringVar, Frame, Label, Entry, Button, filedialog, messagebox
from PIL import Image

ICON_SIZES = [16, 32, 48, 64, 128, 256, 512]

def make_icons(source_path: str, title: str, status_callback=None):
    try:
        if not source_path or not os.path.isfile(source_path):
            raise ValueError("A valid source file must be selected.")
        if not title or title.strip() == "":
            raise ValueError("Title must not be empty.")
        title = title.strip()
        out_dir = os.path.dirname(os.path.abspath(source_path))
        # Open image
        img = Image.open(source_path).convert("RGBA")
        # Save individual PNGs
        for size in ICON_SIZES:
            if status_callback:
                status_callback(f"Resizing to {size}x{size}...")
            resized = img.resize((size, size), Image.LANCZOS)
            png_name = f"{title}{size}-Icon-.png"
            png_path = os.path.join(out_dir, png_name)
            # Ensure we save with proper transparency if source has alpha
            # If image is fully opaque we still save RGBA — PNG supports it.
            resized.save(png_path, format="PNG")
        # Create a multi-size .ico
        if status_callback:
            status_callback("Building multi-size .ico...")
        # Pillow can build multi-size ICO by providing sizes parameter.
        ico_name = f"{title}-Icon.ico"
        ico_path = os.path.join(out_dir, ico_name)
        # Use the largest available image for ICO base (512 if available), then ask Pillow to include sizes
        base_size = max(ICON_SIZES)
        base_img = img.resize((base_size, base_size), Image.LANCZOS)
        # Save ICO containing multiple sizes
        base_img.save(ico_path, format="ICO", sizes=[(s, s) for s in ICON_SIZES])
        if status_callback:
            status_callback("Done. Files written to: " + out_dir)
        return True, f"Created PNGs and ICO in: {out_dir}"
    except Exception as e:
        tb = traceback.format_exc()
        if status_callback:
            status_callback("Error: " + str(e))
        return False, f"Error: {e}\n\n{tb}"

class IconResizerGUI:
    def __init__(self, root):
        self.root = root
        root.title("Icon Batch Resizer")
        root.resizable(False, False)
        pad = 8

        self.selected_path = StringVar()
        self.title_text = StringVar()
        self.status_text = StringVar(value="Idle")

        # Layout
        frm = Frame(root, padx=pad, pady=pad)
        frm.grid(row=0, column=0)

        Label(frm, text="Title:").grid(row=0, column=0, sticky="w")
        Entry(frm, width=40, textvariable=self.title_text).grid(row=0, column=1, padx=(6,0))

        Button(frm, text="Browse Image...", command=self.browse_file, width=16).grid(row=0, column=2, padx=(6,0))

        Label(frm, text="Source file:").grid(row=1, column=0, sticky="w", pady=(6,0))
        Entry(frm, width=72, textvariable=self.selected_path).grid(row=1, column=1, columnspan=2, pady=(6,0))

        Button(frm, text="Convert", command=self.convert_action, width=16).grid(row=2, column=0, pady=(12,0))
        Button(frm, text="Quit", command=root.quit, width=16).grid(row=2, column=1, pady=(12,0), sticky="w")

        Label(frm, textvariable=self.status_text, anchor="w", justify="left", wraplength=560).grid(row=3, column=0, columnspan=3, pady=(12,0))

        # Footer help
        help_text = "Outputs PNGs for 16/32/48/64/128/256/512 and a multi-size .ico file in the same folder as the source image."
        Label(frm, text=help_text, anchor="w", justify="left", wraplength=560, fg="gray").grid(row=4, column=0, columnspan=3, pady=(8,0))

    def browse_file(self):
        filetypes = [
            ("Image files", ("*.png", "*.jpg", "*.jpeg", "*.bmp", "*.tga", "*.gif", "*.webp")),
            ("All files", "*.*"),
        ]
        path = filedialog.askopenfilename(title="Select source image", filetypes=filetypes)
        if path:
            self.selected_path.set(path)
            # If title empty, populate default from filename (without extension)
            if not self.title_text.get().strip():
                base = os.path.splitext(os.path.basename(path))[0]
                self.title_text.set(base)

    def set_status(self, txt):
        self.status_text.set(txt)
        # Keep UI updated
        self.root.update_idletasks()

    def convert_action(self):
        src = self.selected_path.get().strip()
        title = self.title_text.get().strip()
        if not src:
            messagebox.showwarning("No file selected", "Please select a source image to convert.")
            return
        if not title:
            messagebox.showwarning("No title", "Please specify a Title.")
            return
        self.set_status("Starting conversion...")
        success, msg = make_icons(src, title, status_callback=self.set_status)
        if success:
            messagebox.showinfo("Success", msg)
            self.set_status("Completed successfully.")
        else:
            messagebox.showerror("Error", msg)
            self.set_status("Failed — see error dialog.")

def main():
    root = Tk()
    app = IconResizerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
