---
description:
  "Export G-code or HPGL from Rayforge to run on your laser cutter, plotter, or drag cutter.
  Generate output files compatible with GRBL, Smoothieware, and HPGL controllers."
---

# Exporting from Rayforge

Rayforge supports several export options for different purposes:

- **Ruida RD (experimental)** - Export a Ruida job to an `.rd` file
- **G-code** - Machine control output for running jobs
- **HPGL** - Vector output for pen plotters and drag cutters
- **Object Export** - Export individual workpieces to vector formats
- **Document Export** - Export all workpieces as a single file

---

## Exporting Ruida RD files

Select a Ruida RPA machine, then choose **File → Export Ruida RD (Experimental)...**. The generated
file uses the selected machine's settings and does not connect to or upload to the controller.

This export is experimental and has not been verified on a controller. Check the job and machine
settings before use, and follow the laser manufacturer's safety procedures. Exporting does not
resolve a controller's “XY Frame over size” error.

## Uploading Ruida RD files (experimental)

With a connected Ruida RPA machine using direct UDP, choose **Machine → Upload Ruida RD
(Experimental)...**, select a local `.rd` file, and enter an unused controller filename of one to
nine printable ASCII characters. Disconnect other Ruida machines first: select each one and choose
**Machine → Disconnect Ruida...** only when it is idle. Select it and choose **Machine → Reconnect
Ruida** to reconnect later. Confirm the target machine and IP address, and verify that the
controller is idle and the manufacturer's motion and emission safeguards are in place.

This feature has not been verified on a controller. Although Rayforge sends no explicit start
command, the controller could start unexpectedly or overwrite an existing file. Uploading does not
fix frame-size errors and cannot safely be canceled once started. Check the controller before
manually starting the uploaded file.

If a transfer is interrupted or its result is uncertain, Rayforge blocks Ruida connections until
recovery. Secure the laser and inspect the controller, queued jobs, and stored files first; only
when the controller is known safe and idle, choose **Machine → Recover Ruida Upload...** and
confirm. If recovery cannot disconnect a session, restart Rayforge and try again. The guard applies
only to Rayforge processes sharing the same configuration directory; it cannot block other software.

This development setup requires the modified `ruida-pa` checkout installed in Rayforge's
environment. Packaged releases do not yet include the upload implementation.

---

## Exporting Objects

You can export any workpiece to vector formats for use in design software, CAD applications, or for
archiving.

### How to Export

1. **Select a workpiece** on the canvas
2. **Choose Object → Export Object...** (or right-click → Export Object...)
3. **Select format** and save location

### Available Formats

| Format  | Extension | Description                                                                                                    |
| ------- | --------- | -------------------------------------------------------------------------------------------------------------- |
| **RFS** | `.rfs`    | Rayforge's native parametric sketch format. Preserves all constraints and can be re-imported for editing.      |
| **SVG** | `.svg`    | Scalable Vector Graphics. Widely compatible with design software like Inkscape, Illustrator, and web browsers. |
| **DXF** | `.dxf`    | Drawing Exchange Format. Compatible with most CAD applications like AutoCAD, FreeCAD, and LibreCAD.            |
| **CDR** | `.cdr`    | CorelDRAW drawing. Opens in CorelDRAW and other vector editors.                                                |

### Export Notes

- **SVG, DXF and CDR** export the resolved geometry (not parametric constraints)
- Exports use **millimeter units**
- Geometry is scaled to actual dimensions (world space)
- Multiple subpaths (disconnected shapes) are preserved as separate elements

### Use Cases

**Sharing designs:**

- Export to SVG for sharing with Inkscape users
- Export to DXF for CAD software users

**Further editing:**

- Export to SVG/DXF/CDR, edit in external software, re-import

**Archiving:**

- Use RFS for sketch-based designs to preserve editability
- Use SVG/DXF/CDR for long-term storage or non-Rayforge users

---

## Exporting Documents

You can export all workpieces in a document to a single vector file. This is useful for sharing
complete projects or creating backups in standard formats.

### How to Export

1. **Choose File → Export Document...**
2. **Select format** (SVG, DXF or CDR)
3. **Choose save location**

### Available Formats

| Format  | Extension | Description                                                                                                    |
| ------- | --------- | -------------------------------------------------------------------------------------------------------------- |
| **SVG** | `.svg`    | Scalable Vector Graphics. Widely compatible with design software like Inkscape, Illustrator, and web browsers. |
| **DXF** | `.dxf`    | Drawing Exchange Format. Compatible with most CAD applications like AutoCAD, FreeCAD, and LibreCAD.            |
| **CDR** | `.cdr`    | CorelDRAW drawing. Opens in CorelDRAW and other vector editors.                                                |

### Export Notes

- All parts from all workflows are combined into a single file
- Workpiece positions are preserved
- Empty workpieces are skipped
- The bounding box encompasses all geometry
- **CDR** writes a version 12 CorelDRAW drawing with the geometry as curves on one layer and a black
  hairline outline

### Use Cases

- **Project sharing**: Export entire project for collaboration
- **Backup**: Create a visual archive of your work
- **Further editing**: Take the whole design into Inkscape or CAD software

---

## Exporting G-code

Generated G-code contains everything exactly as it would be sent to the machine. The exact format,
commands, numeric precision, etc. depends on the settings of the currently selected machine and its
G-code dialect.

---

### Export Methods

### Method 1: File Menu

**File Export G-code** (Ctrl+E)

- Opens file save dialog
- Choose location and filename
- G-code generated and saved

### Method 2: Command Line

```bash
# Export from command line (if supported)
rayforge --export output.gcode input.svg
```

---

### G-code Output

Generated G-code contains everything exactly as it would be sent to the machine. The exact format,
commands, numeric precision, etc. depends on the settings of the currently selected machine and its
G-code dialect.

---

## Exporting HPGL

For pen plotters and drag cutters that accept HPGL, select an **HPGL plotter/cutter** machine
driver, then use **File → Export G-code...** (Ctrl+E). The save dialog defaults to `.hpgl` and also
accepts `.plt` and `.hgl`.

Rayforge emits vector HPGL using absolute `PA` moves with modal `PU`/`PD` pen state, tool/pen
selection, and optional force/velocity commands. Force is configured per tool in the HPGL driver
settings. Each step's Cut Speed is mapped to HPGL `VS` using the machine's maximum cut speed and the
driver's Maximum VS setting; travel speed is not separately controllable. The default calibration
(1000 mm/min maximum cut speed, Maximum VS 10) emits `VS5` for a 500 mm/min step.

- Tool 0: pen 1, `FS250`
- Tool 1: pen 2, `FS350`

Only vector jobs are supported; raster/scanline operations are rejected with an error. Rayforge does
not write directly to `/dev/usb/lp0` or other device nodes and does not implement throttling. Spool
the exported file with your cutter's normal flow-controlled workflow, for example:

```bash
pv -L 1k job.hpgl | sudo tee /dev/usb/lp0 > /dev/null
```

---

## Related Pages

- [Importing Files](importing) - Getting designs into Rayforge
- [Supported Formats](formats) - File format details
- [G-code Dialects](../reference/gcode-dialects.md) - Dialect differences
- [Hooks & Macros](../machine/hooks-macros.md) - Customizing output
- [3D Preview](../ui/3d-preview.md) - Preview before export
