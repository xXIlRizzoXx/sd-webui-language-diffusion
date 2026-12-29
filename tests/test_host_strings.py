"""UI strings of the supported hosts and extensions that must have a key in every locale.

javascript/localization.js translates a text only when it is EXACTLY a
dictionary key (case and punctuation included), so a host string that is
spelled differently from the key, or that was renamed upstream, stays
English. The lists below are copied verbatim from the sources; when
LD_HOST_ROOT points to a WebUI, the strings of that WebUI are also checked
against its real files, so a typo in a list cannot pass unnoticed.
"""

import ast
import glob
import html
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from _host import HOST_ROOT
from test_locales import UNDECLINED_NAMES, load_locales

TESTS = os.path.dirname(os.path.abspath(__file__))

# AUTOMATIC1111 1.10.1 core and builtin extensions. Many labels are the
# sentence-case twins of Forge Neo's Title Case keys ("Sampling method" vs
# "Sampling Method"); the rest exist only in A1111 (Train tab, scripts,
# settings, hints.js tooltips, Script dropdown titles). Settings hints are
# listed as drawn: "(hint)".
with open(os.path.join(TESTS, "a1111_strings.json"), encoding="utf-8") as _f:
    A1111_STRINGS = json.load(_f)

# Settings hints added with .needs_restart() / .needs_reload_ui().
RELOAD_HINTS = ["(requires restart)", "(requires Reload UI)"]

# ADetailer Ultimate v26.2.0+plus.8 strings that were added or reworded.
ADETAILER_PLUS8 = [
    '📖 A full guide to every option is available as its own top tab — turn on "Show the ADetailer Guide tab" in Settings → ADetailer to display it.',
    "Reset every tab",
    "Auto class-guard",
    "For each detected region, adds its class name to the positive prompt and every other class of the current detector model to the negative prompt, so a correct detection is not regenerated as a different class. Your per-class prompts override it. Works with any class-based detector including mediapipe face-features; no effect on class-less detectors (the other mediapipe face-box models).",
    "Class-guard emphasis",
    "Weight applied to the class name added to the positive prompt, e.g. 1.2 gives (face:1.20). 1.0 = no emphasis. Only used when Auto class-guard is on.",
    "Strip LoRAs from the detailer prompt",
    "Removes <lora:...> tags from the prompt sent to the detailer, so LoRAs in the main prompt don't bleed onto the detailed region. Runs last, so it wins over Use LoRAs from main prompt when both are on.",
    "Run this tab only when hires.fix is on, on the upscaled image. With hires.fix off this tab is skipped. No effect in img2img.",
    "Drop or paste an image and press the button to run the full ADetailer detect + inpaint pass on it — using this tab's detector, detailer checkpoint, prompt, LoRAs, text encoder and VAE — without regenerating the base image. Handy for trying different detailer setups on a finished picture (requested in #4). Or paste a folder path below to batch-process every image inside it, saving each result.",
    "Or batch a whole folder (optional)",
    "Paste a folder path to detail every image inside it",
    "Runs on every image in this folder and saves each result to the ADetailer-Inpaint outputs folder (or beside each source, see below). Leave empty to use the single image above; if both are set, the folder wins.",
    "📁 Save results in the source folder instead",
    "Batch only: write each result beside its source file as name-ad (a new file), instead of the ADetailer-Inpaint folder. Existing files are NEVER overwritten — if the name is taken it uses name-ad-1, name-ad-2, and so on — so your originals are always kept. Files already ending in -ad, -ad-1, -ad-2 and so on are skipped (the status counts them), so re-runs don't reprocess earlier results.",
    "Detection resolution (0 = default)",
    "Detector inference resolution. 0 keeps the detector's own size, the one it was trained at (640 for the bundled models, 1024 for some others). A value above that size finds smaller or more distant parts but uses more VRAM and time; a lower value can miss parts.",
    "Inpaint only these detections, e.g. 1,3,5 (blank = all)",
    "The numbers are the ones shown on the Detection preview boxes. Two-step flow: run the Detection preview to see the numbers, type the ones you want to keep here (single numbers or ranges like 1-3), then generate. Blank inpaints every detection. The numbers only line up if the detector, confidence and detection resolution are the same between the preview and the run. Ignored in Process classes sequentially mode (each class is detailed in full there).",
    "Dynamic denoise by area",
    "Scales this tab's denoise by the detected region's size — smaller regions get more denoise. 0 = use the global Settings value (off unless set there); 2-4 is a good range.",
    "Show the ADetailer Guide tab (top tab bar)",
    "(Adds a '📖 ADetailer Guide' tab next to Settings with the full option reference)",
    "Verbose diagnostic log",
    "(Prints an ordered block to the console for every pass: all per-tab settings, what was detected (class / confidence / mask size), the resolved prompt for each region, and timings + VRAM. Off by default)",
    "(When enabled, ADetailer no longer runs automatically after each generation. The image goes straight to the gallery untouched. To apply ADetailer to a finished image, use 'Run ADetailer on an image' in any ADetailer tab, which works while this option is on, or send the image to img2img and disable this option. Useful when you want to review the generated image first and only run ADetailer on the ones worth refining.)",
    "Reset ADetailer settings — restores every option on this page (max tabs, save paths, bbox sort, manual mode, remember-last, etc.) to the value declared in the extension's source. Per-tab widget values saved in user_state.json are kept. To reset them, use Reset in the ADetailer panel; with Remember last-used settings enabled, the defaults are saved on the next Generate click.",
    "ADetailer Guide",
    "Copy all of this tab's settings to the clipboard, including its detector, class filter and enabled state.",
    "Reset this tab's widgets and preset selection to defaults, and clear the shared clipboard. Saved presets are kept.",
    "Export as a download needs Gradio 4 (Forge / Forge Neo). On this WebUI, back up user_presets.json from the extension folder instead.",
    "📖 Guide",
    "Open the ADetailer Guide",
    "📥 Paste from 1st tab",
    "📥 Paste from 2nd tab",
    "📥 Paste from 3rd tab",
    "📥 Paste from 4th tab",
    # Preset dropdown default (PRESET_NONE) and the Settings placeholder.
    "(none)",
    "comma-separated list of script names",
]

# Forge Neo img2img Resize Mode, renamed upstream (choices and hints.js tooltips).
FORGE_RESIZE_MODE = [
    "Just Resize",
    "Crop and Resize",
    "Resize and Fill",
    "Latent Upscale",
    "Preserve Aspect Ratio",
    "Append PNG Info",
    "Resize the input image directly to the target resolution",
    "Resize the image while maintaining the aspect ratio: Crop the excessive parts",
    "Resize the image while maintaining the aspect ratio: Fill the empty parts with neighboring colors",
    'Same as "Just Resize" but resize the input latent instead of the input image',
    "Resize the image while maintaining the aspect ratio; Scale the short-side using the same ratio as the long-side",
]

# Forge Neo Checkpoint Merger tab, rewritten upstream.
FORGE_MERGER = [
    "Save Current Model (only supports SD1 / SDXL / Flux)",
    "Filename",
    '(will save in "Stable-diffusion" folder)',
    "Save UNet Only",
    "Save Checkpoint (UNet + Clip + VAE)",
    "Pending...",
    "Success!",
    "Success",
    "Failed...",
    "Primary Model (A)",
    "Secondary Model (B)",
    "Tertiary Model (C)",
    "No Interpolation",
    "Weighted Sum",
    "Add Difference",
    "Require 1 Model ; Mainly for format conversion",
    "Require 2 Model ; Result is calculated as A * (1 - M) + B * M",
    "Require 3 Model ; Result is calculated as A + (B - C) * M",
    "Multiplier (M)",
    "Filename to Save",
    "will be based on Interpolation Method if empty",
    "Layers to Discard",
    "in Regex format",
    "Save Metadata",
    "Copy Metadata from",
    "Include Merge Recipe",
    "Metadata in JSON Format",
    "Preview Metadata from Models",
]

# Forge Neo strings added or renamed since May 2026: settings, refiner, LoRA
# metadata editor, ControlNet canvas editor and DetectMap options, PiD,
# Sparse, DeGrid. Settings hints are listed as drawn: "(hint)".
FORGE_SINCE_MAY = [
    "Show a browser confirmation before leaving the page",
    "Remove leading and trailing whitespaces from the prompts",
    "Output Directory for Hires. fix Images",
    "Enable undo / redo history for prompt fields",
    "Hide Schedulers",
    "Resolution Step",
    "Keep generating even when the WebUI browser tab is not in focus",
    "[Klein] Enable Reference",
    "[Qwen 2.1] Enable Reference",
    "[Anima] Enable Reference",
    "[Krea2] Enable Reference",
    "[Moss-Image] Reference Method",
    # Checkpoint metadata editor (Forge Neo, 06/11/2026), which replaced
    # "Base model" and "Preferred VAE / Text encoder(s)".
    "Model Arch",
    "Preferred VAE / Text Encoder",
    "Batch Cond/Uncond",
    "Show filenames without folder in the VAE / Text Encoder dropdown",
    "(if empty, save in the txt2img folder above)",
    "(requires specfic Edit LoRA)",
    "(less effective on macOS)",
    '("64" is recommended to prevent compatibility issues)',
    '(for "Generate forever")',
    "(enable Edit ; disable img2img)",
    "(do both positive and negative denoising in the same batch ; increase speed & VRAM usage)",
    "(if disabled, modules under subdirectories will be listed like sdxl/clip-l-anime.safetensors)",
    "Show All Pages",
    "Show Single Page",
    "(use model of same architecture)",
    "percentage of total steps",
    "Refiner CFG Scale",
    "use original if < 1.0",
    "LoRA Replacements",
    "Generate Canvas",
    "Advanced Parameters",
    "Number of Subjects",
    "0 for Blank Canvas",
    "Vertical Position",
    "Randomize Bias",
    "Rectangle",
    "Oval",
    "Mask Shape",
    "Do not append DetectMap to output Gallery",
    "Save DetectMap to disk",
    "Directory to save DetectMap",
    "Training Dataset Tags",
    "Activation Text",
    "append to positive prompt along with Lora",
    "Preferred Weight",
    'set to 0 to use "Default Weight for Extra Networks" in Settings',
    "append to negative prompt",
    "Random Prompt",
    "(leave empty to use main prompt)",
    "Degrade Sigma",
    "(denoising strength)",
    "(fix discoloration issue)",
    "Dense Blocks",
    "blocks to keep dense (i.e. slower / better quality)",
    "Verbose (Debug)",
    "higher = faster & worse quality",
    "Tokens Threshold",
    "model & resolution dependent ; higher = slower & better quality",
    "Extra Tokens",
    "higher = slower & better quality",
    "0.0 for Auto",
    "Upload JSON",
    "Upload an OpenPose .json",
    "Download the Pose as .json",
    "Download",
    "Download Preview",
    # October 2026 update: the X/Y/Z "VAE (state_dict only)" axis and the
    # Settings > UI Alternatives cost system option with its info.
    'VAE ("state_dict" only)',
    "Enable the cost system for X/Y/Z Plot",
    "(swap expensive axis (e.g. Checkpoint) the least number of times ; may generate images out of the order"
    " specified in the UI)",
]

# Forge Neo strings added or renamed from 21/10 to 22/11/2026 (6d5aa3bc): the
# rewritten Extensions tab (A1111 1.10 keeps the old spellings, which stay
# keys), Alpha Threshold, Moss-Image Skip Layer Guidance, the reference image
# size setting and the JSON Builder page of Extra Networks. Settings hints
# are listed as drawn: "(hint)". Left English: MP / AR, the 2025+ checkbox,
# the JSON field names (object, character, text, caption), browser dialogs
# and messages built on the spot.
FORGE_SINCE_OCTOBER = [
    "Apply and Restart UI",
    "Apply and Quit",
    "Check for Updates",
    "Disable Extensions",
    "Load from Index",
    "Note: This index is maintained by third parties ; Please verify the Extension before installing",
    "Filter Type",
    "Tags Logic",
    "any",
    "Hidden Tags",
    "GitHub Repository URL",
    "Branch Name",
    "leave empty for default",
    "Local Folder Name",
    "leave empty for auto",
    "State to Restore",
    "Cancelled",
    "Select a Config to Restore from",
    "Alpha Threshold",
    "(alpha below this value is considered fully transparent)",
    "[Moss-Image] Enable Skip Layer Guidance",
    "(the official document recommends skipping uncond for layer 22, optionally 24 and 26)",
    "Layers to Skip",
    "(comma-separated block indices)",
    "Start Percent",
    "End Percent",
    "Maximum Side Length for Reference Images",
    "(applies to reference images from img2img and ImageStitch)",
    "(set to 0 for no limit)",
    "Set Resolution",
    "Summary",
    "Meta",
    "Add Item",
    "Clear All",
    "Send to Prompt",
    "Load from Prompt",
    "Save JSON",
    "Load JSON",
    "Save/Load",
    "Fit to View",
    "Use Selected Gallery Image",
    "Load Background From File",
    "Reset Background",
    "Expand items",
    # Set later by JS on the same button: LD's title observer translates them.
    "Collapse Items",
    "Expand Items",
    "global caption",
    "meta tags (comma separated)",
    "e.g. LoRA",
]

# The only instructions of the JSON Builder page: the tooltip of its question
# mark button, five lines (TUTORIAL in main.js, without the outer whitespace,
# as hints_i18n_patch.js looks it up).
JSON_BUILDER_JS = os.path.join("extensions-builtin", "sd_forge_json_builder", "javascript", "main.js")
JSON_BUILDER_GUIDE = """\
Each item is one region: pick a label (object / character / text), write a caption, then drag the bounding box to position it, or drag the bottom-right corner to resize it. Double-clicking a bounding box or the text field in the list brings it to the front.
Fields in the side list are edited with a single click. Double-clicking any field syncs it to the main prompt: both fields become highlighted, and editing one updates the other, allowing the usage of Extensions like auto-complete. Double-click the same field again to unlink.
"Send to Prompt" validates the layout then compiles it into the main prompt, and sets the width and height; "Load from Prompt" reads a compiled prompt and the sizes back into the editor, mainly for reading infotext; "Save/Load JSON" stores the draft as a .json file on disk.
"Extra" is appended to the prompt after the JSON structure, mainly for LoRA syntax.
Canvas Controls: scroll to zoom, middle-drag to pan, double-click empty space or click magnifier button to reset view."""

# Forge Neo strings renamed in December 2026 (1d8acfe7): the paste_safe_guard
# setting. The setting "Delay before a prompt edit is sent to Gradio" and its
# help line were removed then; their keys stay for the earlier versions.
# From 8b582a82 (19/12/2026): the Preset Editor page of Settings, the
# percentage-based live previews, the reworded Settings in UI page, the
# Quicksettings accordion choices and the Spark-Attn slider. The older
# spellings ("Generate live preview every N step") stay keys too. Left
# English: the heading "txt2img Hires. Fix", the method names Sol-Attn and
# Spark-Attn, Tau, and 'Name "..." already exists...', built on the spot.
# From d36fbbd7 (29/12/2026): the two options of PiD Integrated and the Forecast
# Cache method of Spectrum Integrated. Left English: the choices of its "Mode"
# radio, Spectrum and Forecast Cache, which are method names.
# From 137a0bb8 (29/12/2026): the setting of its batched prompt encoding.
FORGE_SINCE_DECEMBER = [
    'Block "Read generation parameters" (↙️) when the negative prompt is not empty',
    "Preset Editor",
    "Architecture",
    "Rename Preset",
    "New Preset",
    'Rename: change the name of the currently selected Preset to "Preset Name" ; New: add a new Preset with "Preset Name"'
    ' name and "Architecture" values',
    'Use "Reload UI" to refresh the main Preset dropdown',
    "A name is required...",
    "A new name is required...",
    "Use a percentage-based live preview interval",
    "Generate live preview every N steps",
    "Generate live preview every N percent",
    "(1.0 = only after completion of a batch)",
    "Number of Columns for the added Settings",
    "(actual count depends on the browser window width)",
    "Place the added Settings under an Accordion",
    "(entries to also appear in txt2img interface)",
    "(entries to also appear in img2img interface)",
    "Closed",
    "Opened",
    "Keep Percent",
    "percentage of key blocks kept for exact attention",
    "Save Original Image",
    "(before PiD)",
    "Override Sampling Parameters",
    "(show PiD parameters in infotext)",
    "Mode",
    "Reuse Threshold",
    "higher = more speed & less accurate",
    "Max Skip",
    "higher = skip more steps",
    "Batch Prompt Encoding",
    "(encode multiple prompts at once before sampling)",
    "(currently support Scripts [e.g. Prompt Matrix] only)",
]

# Forge Neo's Preset Editor draws its checkbox as "Display Shift Slider" and
# relabels it in place, f"Show {_label} Slider", as soon as a preset is picked
# (at page load too). The older key must stay.
PRESET_EDITOR_SLIDER_LABELS = ["Show Shift Slider", "Show Distilled CFG Slider"]
PRESET_EDITOR = os.path.join("extensions-builtin", "forge_presets_editor", "scripts", "editor.py")

# The img2img tabs whose name A1111's canvas-zoom-and-pan reads back from the
# page (tabNameToElementId in zoom.js): translated, the tab is not found and
# the red preview of the new proportions vanishes. Same text in every locale.
A1111_ZOOM_JS = os.path.join("extensions-builtin", "canvas-zoom-and-pan", "javascript", "zoom.js")
TAB_NAMES_READ_BACK = ["Inpaint sketch", "Inpaint", "Sketch"]

# The hotkeys tooltip of the same extension, `<b>${key}</b> - ${action}`: the
# text node after the bold key is "- Zoom canvas", hyphen included. The key of
# the first two actions is a modifier picked in Settings plus " + wheel".
A1111_HOTKEY_CONFIG = os.path.join("extensions-builtin", "canvas-zoom-and-pan", "scripts", "hotkey_config.py")
CANVAS_HOTKEY_ACTIONS = ["Zoom canvas", "Adjust brush size", "Reset zoom", "Fullscreen mode", "Move canvas", "Overlap"]
CANVAS_WHEEL_MODIFIERS = ["Shift", "Ctrl", "Alt"]

# Core strings shown by both hosts: the Generate / Interrupt right-click menu
# (contextMenus.js) and the img2img Batch "Parameters to take from png info"
# checkboxes.
BOTH_HOSTS_CORE = ["Generate forever", "Cancel generate forever", "Model hash", "CFG scale",
                   # Result panel (call_queue.py f-string), Interrupt toast (gr.Info)
                   # and the plain Extensions table headers (ui_extensions.py).
                   "Time taken:", "Generation will stop after finishing this image, click again to stop immediately.",
                   "Branch", "Version", "Date", "Update", "Action", "Commit",
                   # Settings and Extensions radio / dropdown choices whose
                   # siblings are translated.
                   "Ignore", "Apply if any", "Discard", "Path", "Date Created", "Date Modified", "Alias from file",
                   "Disable", "Local", "Remote",
                   # Model metadata editors: the Forge "Base model" / "Model Arch" radio and
                   # LoRA "Preset" dropdown, the A1111 Lora "Stable Diffusion
                   # version" dropdown.
                   "Unknown",
                   # img2img Batch "From directory" help (ui.py, one node per
                   # <br> line), Settings > Sysinfo links and check result
                   # (ui_settings.py), the progress bar before the task starts
                   # (progress.py).
                   "Process images in a directory on the same machine where the server is running.",
                   "Use an empty output directory to save pictures normally instead of writing to the output directory.",
                   "Add inpaint batch mask directory to enable inpaint batch processing.",
                   "Disabled when launched with --hide-ui-dir-config.",
                   "Download system info", "(or open as text in a new page)", "Valid", "Invalid", "Waiting...",
                   # Settings > Defaults "View changes" table and "Apply" result
                   # (ui_loadsave.py) and the Extensions Backup/Restore config
                   # view (ui_extensions.py).
                   "Old value", "New value", "No changes", "No changes.", "WebUI State", "Extension State", "Filepath:",
                   "Created at:", "This file is corrupted"]

# Gradio's own upload area texts (svelte-i18n "en" strings of the Gradio 3.41
# and 4.40 front-ends): "Drop File Here - or - Click to Upload" on gr.File /
# gr.Files. Gradio picks its own upload texts from the browser language (no
# Italian bundle); on an English browser they stay English, so LD keys them.
GRADIO_UPLOAD_TEXTS = ["Drop Image Here", "Drop File Here", "Click to Upload"]

# The box Gradio draws over a panel while it waits ("processing | 3.2s",
# "queue: 2/3 |"): fixed English texts, as the front-end bundles write them.
# The key is the trimmed one.
GRADIO_STATUS_TEXTS = ["processing |", "queue: "]

# The box of a running upload in Gradio 4 (Forge Neo), "Uploading 12 files...":
# five text nodes, and the words "file" / "files" are too common to be keys.
# Gradio 3.41 writes "Uploading..." in one piece.
GRADIO4_UPLOADING_TEXT = "Uploading "


def _gradio_assets(root):
    """The .js files of the Gradio front-end in the host's venv: Lib/site-packages
    on Windows, lib/python3.x/site-packages on Linux and macOS."""
    found = set()
    for lib in ("Lib", os.path.join("lib", "python3*")):
        found.update(glob.glob(os.path.join(glob.escape(root), "venv", lib, "site-packages", "gradio", "templates",
                                            "frontend", "assets", "*.js")))
    return sorted(found)


def _host_gradio_assets(root):
    """_gradio_assets(root) or, for a WebUI without its own venv folder (one-click
    package, VENV_DIR moved or "-"), the same files of the running Python's Gradio."""
    found = _gradio_assets(root)
    if found:
        return found
    try:
        spec = importlib.util.find_spec("gradio")
    except ValueError:  # a stub without a spec in sys.modules
        return []
    if spec is None or not spec.origin:
        return []
    return sorted(glob.glob(os.path.join(glob.escape(os.path.dirname(spec.origin)), "templates", "frontend", "assets",
                                         "*.js")))


# Emphasis Mode radio choices and legend (both hosts build them from the
# name of each Emphasis class).
EMPHASIS_NAMES = ["None", "Ignore", "Original", "No norm"]
EMPHASIS_SOURCES = (os.path.join("backend", "text_processing", "emphasis.py"), os.path.join("modules", "sd_emphasis.py"))

# AUTOMATIC1111 only: choices of radios whose siblings are translated
# (fp8_storage, live_preview_content, postprocessing caption action, canvas
# hotkeys "Disable function that you don't use").
A1111_CHOICES = ["Enable for SDXL", "Combined", "Keep", "Prepend", "Append", "Zoom", "Hotkey enlarge brush",
                 "Hotkey shrink brush", "Moving canvas", "Fullscreen", "Reset Zoom", "Overlap"]

# Choice keys that existed with an English value although their siblings
# ("all", "both") are translated. "extensions" is also the French word.
UNTRANSLATED_CHOICES = ["none", "extra", "extensions"]
UNTRANSLATED_CHOICES_SAME = {("fr_FR", "extensions")}

# Choices that stay English in every locale (technical names, letters, the
# Tab key, "Automatic", which several settings infos quote in English, and
# Forge's torch.compile presets), so a choice group may leave them without a
# key.
CHOICES_KEPT_ENGLISH = {"B", "C", "CLIP", "DeepBooru", "Automatic", "guard_filter_fn", "dynamic",
                        "max-autotune", "max-autotune-no-cudagraphs", "reduce-overhead", "Zero Terminal SNR", "Tab",
                        # [Moss-Image] Reference Method (Forge Neo, 27/10/2026): method names.
                        "ai-toolkit", "Moss-Image-Edit"}

# Texts of the html/ templates (footer, Extra Networks pane) and of the
# Quicksettings "[info]" link, shown by both hosts. "Sort:" is the trimmed
# "<small>Sort: </small>".
BOTH_HOSTS_HTML = ["Sort:", "Nothing here. Add some content to the following directories:", "info"]
FORGE_HTML = ["Startup Profile"]
A1111_HTML = ["Startup profile"]

# Forge Neo only: modelHelp.js link title and the ControlNet preview close
# link title.
FORGE_TITLES = ["Where to get the modules?", "Close Preview"]

# Forge Neo before 06/11/2026 only: the first choice of the checkpoint
# metadata editor's "Preferred VAE / Text encoder(s)" dropdown. Newer
# Forge Neo no longer shows it, so it is not looked for in the sources.
FORGE_CHOICES = ["Built in"]

# Forge Neo only: the Refiner "Switch at" slider info (one or the other,
# depending on the refiner_use_steps setting).
FORGE_REFINER_INFO = ["(in sigmas)", "(in steps)"]

# Image Browser "Sort by" choices (scripts/image_browser.py). The other
# choices are technical words kept in English in every locale.
IMAGE_BROWSER_SORT_KEPT_ENGLISH = {"aesthetic_score", "cfg scale", "seed", "sampler"}
IMAGE_BROWSER_SORT = ["path name", "date", "random", "steps", "size", "model", "model hash", "ranking"]
IMAGE_BROWSER_SCRIPT = os.path.join("extensions", "stable-diffusion-webui-images-browser", "scripts", "image_browser.py")
# Its fixed texts built from constants or kept in variables: the first setting
# of its page (the tab names are typed in that box, in English), the "Debug
# level" choices, the empty entry of "Sub directories" and the messages drawn
# in a gr.HTML. The messages of its text boxes (value) are out of reach.
IMAGE_BROWSER_TABS = ["txt2img", "img2img", "txt2img-grids", "img2img-grids", "Extras", "Favorites", "Others", "All", "Maintenance"]
IMAGE_BROWSER_ACTIVE_TABS = ("List of active tabs (separated by commas). Available options are txt2img, img2img, "
                             "txt2img-grids, img2img-grids, Extras, Favorites, Others, All, Maintenance. "
                             "Custom folders are also supported by specifying their path.")
IMAGE_BROWSER_DEBUG_LEVELS = ["0 - none", "1 - warning log", "2 - debug log", "3 - javascript log", "4 - capture logs to file"]
IMAGE_BROWSER_MESSAGES = [
    "Images directory is empty",
    "The directory does not exist",
    "The format of the directory is incorrect",
    "Error occurred during save operation",
    "Image not found (may have been already moved)",
]
IMAGE_BROWSER_FIXED = [IMAGE_BROWSER_ACTIVE_TABS, *IMAGE_BROWSER_DEBUG_LEVELS, "Nothing selected", *IMAGE_BROWSER_MESSAGES]

# Older spellings that AUTOMATIC1111 1.10.1 still shows: they must stay.
A1111_STILL_USED = [
    "Just resize", "Crop and resize", "Resize and fill", "Just resize (latent upscale)",
    "Append png info to prompts", "Primary model (A)", "Secondary model (B)", "Tertiary model (C)",
    "No interpolation", "Weighted sum", "Add difference", "Save metadata",
    "Sampling Method", "Batch Count", "User Interface",
]

# Save / Save-zip tooltips are f-strings ending in opts.outdir_save, whose
# default is a relative path: output/images on Forge Neo, log/images on
# AUTOMATIC1111, with the separator of the OS.
SAVE_TOOLTIP_TEMPLATES = [
    "Save the image to a dedicated directory ({}).",
    "Save zip archive with images to a dedicated directory ({})",
]
SAVE_DIRS = {"forge": ("output/images", "output\\images"), "a1111": ("log/images", "log\\images")}
SAVE_TOOLTIPS = [t.format(d) for t in SAVE_TOOLTIP_TEMPLATES for dirs in SAVE_DIRS.values() for d in dirs]

# X/Y/Z plot axis types (scripts/xyz_grid.py AxisOption labels) that are
# technical names and stay English in every locale, so they have no key.
XYZ_AXIS_KEPT_ENGLISH = {"Prompt S/R", "Shift", "Sigma Churn",
                         # Forge Neo axes added on 04-05/11/2026.
                         "Prompt S/R (LoRA)", "Text Encoder"}

# X/Y/Z plot axis types added as keys (both hosts; "Initial noise
# multiplier" and "Cond. Image Mask Weight" are img2img-only axes).
XYZ_AXIS_LABELS = [
    "Nothing", "Steps", "Size", "Prompt order", "Var. seed", "Var. strength", "Denoising", "Checkpoint name",
    "Face restore", "Hires sampler", "Hires upscaler", "Initial noise multiplier", "Refiner checkpoint",
    "Refiner switch at", "RNG source", "Sigma min", "Sigma max", "Beta schedule alpha", "Beta schedule beta",
    "Cond. Image Mask Weight", "UniPC Order", "Token merging ratio high-res",
]

# Axis types added by AUTOMATIC1111's builtin Hypertile extension
# (extensions-builtin/hypertile, on_before_ui).
HYPERTILE_XYZ_AXIS_LABELS = [
    "[Hypertile] Unet First pass Enabled", "[Hypertile] Unet Second pass Enabled", "[Hypertile] Unet Max Depth",
    "[Hypertile] Unet Max Tile Size", "[Hypertile] Unet Swap Size", "[Hypertile] VAE Enabled",
    "[Hypertile] VAE Max Depth", "[Hypertile] VAE Max Tile Size", "[Hypertile] VAE Swap Size",
]

# Axis types added by ADetailer Ultimate plus.8 (make_axis_on_xyz_grid).
ADETAILER_XYZ_AXIS_LABELS = [
    "[ADetailer] ADetailer model 1st", "[ADetailer] ADetailer prompt 1st", "[ADetailer] ADetailer negative prompt 1st",
    "[ADetailer] Prompt S/R (AD 1st)", "[ADetailer] Prompt S/R (AD 1st and main prompt)",
    "[ADetailer] Mask erosion / dilation 1st", "[ADetailer] Inpaint denoising strength 1st", "[ADetailer] CFG scale 1st",
    "[ADetailer] Inpaint only masked 1st", "[ADetailer] Inpaint only masked padding 1st",
    "[ADetailer] ADetailer sampler 1st", "[ADetailer] ADetailer scheduler 1st", "[ADetailer] noise multiplier 1st",
    "[ADetailer] ControlNet model 1st",
]

# ADetailer Ultimate v26.2.0+plus.9.beta.1 (beta only, this branch ships as a
# -beta pre-release). A settings option with its hint as drawn "(hint)", the
# "[ADetailer] Enable" axis and the per-tab axes: ADetailer adds them for
# every tab up to "Max tabs" (at most 15), "[ADetailer] {name} {ordinal}",
# the 1st tab only for the fields it had no axis for in plus.8.
ADETAILER_PLUS9_BETA_SETTINGS = [
    "Save inpaint masks",
    "(Saves the black and white mask each region is inpainted with, after every mask setting. "
    "Files use suffix '-ad-mask-N-K' (tab N, K-th region inpainted))",
]
ADETAILER_PLUS9_PER_TAB_AXES = [
    "ADetailer model", "ADetailer prompt", "ADetailer negative prompt", "Detection confidence threshold",
    "Mask erosion / dilation", "Inpaint mask blur", "Inpaint denoising strength", "Inpaint only masked padding",
    "CFG scale", "Steps",
]
ADETAILER_PLUS9_FIRST_TAB_AXES = ["Detection confidence threshold", "Inpaint mask blur", "Steps"]
ADETAILER_MAX_TABS = 15


def _ordinal(n):
    # ADetailer's ordinal(): 1st, 2nd, 3rd, 4th ... 11th, 12th, 13th.
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return "%d%s" % (n, suffix)


ADETAILER_PLUS9_BETA_XYZ_AXIS_LABELS = ["[ADetailer] Enable"] + [
    "[ADetailer] %s %s" % (name, _ordinal(tab))
    for tab in range(1, ADETAILER_MAX_TABS + 1)
    for name in ADETAILER_PLUS9_PER_TAB_AXES
    if tab > 1 or name in ADETAILER_PLUS9_FIRST_TAB_AXES
]

# ADetailer Ultimate v26.2.0+plus.10 (the texts arrived in beta.2; beta.3 and the
# stable release add none a key can translate): the subject guide, the classes box for YOLOE, the
# "Masked content" option of each tab with its axis, "1 megapixel" and three
# settings with their hints as drawn "(hint)". Texts read only from the tags.
ADETAILER_PLUS10_BETA = [
    "Guide: several subjects, one LoRA each",
    "Pick a LoRA and a few words for each subject, then press the button. The guide fills the 1st tab (and the 2nd with the last choice of What to redraw): detector, one prompt part per subject, and the settings that keep the parts in order. The prompt those tabs had is replaced, and their Inpaint denoising strength is set to 0.6. The subjects are the biggest people in the picture, as many as People in the picture below says, counted from left to right: Subject 1 is the leftmost of them. This needs Settings → ADetailer → Sort bounding boxes by set to Position (left to right): the status under the button says when it is not. Leave a row empty to leave that subject as it is. The subjects are easier to recognise when the main prompt already describes them: colours, clothes, who is on the left and who on the right. Keep these LoRAs out of the main prompt. Everything can be edited afterwards.",
    "What to redraw",
    "Whole person redraws each person inside their outline, so body and clothes follow the LoRA too. Face only redraws the faces. The last choice redraws each person on the 1st tab and then their face on the 2nd.",
    "Whole person (outline)",
    "Face only",
    "Whole person, then face (2 tabs)",
    "People in the picture",
    "How many people the guide counts: the biggest ones, from left to right. Auto counts up to the last row filled. Set it when the picture has more people than rows filled: the rows then go to the leftmost of the people counted, not to the biggest ones.",
    "Subject 1 LoRA",
    "Subject 1 weight",
    "Subject 1 words",
    "Subject 2 LoRA",
    "Subject 2 weight",
    "Subject 2 words",
    "Subject 3 LoRA",
    "Subject 3 weight",
    "Subject 3 words",
    "Subject 4 LoRA",
    "Subject 4 weight",
    "Subject 4 words",
    "✨ Fill the tabs",
    "⚠️ Pick what to redraw first.",
    "⚠️ Pick a LoRA or type some words for at least one subject.",
    "⚠️ This choice needs 2 tabs and the panel has 1: raise Settings, ADetailer, Max tabs to 2 or more and reload the UI, or pick another choice. Nothing was changed.",
    "Detector",
    "ADetailer detector CLASSES (YOLO-World / YOLOE)",
    "Comma separated class names to detect, ex: 'person,cat'. Empty: YOLO-World looks for its 80 COCO classes, YOLOE for the classes saved in the model.",
    "YOLO-World and YOLOE only: the names to look for, separated by commas, for example person, hand. Left empty, YOLO-World looks for its 80 default classes and YOLOE for the classes saved in the model.",
    "What fills the region before it is redrawn. Original keeps it as it is (the usual choice). Latent noise and latent nothing redraw it from scratch and need a denoising strength of about 0.8 or more.",
    "[ADetailer] Masked content 1st",
    "Run ADetailer on an image uses the prompt saved in the image",
    "(For every picture of 'Run ADetailer on an image', also in a folder batch, the main prompt and negative prompt become the ones the WebUI saved in that picture, so an empty tab prompt or [PROMPT] reuses them as in a normal generation. Only the two prompts are taken, not the seed, sampler or size. A picture without saved parameters, or pasted from the clipboard, keeps an empty main prompt. Off = the main prompt is always empty)",
    "Run ADetailer on an image and Skip img2img keep the transparency of the picture",
    "(For a picture with transparent parts, such as a character on an empty background, also in a folder batch, the result gets the picture's transparency back. The same in the img2img tab with ADetailer's Skip img2img ticked, also in its Batch tab; on Forge Neo, a Batch tab file whose sides are not multiples of the WebUI's Resolution Step setting (64 by default) is resized by the WebUI first and comes out without its transparency. ADetailer still works on the picture with its transparent parts filled with the img2img background color. The saved file keeps the transparency only in a file format that has it, such as PNG: a JPEG has none, and AUTOMATIC1111 also saves WebP without it. Off = the transparent parts stay filled)",
    "With hires fix, detail with the hires checkpoint",
    "(When txt2img uses hires fix with a 'Hires checkpoint' other than 'Use same checkpoint', the tabs without their own checkpoint detail the upscaled picture with that hires checkpoint instead of the main one. On Forge and Forge Neo its hires VAE / text encoder choices come with it, and a tab's own VAE or text encoder still replaces them. Tabs with their own checkpoint keep it. No effect without hires fix, in img2img and in 'Run ADetailer on an image'. Off = the main checkpoint, as before)",
    "(Strict is for SDXL only, and matches exactly to trained SDXL resolutions. Free works with any model, but will use potentially unsupported dimensions. 1 megapixel works with any model: about 1024x1024 pixels with the shape of the box (from 1:4 to 4:1), sides in multiples of 64, made for SDXL, Flux and newer models; with SD1.5 models it takes about four times the time and video memory.)",
    "1 megapixel (SDXL, Flux and newer)",
]
# plus.9 spellings of the texts plus.10 rewrote: kept for the stable plus.9.
ADETAILER_PLUS9_REWORDED_IN_PLUS10 = [
    "ADetailer detector CLASSES (YOLO-World)",
    "Comma separated class names to detect, ex: 'person,cat'. default: COCO 80 classes",
    "YOLO-World only: the names to look for, separated by commas, for example person, hand. Left empty, it looks for its 80 default classes.",
    "(Strict is for SDXL only, and matches exactly to trained SDXL resolutions. Free works with any model, but will use potentially unsupported dimensions.)",
]
# The fixed status lines of plus.10: the detection preview, "Run ADetailer on an
# image", the presets and Reset. With a count, a name or a note added they are
# built on the spot and stay in English.
ADETAILER_STATUS = [
    "⚠️ Drop an image into the Input box first.",
    "⚠️ Pick a detector model first.",
    "ℹ️ No detections.",
    "⚠️ No tab has a detector model selected.",
    "ℹ️ No images found in that folder.",
    "⚠️ Enter a preset name first.",
    "⚠️ Pick a preset first.",
    "⚠️ Enter the new name in the 'Preset name to save' box first.",
    "🆕 All tabs reset to defaults.",
    "🆕 Tab reset to defaults.",
    "ℹ️ Cancelled — image unchanged.",
    "⚠️ ADetailer run failed: NaN error while inpainting.",
    "ℹ️ Detections found, but the detection numbers, mask filters or [SKIP] left none to inpaint — image unchanged.",
    "ℹ️ Nothing detected — image unchanged.",
    # Alone when the WebUI does not write the parameters in the images.
    "✅ ADetailer pass complete.",
]
# The fixed lines of a preset import, written "_..._" in the source: Markdown
# draws them in italics, so the page text and the key have no underscores.
ADETAILER_ITALIC_STATUS = [
    "no presets imported (file empty, invalid, or all names skipped).",
    "no file received.",
]
# Left out on purpose: "Auto" is a word of the whole page (see the PR #1 test of
# generic words), the placeholder is prompt words typed in English, and the
# "ℹ️ The 2nd tab counts on its own" notes come out joined to lines made on the
# spot, so a key would leave a status half translated.
ADETAILER_PLUS10_NOT_KEYS = ["Auto", "woman, red hair, green dress"]

# The installed ADetailer of the host, checked when it is a plus.9 checkout.
ADETAILER_DIR = os.path.join(HOST_ROOT, "extensions", "adetailer") if HOST_ROOT else ""


def _adetailer_version(root):
    path = os.path.join(root, "adetailer", "__version__.py") if root else ""
    if not path or not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as f:
        found = re.search(r"__version__\s*=\s*[\"']([^\"']+)", f.read())
    return found.group(1) if found else ""


def _adetailer_plus(root):
    # The NN of "+plus.NN" in the installed ADetailer Ultimate version, 0 if none.
    found = re.search(r"\+plus\.(\d+)", _adetailer_version(root))
    return int(found.group(1)) if found else 0

# Keys whose translation may equal the English text: technical vocabulary,
# or words spelled the same in some languages.
SAME_AS_ENGLISH = {"Latent Upscale", "Meta", "Detector", "📖 Guide", "Horizontal", "Vertical", "Linear", "Modules", "Name", "Notes", "Training",
                   "(in MB)", "(in ms)", "(EXPERIMENTAL)", "Rectangle", "Oval", "Styles", "Steps",
                   "Version", "Date", "Action", "Branch", "Commit", "Local", "Remote", "Zoom", "Original",
                   "wiki", "Compact", "Preprocessor", "Variation", "Region", "[Region]", "Error", "Frames", "Upscale", "Model:",
                   "Hash:", "total",
                   # Preset Editor: the same word in French.
                   "Architecture",
                   # Spectrum Integrated: the same word in French.
                   "Mode",
                   # Copy image to: button, the lowercase twin of the "Inpaint sketch" tab.
                   "inpaint sketch"}

# The rest of the core UI of both hosts, from a full inventory of their
# sources: labels, choices, info texts, Gradio texts, popups and messages
# that no list above covers. "both" is shown by both hosts, "forge" and
# "a1111" by one host only.
with open(os.path.join(TESTS, "core_ui_strings.json"), encoding="utf-8") as _f:
    _CORE_UI = json.load(_f)
CORE_UI_BOTH = _CORE_UI["both"]
CORE_UI_FORGE = _CORE_UI["forge"]
CORE_UI_A1111 = _CORE_UI["a1111"]

# Tooltips (title attributes) nested in HTML that the hosts insert as one
# block (Forge canvas, Extra Networks cards, image viewer, profiler,
# Extensions table). localization.js does not walk into these titles; the
# extension's hints_i18n_patch.js translates them (tests/test_titles_js.py).
# "both" exists in both hosts, "forge" only in Forge Neo, "a1111" only in
# AUTOMATIC1111.
NESTED_TITLE_KEYS_BOTH = _CORE_UI["nested_titles"]["both"]
NESTED_TITLE_KEYS_FORGE = _CORE_UI["nested_titles"]["forge"]
NESTED_TITLE_KEYS_A1111 = _CORE_UI["nested_titles"]["a1111"]
NESTED_TITLE_KEYS = NESTED_TITLE_KEYS_BOTH + NESTED_TITLE_KEYS_FORGE + NESTED_TITLE_KEYS_A1111

# Core UI keys that the host builds at runtime from parts, so the source
# check looks for each part instead of the whole text.
A1111_EMPHASIS_HELP = next(k for k in CORE_UI_A1111 if k.startswith("(makes it possible to make model to pay"))
A1111_LEARNING_RATE_ERROR = next(k for k in CORE_UI_A1111 if k.startswith("Exception: Invalid learning rate schedule."))
RUNTIME_BUILT_PARTS = {
    "V1 - original v1": ['f"{self.name} - {self.label}"', 'name = "V1"', 'label = "original v1"'],
    "sdp - scaled dot product": ['f"{self.name} - {self.label}"', 'name = "sdp"', 'label = "scaled dot product"'],
    "sdp-no-mem - scaled dot product without memory efficient attention": [
        'f"{self.name} - {self.label}"', 'name = "sdp-no-mem"',
        'label = "scaled dot product without memory efficient attention"'],
    "Failed: Interpolation method (Add difference) requires a tertiary model.": [
        'f"Failed: Interpolation method ({interp_method}) requires a tertiary model."', '"Add difference"'],
    "Skews whether partially masked image regions should be more likely to preserve the original content or favor"
    " inpainted content.\nThis may need to be adjusted depending on the Schedule bias, CFG Scale, prompt and"
    " Denoising strength.": [
        "Skews whether partially masked image regions should be more likely to preserve the original content or"
        " favor inpainted content.",
        "This may need to be adjusted depending on the {ui_labels.mask_blend_power}, CFG Scale, prompt and"
        " Denoising strength.",
        '"Schedule bias"'],
    # ControlNet unit tabs: one per unit, up to the slider maximum (5).
    **{"ControlNet Unit %d" % n: ['gr.Tab(label=f"ControlNet Unit {i + 1}"', '"Number of ControlNet Units"',
                                  '{"minimum": 1, "maximum": 5, "step": 1}'] for n in range(1, 6)},
    # active_units.js appends "[<Control Type value>]" to the unit tab.
    "[Region]": ["span.innerHTML = `[${controlType}]`", '+ ["Region"]'],
    # A1111's Emphasis mode help line, built from the emphasis classes.
    A1111_EMPHASIS_HELP: [
        "makes it possible to make model to pay (more:1.1) or (less:0.9) attention to text when you use the syntax in"
        ' prompt; " + sd_emphasis.get_options_descriptions()',
        '", ".join(f"{x.name}: {x.description}" for x in options)',
        'name = "None"\n    description = "disable the mechanism entirely and treat (:.1.1) as literal characters"',
        'name = "Ignore"\n    description = "treat all empasised words as if they have no emphasis"',
        'name = "Original"\n    description = "the original emphasis implementation"',
        'name = "No norm"\n    description = "same as original, but without normalization (seems to work better for SDXL)"',
        "options = [\n    EmphasisNone,\n    EmphasisIgnore,\n    EmphasisOriginal,\n    EmphasisOriginalNoNorm,\n]"],
    # Extensions > Available: the label follows the "Filter Type" radio.
    "Shown Tags": ['label=("Hidden" if m == "hide" else "Shown") + " Tags"'],
    # The only item of the Markdown list of A1111's img2img alternative test.
    "<code>CFG Scale</code> should be 2 or lower.": ["* `CFG Scale` should be 2 or lower."],
    # The red error box: call_queue.py writes the type of the error before the
    # message of the assert. The hosts do not use the same quotes.
    **{"AssertionError: " + message: [condition + ", ", message, "{type(e).__name__}: {e}"] for condition, message in (
        ("assert image", "image not selected"),
        ("assert input_dir", "input directory not selected"),
        ("assert url", "No URL specified"),
        ("assert not shared.cmd_opts.disable_extension_access", "Extension Access is Disabled because of Commandline Flags"),
        ("assert not shared.cmd_opts.disable_extension_access", "extension access disabled because of command line flags"),
        ("assert not shared.cmd_opts.hide_ui_dir_config", "Launched with --hide-ui-dir-config, batch img2img disabled"),
        ("assert not shared.cmd_opts.hide_ui_dir_config", "--hide-ui-dir-config option must be disabled"),
        ("assert not cmd_opts.freeze_settings", "changing settings is disabled"),
        ("assert not cmd_opts.freeze_settings", "saving settings is disabled"),
        ("assert image", 'Failed to "Resize by" because no input image is provided'),
        ("assert resize_mode < 4", '"Preserve Aspect Ratio" does not support "Resize by"'),
        ("assert not inpaint_full_res", '"Only masked" does not support "Resize by"'),
        ("assert len(gallery) > 0", "No image to upscale"),
        ("assert image", "Can't scale by because no image is selected"),
        ("assert isinstance(batch_size, int)", "Batch size must be integer"),
        ("assert batch_size > 0", "Batch size must be positive"),
        ("assert isinstance(create_image_every, int)", "Create image must be integer"),
        ("assert create_image_every >= 0", "Create image must be positive or 0"),
        ("assert os.path.isdir(data_root)", "Dataset directory doesn't exist"),
        ("assert data_root", "Dataset directory is empty"),
        ("assert self.length > 0", "No images have been found in the dataset."),
        ("assert isinstance(gradient_step, int)", "Gradient accumulation step must be integer"),
        ("assert gradient_step > 0", "Gradient accumulation step must be positive"),
        ("assert learn_rate", "Learning rate is empty or 0"),
        ("assert log_directory", "Log directory is empty"),
        ("assert steps", "Max steps is empty or 0"),
        ("assert steps > 0", "Max steps must be positive"),
        ("assert template_filename", "Prompt template file not selected"),
        ("assert isinstance(save_model_every, int)", "Save {name} must be integer"),
        ("assert save_model_every >= 0", "Save {name} must be positive or 0"),
        ("assert not shared.cmd_opts.lowvram", "Training models with lowvram is not possible"),
        ("assert not shared.cmd_opts.lowvram", "Training models with lowvram not possible"))},
    **{"AssertionError: %s not selected" % name: ['assert model_name, f"{name} not selected"', 'name="%s")' % name,
                                                  "{type(e).__name__}: {e}"] for name in ("embedding", "hypernetwork")},
    "Exception: interrupted": ['raise Exception("interrupted")', "{type(e).__name__}: {e}"],
    # A1111, asserts of the samplers and of the text encoder of SD2 and SDXL.
    "AssertionError: UniPC order must be < sampling steps": [
        'assert steps >= order, "UniPC order must be < sampling steps"', "{type(e).__name__}: {e}"],
    "AssertionError: Old emphasis implementation not supported for Open Clip": [
        "assert not opts.use_old_emphasis_implementation, 'Old emphasis implementation not supported for Open Clip'",
        "{type(e).__name__}: {e}"],
    "AssertionError: AND is not supported for InstructPix2Pix checkpoint (unless using Image CFG scale = 1.0)": [
        "assert not is_edit_model or all(len(conds) == 1 for conds in conds_list), "
        '"AND is not supported for InstructPix2Pix checkpoint (unless using Image CFG scale = 1.0)"',
        "{type(e).__name__}: {e}"],
    # Forge Neo writes the errors of a generation in modules_forge/main_thread.py.
    **{"AssertionError: You do not have %s state dict!" % name: [
        'len(state_dict) > 16, "You do not have %s state dict!"' % name, 'last_exception = f"{type(e).__name__}: {e}"']
       for name in ("CLIP", "Gemma2", "Qwen 2.5", "Qwen3", "Qwen3.5", "T5", "VAE")},
    **{"AssertionError: " + message: ['%s, "%s"' % (condition, message), 'last_exception = f"{type(e).__name__}: {e}"']
       for condition, message in (
           ("assert _scales[0] == _scales[1]", "Only uniform Scaling is supported"),
           ("assert pre_scale % 0.25 == 0", "Inpaint only supports Scale divisible by 0.25"))},
    **{"%s: %s" % (error, message): ['raise %s("%s")' % (error, message), 'last_exception = f"{type(e).__name__}: {e}"']
       for error, message in (("BufferError", "Failed to load model..."),
                              ("ModuleNotFoundError", "Failed to recognize model..."),
                              ("RuntimeError", "PiD does not support txt2img"),
                              ("SystemError", "Nunchaku T5XXL does not support CPU!"),
                              ("ValueError", "Failed to find available model..."))},
    # Checkpoint Merger: no type of the error here.
    **{"Error: Keys Mismatch between %s..." % names: ['raise SystemError("Keys Mismatch between %s...")' % names,
                                                      'f"Error: {e}"'] for names in ("A & B", "B & C")},
    **{"Error merging checkpoints: " + message: ['f"Error merging checkpoints: {e}"', 'raise RuntimeError("%s")' % message]
       for message in ("When merging %s model with a normal one, A must be the %s model." % (name, name)
                       for name in ("inpainting", "instruct-pix2pix"))},
    A1111_LEARNING_RATE_ERROR: ["raise Exception('%s')" % A1111_LEARNING_RATE_ERROR[len("Exception: "):],
                                "{type(e).__name__}: {e}"],
    # A1111: devices.py puts the message together from two or three sentences.
    **{key: ["raise NansException(message)", "{type(e).__name__}: {e}"] + [
        json.dumps(part) for part in re.split(r"(?= This could | Use --disable)", key[len("NansException: "):])]
       for key in CORE_UI_A1111 if key.startswith("NansException: ")},
}


def _is_forge(root):
    return os.path.isdir(os.path.join(root, "modules_forge"))


def _host_sources(root, subdirs):
    for sub in subdirs:
        for dirpath, dirnames, filenames in os.walk(os.path.join(root, sub)):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", "tests")]
            for name in filenames:
                if name.endswith((".py", ".js")):
                    yield os.path.join(dirpath, name)


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def _settings_hints(root):
    """Plain-text literals passed to OptionInfo(...).info() in the host."""
    found = set()
    for path in _host_sources(root, ("modules", "modules_forge", "scripts", "extensions-builtin")):
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(_read(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "info"
                    and isinstance(node.func.value, ast.Call) and node.args
                    and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)
                    and "<" not in node.args[0].value):
                found.add(node.args[0].value)
    return found


_JS_STRING = r"""(?:"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')"""


def _settings_labels(root):
    """Plain-text labels of the host's OptionInfo(...) settings (second argument or label=)."""
    found = set()
    for path in _host_sources(root, ("modules", "modules_forge", "scripts", "extensions-builtin")):
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(_read(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and _name(node.func) == "OptionInfo":
                label = _label_kwarg(node)
                if label is None and len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                    label = node.args[1].value
                if isinstance(label, str) and label.strip():
                    found.add(label.strip())
    return found


def _hints_js_tooltips(root):
    """Tooltip texts of the `titles` table in the host's javascript/hints.js.

    hints.js shows localization[titles[label]] || titles[label], so the
    English tooltip text itself must be a dictionary key.
    """
    src = _read(os.path.join(root, "javascript", "hints.js"))
    table = re.search(r"\btitles\s*=\s*\{(.*?)\n\};", src, re.S).group(1)
    entry = re.compile(r"^\s*%s\s*:\s*(%s)\s*,?\s*$" % (_JS_STRING, _JS_STRING), re.M)
    return [ast.literal_eval(m.group(1)) for m in entry.finditer(table)]


def _tooltip_kwargs(root):
    """Plain-text literals passed as tooltip= (drawn as the title attribute)."""
    found = set()
    for path in _host_sources(root, ("modules", "modules_forge", "scripts", "extensions-builtin")):
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(_read(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                for kw in node.keywords:
                    if kw.arg == "tooltip" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                        found.add(kw.value.value)
    return found


def _name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _label_kwarg(call):
    for kw in call.keywords:
        if kw.arg == "label" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
            return kw.value.value
    return None


def _refresh_tooltips(root):
    """Tooltips of the refresh buttons: ui_common.create_refresh_button draws
    f"{label}: refresh", label = the first refreshed component's label.

    Settings with refresh= get one too (ui_settings), labelled with the
    OptionInfo label; Language Diffusion relabels "Localization" to "Language".
    """
    labels = set()
    for path in _host_sources(root, ("modules", "modules_forge", "scripts", "extensions-builtin")):
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(_read(path))
        except SyntaxError:
            continue
        assigned = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                label = _label_kwarg(node.value)
                for target in node.targets:
                    if label is not None and _name(target):
                        assigned[_name(target)] = label
            if (isinstance(node, ast.Call) and _name(node.func) == "OptionInfo"
                    and any(kw.arg == "refresh" for kw in node.keywords)):
                label = _label_kwarg(node)
                if label is None and len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                    label = node.args[1].value
                if isinstance(label, str) and label:
                    labels.add("Language" if label == "Localization" else label)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and _name(node.func) == "create_refresh_button" and node.args:
                first = node.args[0]
                if isinstance(first, ast.List) and first.elts:
                    first = first.elts[0]
                if _name(first) in assigned:
                    labels.add(assigned[_name(first)])
    return {"%s: refresh" % label for label in labels}


def _save_tooltips(root):
    """The Save / Save-zip tooltip f-strings, drawn with the default outdir_save."""
    dirs = SAVE_DIRS["forge" if _is_forge(root) else "a1111"]
    tree = ast.parse(_read(os.path.join(root, "modules", "ui_common.py")))
    found = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        for kw in node.keywords:
            if kw.arg != "tooltip" or not isinstance(kw.value, ast.JoinedStr):
                continue
            values = kw.value.values
            fields = [v for v in values if isinstance(v, ast.FormattedValue)]
            if len(fields) != 1 or _name(fields[0].value) != "outdir_save":
                continue
            for d in dirs:
                found.add("".join(d if isinstance(v, ast.FormattedValue) else v.value for v in values))
    return found


def _settings_categories(root):
    """Labels of categories.register_category(id, label) in shared_options.py (Settings sidebar headers)."""
    tree = ast.parse(_read(os.path.join(root, "modules", "shared_options.py")))
    found = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and _name(node.func) == "register_category" and len(node.args) > 1
                and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str)):
            found.add(node.args[1].value)
    return found


def _axis_option_labels(path):
    tree = ast.parse(_read(path))
    found = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and _name(node.func) in ("AxisOption", "AxisOptionImg2Img", "AxisOptionTxt2Img")
                and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
            found.add(node.args[0].value)
    return found


def _xyz_axis_labels(root):
    """Labels of the X/Y/Z plot axis types (the X/Y/Z type dropdown choices):
    scripts/xyz_grid.py plus the axes builtin extensions append to it."""
    found = _axis_option_labels(os.path.join(root, "scripts", "xyz_grid.py"))
    for path in _host_sources(root, ("extensions-builtin",)):
        if path.endswith(".py") and "AxisOption" in _read(path):
            try:
                found |= _axis_option_labels(path)
            except SyntaxError:
                continue
    return found


def _choice_groups(root):
    """Literal choices lists of the host (choices=[...] or {"choices": (...)})."""
    groups = set()
    for path in _host_sources(root, ("modules", "modules_forge", "scripts", "extensions-builtin")):
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(_read(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            values = []
            if isinstance(node, ast.keyword) and node.arg == "choices":
                values = [node.value]
            elif isinstance(node, ast.Dict):
                values = [v for k, v in zip(node.keys, node.values) if isinstance(k, ast.Constant) and k.value == "choices"]
            for value in values:
                if isinstance(value, (ast.List, ast.Tuple)):
                    group = tuple(e.value for e in value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str))
                    if len(group) > 1:
                        groups.add(group)
    return groups


def _core_ui_blob(root):
    """Every .py / .js / .html file of the host UI plus the Gradio front-end
    bundles, as written and with HTML entities and indentation undone."""
    parts = []
    for sub in ("backend", "modules", "modules_forge", "scripts", "extensions-builtin", "javascript", "html"):
        for dirpath, dirnames, filenames in os.walk(os.path.join(root, sub)):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", "tests")]
            parts += [_read(os.path.join(dirpath, n)) for n in filenames if n.endswith((".py", ".js", ".html"))]
    parts += [_read(p) for p in _host_gradio_assets(root)]
    blob = "\n".join(parts)
    # Markdown help paragraphs are indented inside triple-quoted strings.
    return blob, html.unescape(blob), re.sub(r"\n[ \t]+", "\n", blob)


def _preset_editor_slider_labels(root):
    """Every text of the f"Show {_label} Slider" label in Forge's Preset Editor."""
    path = os.path.join(root, PRESET_EDITOR)
    if not os.path.isfile(path) or 'f"Show {_label} Slider"' not in _read(path):
        return set()
    return {"Show %s Slider" % n.value.value for n in ast.walk(ast.parse(_read(path)))
            if isinstance(n, ast.Assign) and [_name(t) for t in n.targets] == ["_label"]}


class HostStringKeyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.locales = {code: data for code, (_, data) in load_locales().items()}

    def assertTranslated(self, keys):
        for code, data in sorted(self.locales.items()):
            for key in keys:
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    value = data[key]
                    self.assertTrue(value.strip())
                    if key not in SAME_AS_ENGLISH:
                        self.assertNotEqual(value, key, "translate it or, if this language really spells it like "
                                                        "English, add the key to SAME_AS_ENGLISH in "
                                                        "tests/test_host_strings.py")
                    if key.startswith("(") and key.endswith(")"):
                        # Settings hints are drawn inside their parentheses.
                        self.assertIn(value[:1] + value[-1:], ("()", "（）"),
                                      "keep the help line inside its parentheses: " + value)

    def test_a_word_spelled_like_english_gets_a_hint(self):
        # A contributor's language may really spell a word like English: the
        # check still fails, but says where the exceptions are listed. A made-up
        # word, so that the list may get any real one.
        class NewLanguage(HostStringKeyTests):
            locales = {"xx_XX": {"xyzzy": "xyzzy", "Version": "Version", "Settings": "Impostazioni"}}

            def runTest(self):
                self.assertTranslated(["xyzzy", "Version", "Settings"])

        result = unittest.TestResult()
        NewLanguage().run(result)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1)
        # The last line is the message: the traceback above it quotes the code.
        message = result.failures[0][1].strip().splitlines()[-1]
        self.assertIn("'xyzzy' == 'xyzzy'", message)
        self.assertIn("SAME_AS_ENGLISH in tests/test_host_strings.py", message)

    def test_a_help_line_may_use_full_width_parentheses(self):
        # Chinese and Japanese write （…）: the page draws the value as it is.
        def failures(value):
            class NewLanguage(HostStringKeyTests):
                locales = {"xx_XX": {"(0 = no limit)": value}}

                def runTest(self):
                    self.assertTranslated(["(0 = no limit)"])

            result = unittest.TestResult()
            NewLanguage().run(result)
            self.assertEqual(result.errors, [])
            return [text.strip().splitlines()[-1] for _, text in result.failures]

        for value in ("（0 = 無限制）", "(0 = 無限制)"):
            with self.subTest(value=value):
                self.assertEqual(failures(value), [])
        for value in ("0 = 無限制", "（0 = 無限制", "0 = 無限制）", "（0 = 無限制)"):
            with self.subTest(value=value):
                (message,) = failures(value)
                self.assertIn("keep the help line inside its parentheses", message)

    def test_a1111_core_strings_are_keys(self):
        self.assertGreater(len(A1111_STRINGS), 300)
        self.assertEqual(len(A1111_STRINGS), len(set(A1111_STRINGS)))
        self.assertTranslated(A1111_STRINGS)

    def test_reload_and_restart_hints_are_keys(self):
        self.assertTranslated(RELOAD_HINTS)

    def test_adetailer_plus8_strings_are_keys(self):
        self.assertTranslated(ADETAILER_PLUS8)

    def test_adetailer_plus9_beta_strings_are_keys(self):
        labels = ADETAILER_PLUS9_BETA_XYZ_AXIS_LABELS
        self.assertEqual(len(ADETAILER_PLUS9_BETA_SETTINGS) + len(labels), 146)
        self.assertEqual(len(labels), len(set(labels)))
        self.assertFalse(set(labels) & set(ADETAILER_XYZ_AXIS_LABELS))
        self.assertIn("[ADetailer] Steps 15th", labels)
        self.assertIn("[ADetailer] CFG scale 11th", labels)
        self.assertTranslated(ADETAILER_PLUS9_BETA_SETTINGS + labels)
        for code, data in sorted(self.locales.items()):
            for label in labels:
                with self.subTest(locale=code, label=label):
                    # ADetailer tells its axes apart by this prefix.
                    self.assertTrue(data[label].startswith("[ADetailer] "), data[label])

    def test_adetailer_plus10_beta_strings_are_keys(self):
        self.assertEqual(len(ADETAILER_PLUS10_BETA), 39)
        self.assertEqual(len(ADETAILER_PLUS10_BETA), len(set(ADETAILER_PLUS10_BETA)))
        self.assertTranslated(ADETAILER_PLUS10_BETA + ADETAILER_PLUS9_REWORDED_IN_PLUS10)
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code):
                self.assertTrue(data["[ADetailer] Masked content 1st"].startswith("[ADetailer] "))
                # Emoji texts are matched by ADetailer's localize_emoji_buttons.js,
                # which keeps the emoji of the key in front of the translation.
                for key in ADETAILER_PLUS10_BETA:
                    if key[0] in "✨⚠":
                        self.assertEqual(data[key][:2], key[:2], key)
                # The guide's rows say the same thing four times.
                for field in ("LoRA", "weight", "words"):
                    first = data["Subject 1 %s" % field]
                    self.assertIn("1", first)
                    for n in (2, 3, 4):
                        self.assertEqual(data["Subject %d %s" % (n, field)], first.replace("1", str(n)))
                for key in ADETAILER_PLUS10_NOT_KEYS:
                    self.assertNotIn(key, data)
                self.assertFalse([k for k in data if k.startswith("ℹ️ The 2nd tab counts on its own")])

    def test_adetailer_fixed_status_lines_are_keys(self):
        self.assertEqual(len(ADETAILER_STATUS), len(set(ADETAILER_STATUS)))
        self.assertTranslated(ADETAILER_STATUS)
        for code, data in sorted(self.locales.items()):
            for key in ADETAILER_STATUS:
                with self.subTest(locale=code, key=key):
                    self.assertEqual(data.get(key, "").split(" ")[0], key.split(" ")[0])
            with self.subTest(locale=code, key="names shown in the panel"):
                name = re.split(r" ?[(]", data["Preset name to save (letters, digits, basic punctuation)"])[0]
                self.assertIn(name, data.get(ADETAILER_STATUS[7], ""))
                self.assertIn(data["Input"].lower(), data.get(ADETAILER_STATUS[0], "").lower())
                self.assertIn("NaN", data.get(ADETAILER_STATUS[11], ""))
                self.assertIn("[SKIP]", data.get(ADETAILER_STATUS[12], ""))
                for i in (11, 12):
                    self.assertIn("inpaint", data.get(ADETAILER_STATUS[i], "").lower())
            # No key for the pieces of the lines built on the spot.
            for piece in ("ℹ️ No detections across tabs —", "⚠️ ADetailer run failed:", "⚠️ ADetailer did not run."):
                with self.subTest(locale=code, piece=piece):
                    self.assertNotIn(piece, data)

    def test_a_new_language_may_join_the_input_box_name_to_its_word(self):
        # Dutch makes one lowercase word of "Input box".
        def failures(line):
            class NewLanguage(HostStringKeyTests):
                locales = {"xx_XX": dict(self.locales["it_IT"], **{"Input": "Invoer", ADETAILER_STATUS[0]: line})}

            result = unittest.TestResult()
            NewLanguage("test_adetailer_fixed_status_lines_are_keys").run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        self.assertEqual(failures("⚠️ Sleep eerst een afbeelding naar het invoervak."), 0)
        self.assertEqual(failures("⚠️ Sleep eerst een afbeelding naar het vak 'Invoer'."), 0)
        # Another name is still caught.
        self.assertEqual(failures("⚠️ Sleep eerst een afbeelding naar het bronvak."), 1)

    def test_adetailer_italic_status_lines_are_keys(self):
        self.assertTranslated(ADETAILER_ITALIC_STATUS)
        for code, data in sorted(self.locales.items()):
            # The preset is called like in the other status lines of the panel
            # (a language that is not listed here is free to choose its word).
            word = {"es_ES": "preajuste", "fr_FR": "préréglage", "zh_CN": "预设", "ja_JP": "プリセット",
                    "ko_KR": "프리셋", "ru_RU": "пресет", "it_IT": "preset", "de_DE": "preset",
                    "pt_BR": "preset", "pl_PL": "preset"}.get(code)
            if word:
                with self.subTest(locale=code):
                    self.assertIn(word, data["⚠️ Pick a preset first."].lower())
                    self.assertIn(word, data.get(ADETAILER_ITALIC_STATUS[0], "").lower())
            for key in ADETAILER_ITALIC_STATUS:
                with self.subTest(locale=code, key=key):
                    self.assertNotIn("_", data.get(key, "_"))
                    self.assertNotIn("_%s_" % key, data)

    def test_a_new_language_may_call_the_preset_its_own_way(self):
        # A contributor's language is in no table here: its word for "preset"
        # is not checked, the known languages still are.
        def failures(**extra):
            class OtherLocales(HostStringKeyTests):
                locales = dict(self.locales, **extra)

            result = unittest.TestResult()
            OtherLocales("test_adetailer_italic_status_lines_are_keys").run(result)
            self.assertEqual(result.errors, [])
            return result.failures

        spanish = self.locales["es_ES"]
        self.assertEqual(failures(xx_XX=spanish), [])
        for code in ("de_DE", "es_ES", "it_IT", "pl_PL", "pt_BR"):
            other = self.locales["it_IT"] if code == "es_ES" else spanish
            with self.subTest(locale=code):
                self.assertEqual(len(failures(**{code: other})), 1)

    @unittest.skipUnless(_adetailer_plus(ADETAILER_DIR) >= 10,
                         "no ADetailer Ultimate plus.10 checkout in the host: its status lines not checked against it")
    def test_installed_adetailer_status_lines_are_listed(self):
        constants = set()
        for rel in (("aaaaaa", "ui.py"), ("scripts", "!adetailer.py")):
            tree = ast.parse(_read(os.path.join(ADETAILER_DIR, *rel)))
            constants |= {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        for key in ADETAILER_STATUS + ["_%s_" % key for key in ADETAILER_ITALIC_STATUS]:
            with self.subTest(key=key):
                self.assertIn(key, constants)

    @unittest.skipUnless(_adetailer_plus(ADETAILER_DIR) >= 10,
                         "no ADetailer Ultimate plus.10 checkout in the host: plus.10 strings not checked against it")
    def test_installed_adetailer_plus10_beta_strings_are_listed(self):
        constants, sources = set(), ""
        for rel in ("aaaaaa/ui.py", "adetailer/subject_guide.py", "adetailer/args.py", "scripts/!adetailer.py"):
            source = _read(os.path.join(ADETAILER_DIR, *rel.split("/")))
            sources += source
            for n in ast.walk(ast.parse(source)):
                if isinstance(n, ast.Constant) and isinstance(n.value, str):
                    constants.add(n.value)
        tooltips = _read(os.path.join(ADETAILER_DIR, "javascript", "option-tooltips.js"))
        self.assertIn('_WARN = chr(0x26A0) + chr(0xFE0F) + " "', sources)  # "⚠️ "
        self.assertIn("GUIDE_SUBJECTS = 4", sources)
        for key in ADETAILER_PLUS10_BETA:
            with self.subTest(key=key):
                subject = re.match(r"Subject \d (\w+)$", key)
                if subject:
                    self.assertIn('label=f"Subject {i} %s"' % subject.group(1), sources)
                    continue
                shown = {key, key[1:-1] if key.startswith("(") else key,
                         key[len("⚠️ "):] if key.startswith("⚠️ ") else key}
                self.assertTrue(shown & constants or json.dumps(key, ensure_ascii=False) in tooltips, key)

    @unittest.skipUnless(_adetailer_plus(ADETAILER_DIR) >= 9,
                         "no ADetailer Ultimate plus.9 checkout in the host: beta strings not checked against it")
    def test_installed_adetailer_plus9_beta_strings_are_listed(self):
        source = _read(os.path.join(ADETAILER_DIR, "scripts", "!adetailer.py"))
        tree = ast.parse(source)
        constants = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        # The settings label and its .info() hint, drawn as "(hint)".
        self.assertIn(ADETAILER_PLUS9_BETA_SETTINGS[0], constants)
        self.assertIn(ADETAILER_PLUS9_BETA_SETTINGS[1][1:-1], constants)
        # make_axis_on_xyz_grid: literal AxisOption labels plus the per_tab table.
        literal = {n.args[0].value for n in ast.walk(tree)
                   if isinstance(n, ast.Call) and _name(n.func) == "AxisOption"
                   and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)}
        per_tab, first_tab = [], set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                if node.targets[0].id == "per_tab":
                    per_tab = [(e.elts[0].value, e.elts[2].value) for e in node.value.elts]
                elif node.targets[0].id == "first_tab":
                    first_tab = {e.value for e in node.value.elts}
        self.assertEqual([name for name, _ in per_tab], ADETAILER_PLUS9_PER_TAB_AXES)
        self.assertEqual(sorted(name for name, field in per_tab if field in first_tab),
                         sorted(ADETAILER_PLUS9_FIRST_TAB_AXES))
        self.assertIn('min(max(int(opts.data.get("ad_max_models", 4)), 1), %d)' % ADETAILER_MAX_TABS, source)
        # plus.10 adds the "Masked content" axis of the 1st tab.
        extra = {"[ADetailer] Masked content 1st"} if _adetailer_plus(ADETAILER_DIR) >= 10 else set()
        self.assertEqual(literal - set(ADETAILER_XYZ_AXIS_LABELS), {"[ADetailer] Enable"} | extra)
        self.assertLessEqual(set(ADETAILER_XYZ_AXIS_LABELS), literal)

    @unittest.skipUnless(_adetailer_plus(ADETAILER_DIR) >= 9,
                         "no ADetailer Ultimate plus.9 checkout in the host: its tooltips not checked")
    def test_installed_adetailer_tooltips_are_keys(self):
        # button-tooltips.js and option-tooltips.js set each text as a title:
        # every value of their TOOLTIPS map must be a key (plus.9.beta.3 added
        # the one of the detector menu's refresh button).
        tooltips = []
        for name in ("button-tooltips.js", "option-tooltips.js"):
            source = _read(os.path.join(ADETAILER_DIR, "javascript", name))
            block = source[source.index("const TOOLTIPS = {"):]
            block = block[:block.index("\n    };")]
            for literal in re.findall(r':\s*"((?:[^"\\]|\\.)*)"\s*,', block):
                tooltips.append(json.loads('"%s"' % literal.replace("\\'", "'")))
        # 12 button tooltips and 58 option tooltips in plus.9.beta.3.
        self.assertGreaterEqual(len(tooltips), 70)
        self.assertTranslated(sorted(set(tooltips)))

    def test_forge_resize_mode_strings_are_keys(self):
        self.assertTranslated(FORGE_RESIZE_MODE)

    def test_forge_checkpoint_merger_strings_are_keys(self):
        self.assertTranslated(FORGE_MERGER)

    def test_forge_strings_added_since_may_are_keys(self):
        self.assertEqual(len(FORGE_SINCE_MAY), len(set(FORGE_SINCE_MAY)))
        self.assertTranslated(FORGE_SINCE_MAY)

    def test_forge_strings_added_since_october_are_keys(self):
        self.assertEqual(len(FORGE_SINCE_OCTOBER), 49)
        self.assertEqual(len(FORGE_SINCE_OCTOBER), len(set(FORGE_SINCE_OCTOBER)))
        self.assertTranslated(FORGE_SINCE_OCTOBER)
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code):
                # The prefix is kept, as in "[Moss-Image] Reference Method".
                self.assertTrue(data.get("[Moss-Image] Enable Skip Layer Guidance", "").startswith("[Moss-Image] "))
                # JSON field names stay English: the item rows show them as
                # radio labels and placeholders next to each other.
                for word in ("object", "character", "text", "caption", "MP", "AR"):
                    self.assertNotIn(word, data)

    def test_json_builder_guide_is_translated_line_by_line(self):
        self.assertTranslated([JSON_BUILDER_GUIDE])
        for code, data in sorted(self.locales.items()):
            lines = data.get(JSON_BUILDER_GUIDE, "").split("\n")
            with self.subTest(locale=code):
                self.assertEqual(len(lines), 5)
                self.assertTrue(all(line == line.strip() and line for line in lines))
                # The names in quotes are the buttons and the field of the page.
                quoted = re.findall(r'"([^"]*)"', "\n".join(lines))
                self.assertEqual(quoted, [data[k] for k in ("Send to Prompt", "Load from Prompt", "Save JSON",
                                                            "Load JSON", "Extra")])
                # The choices of the radio stay English on the page.
                self.assertIn("object / character / text", lines[0])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, JSON_BUILDER_JS)),
                         "LD_HOST_ROOT not set or no JSON Builder in this WebUI: check skipped")
    def test_host_json_builder_guide_is_listed(self):
        found = re.search(r"const TUTORIAL = `([^`]*)`", _read(os.path.join(HOST_ROOT, JSON_BUILDER_JS)))
        self.assertIsNotNone(found)
        self.assertEqual(found.group(1).strip(), JSON_BUILDER_GUIDE)

    def test_forge_strings_added_since_december_are_keys(self):
        self.assertEqual(len(FORGE_SINCE_DECEMBER), len(set(FORGE_SINCE_DECEMBER)))
        self.assertTranslated(FORGE_SINCE_DECEMBER)
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code):
                # The same words in French only, among the languages shipped today.
                if code in UNDECLINED_NAMES:
                    self.assertEqual(data["Architecture"] == "Architecture", code == "fr_FR")
                    self.assertEqual(data["Mode"] == "Mode", code == "fr_FR")
                # One radio: "Off" already means closed in some languages.
                self.assertEqual(len({data[k] for k in ("Off", "Closed", "Opened")}), 3,
                                 'use three different words for "Off", "Closed" and "Opened": they are the choices '
                                 "of one setting")

    def test_a_new_language_may_spell_architecture_like_english(self):
        # Canadian French, say: SAME_AS_ENGLISH allows the word, and the check
        # on the languages shipped today does not look at the others.
        def failures(code, value):
            class OtherLocales(HostStringKeyTests):
                locales = {code: dict(self.locales["it_IT" if code == "xx_XX" else code], Architecture=value)}

            result = unittest.TestResult()
            OtherLocales("test_forge_strings_added_since_december_are_keys").run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        self.assertEqual(failures("xx_XX", "Architecture"), 0)
        self.assertEqual(failures("xx_XX", "Architettura"), 0)
        self.assertEqual(failures("it_IT", "Architecture"), 1)
        self.assertEqual(failures("fr_FR", "Structure"), 1)

    def test_one_word_for_off_and_closed_gets_the_reason(self):
        # The natural choice in Turkish or Hindi: "2 != 3" alone does not say
        # what is wrong.
        code, data = sorted(self.locales.items())[0]
        for key, other in (("Closed", "Off"), ("Opened", "Off"), ("Opened", "Closed")):
            class EditedLocale(HostStringKeyTests):
                locales = {code: dict(data, **{key: data[other]})}

            result = unittest.TestResult()
            EditedLocale("test_forge_strings_added_since_december_are_keys").run(result)
            with self.subTest(key=key, other=other):
                self.assertEqual(result.errors, [])
                self.assertEqual(len(result.failures), 1)
                self.assertIn('three different words for "Off", "Closed" and "Opened"',
                              result.failures[0][1].strip().splitlines()[-1])

    def test_preset_editor_relabelled_checkbox_stays_translated(self):
        self.assertTranslated(["Display Shift Slider"] + PRESET_EDITOR_SLIDER_LABELS)
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code):
                self.assertEqual(data["Show Shift Slider"], data["Display Shift Slider"])
                self.assertEqual(data["Show Distilled CFG Slider"],
                                 data["Show Shift Slider"].replace("Shift", "Distilled CFG"))

    @unittest.skipUnless(HOST_ROOT and _preset_editor_slider_labels(HOST_ROOT),
                         "no Preset Editor in LD_HOST_ROOT: its slider label not checked")
    def test_host_preset_editor_slider_labels_are_listed(self):
        self.assertEqual(_preset_editor_slider_labels(HOST_ROOT), set(PRESET_EDITOR_SLIDER_LABELS))

    def test_tab_names_read_back_by_a1111_stay_english(self):
        hint = "keep it exactly as in English: A1111 reads the names of the img2img tabs back from the page"
        for code, data in sorted(self.locales.items()):
            for name in TAB_NAMES_READ_BACK:
                with self.subTest(locale=code, tab=name):
                    self.assertEqual(data.get(name, name), name, hint)
            with self.subTest(locale=code, tab="named by Forge's brush color setting"):
                self.assertIn("Inpaint Sketch", data["Initial Brush Color for Inpaint Sketch"])
            with self.subTest(locale=code, button="Copy image to: inpaint sketch"):
                # A1111's button that sends the picture to that tab.
                self.assertEqual(data["inpaint sketch"], "inpaint sketch",
                                 "keep it exactly as in English: it names the img2img tab")

    def test_a_translated_tab_name_gets_the_reason(self):
        code, data = sorted(self.locales.items())[0]

        class EditedLocale(HostStringKeyTests):
            locales = {code: dict(data, **{"Sketch": "Schets", "inpaint sketch": "inpaint schets"})}

            @classmethod
            def setUpClass(cls):
                pass

        result = unittest.TestResult()
        EditedLocale("test_tab_names_read_back_by_a1111_stay_english").run(result)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 2)
        for _, text in result.failures:
            self.assertIn("keep it exactly as in English", text.strip().splitlines()[-1])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, A1111_ZOOM_JS)),
                         "no canvas-zoom-and-pan in LD_HOST_ROOT: the tab names it reads not checked")
    def test_host_tab_names_read_back_are_listed(self):
        table = re.search(r"tabNameToElementId = \{(.*?)\};", _read(os.path.join(HOST_ROOT, A1111_ZOOM_JS)), re.S).group(1)
        self.assertEqual(set(re.findall(r'"([^"]+)":', table)), set(TAB_NAMES_READ_BACK))

    def test_canvas_hotkeys_tooltip_lines_are_keys(self):
        lines = ["- " + action for action in CANVAS_HOTKEY_ACTIONS]
        self.assertTranslated(lines + [m + " + wheel" for m in CANVAS_WHEEL_MODIFIERS])
        for code, data in sorted(self.locales.items()):
            # localization.js trims the node and writes the bare value back:
            # without the leading space the line reads "R- Reset zoom".
            for line in lines:
                with self.subTest(locale=code, line=line):
                    self.assertRegex(data.get(line, ""), r"^ - \S(.*\S)?$")
            for modifier in CANVAS_WHEEL_MODIFIERS:
                with self.subTest(locale=code, modifier=modifier):
                    self.assertTrue(data.get(modifier + " + wheel", "").startswith(modifier + " + "))
            # The same functions, as the Settings name them.
            for action in ("Zoom canvas", "Adjust brush size", "Overlap"):
                with self.subTest(locale=code, action=action):
                    self.assertEqual(data.get("- " + action), " - " + data[action])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, A1111_ZOOM_JS)),
                         "no canvas-zoom-and-pan in LD_HOST_ROOT: its hotkeys tooltip not checked")
    def test_host_canvas_hotkeys_tooltip_lines_are_listed(self):
        source = _read(os.path.join(HOST_ROOT, A1111_ZOOM_JS))
        self.assertIn("p.innerHTML = `<b>${hotkey.key}</b> - ${hotkey.action}`;", source)
        self.assertEqual(re.findall(r'\baction: "([^"]*)"', source), CANVAS_HOTKEY_ACTIONS)
        self.assertEqual(set(re.findall(r'\bkeySuffix: "([^"]*)"', source)), {" + wheel"})
        choices = re.findall(r'"canvas_hotkey_(?:zoom|adjust)".*?"choices": \[(.*?)\]',
                             _read(os.path.join(HOST_ROOT, A1111_HOTKEY_CONFIG)))
        self.assertEqual([re.findall(r'"(\w+)"', c) for c in choices], [CANVAS_WHEEL_MODIFIERS] * 2)

    def test_older_spellings_used_by_a1111_are_kept(self):
        self.assertTranslated(A1111_STILL_USED)

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, "modules", "options.py")),
                         "LD_HOST_ROOT not set: host settings hints not checked")
    def test_keyed_settings_hints_have_their_parenthesised_key(self):
        # modules/options.py draws .info("x") as <span class='info'>(x)</span>,
        # so a bare "x" key never matches the text node "(x)".
        hints = _settings_hints(HOST_ROOT)
        self.assertGreater(len(hints), 20)
        keyed = sorted(h for h in hints if h in self.locales["it_IT"])
        self.assertTranslated(["(%s)" % h for h in keyed])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, "modules", "options.py")),
                         "LD_HOST_ROOT not set: host settings hints not checked")
    def test_host_settings_hints_are_keys(self):
        # Every plain help line of this host, as drawn, so a line reworded
        # upstream cannot stay English unnoticed (those with markup are in
        # test_markup_js).
        hints = _settings_hints(HOST_ROOT)
        self.assertGreater(len(hints), 20)
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code):
                self.assertEqual(sorted(h for h in hints if "(%s)" % h not in data), [])

    @unittest.skipUnless(HOST_ROOT and os.path.isdir(os.path.join(HOST_ROOT, "modules")),
                         "LD_HOST_ROOT not set: host settings labels not checked")
    def test_host_settings_labels_are_keys(self):
        # Every Settings label of this host, so a label renamed upstream cannot
        # stay English unnoticed (technical names may keep the English value).
        labels = _settings_labels(HOST_ROOT)
        self.assertGreater(len(labels), 100)
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code):
                self.assertEqual(sorted(label for label in labels if label not in data), [])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, "javascript", "hints.js")),
                         "LD_HOST_ROOT not set: host hints.js not checked")
    def test_hints_js_tooltips_are_keys(self):
        tooltips = sorted(set(_hints_js_tooltips(HOST_ROOT)))
        self.assertGreater(len(tooltips), 20)
        self.assertTranslated(tooltips)

    @unittest.skipUnless(HOST_ROOT and os.path.isdir(os.path.join(HOST_ROOT, "modules")),
                         "LD_HOST_ROOT not set: host tooltips not checked")
    def test_tooltip_kwargs_are_keys(self):
        tooltips = sorted(t for t in _tooltip_kwargs(HOST_ROOT) if t.strip())
        self.assertGreater(len(tooltips), 20)
        self.assertTranslated(tooltips)

    def test_save_button_tooltips_are_keys(self):
        # Default outdir_save of both hosts, both path separators.
        self.assertEqual(len(set(SAVE_TOOLTIPS)), 8)
        self.assertTranslated(SAVE_TOOLTIPS)

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, "modules", "ui_common.py")),
                         "LD_HOST_ROOT not set: host save tooltips not checked")
    def test_host_save_button_tooltips_are_listed(self):
        tooltips = _save_tooltips(HOST_ROOT)
        self.assertEqual(len(tooltips), 4)
        self.assertLessEqual(tooltips, set(SAVE_TOOLTIPS))

    @unittest.skipUnless(HOST_ROOT and os.path.isdir(os.path.join(HOST_ROOT, "modules")),
                         "LD_HOST_ROOT not set: host refresh tooltips not checked")
    def test_refresh_button_tooltips_are_keys(self):
        # f"{label}: refresh" f-strings, invisible to test_tooltip_kwargs_are_keys.
        tooltips = sorted(_refresh_tooltips(HOST_ROOT))
        self.assertIn("Language: refresh", tooltips)
        self.assertIn("Styles: refresh", tooltips)
        self.assertGreater(len(tooltips), 5)
        self.assertTranslated(tooltips)

    def test_xyz_axis_labels_are_keys(self):
        labels = XYZ_AXIS_LABELS + HYPERTILE_XYZ_AXIS_LABELS + ADETAILER_XYZ_AXIS_LABELS
        self.assertEqual(len(labels), len(set(labels)))
        self.assertTranslated(labels)
        for code, data in sorted(self.locales.items()):
            for label in ADETAILER_XYZ_AXIS_LABELS:
                with self.subTest(locale=code, label=label):
                    # ADetailer tells its axes apart by this prefix.
                    self.assertTrue(data[label].startswith("[ADetailer] "), data[label])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, "scripts", "xyz_grid.py")),
                         "LD_HOST_ROOT not set: host X/Y/Z axis labels not checked")
    def test_host_xyz_axis_labels_have_keys(self):
        # The X/Y/Z type dropdown lists every axis label; type="index", so the
        # translated option text does not change the value.
        labels = _xyz_axis_labels(HOST_ROOT)
        self.assertGreater(len(labels), 40)
        for code, data in sorted(self.locales.items()):
            for label in sorted(labels - XYZ_AXIS_KEPT_ENGLISH):
                with self.subTest(locale=code, label=label):
                    self.assertIn(label, data)

    def test_both_hosts_menu_and_batch_strings_are_keys(self):
        self.assertEqual(len(BOTH_HOSTS_CORE), len(set(BOTH_HOSTS_CORE)))
        self.assertTranslated(BOTH_HOSTS_CORE)

    def test_a1111_choices_are_keys(self):
        self.assertTranslated(A1111_CHOICES)

    def test_gradio_upload_texts_are_keys(self):
        self.assertTranslated(GRADIO_UPLOAD_TEXTS)

    @unittest.skipUnless(HOST_ROOT and _host_gradio_assets(HOST_ROOT),
                         "LD_HOST_ROOT not set or no Gradio in its venv or in this Python: host Gradio upload texts not checked")
    def test_host_gradio_upload_texts_exist(self):
        bundles = [p for p in _host_gradio_assets(HOST_ROOT)
                   if os.path.basename(p).lower().startswith("index-")]
        blob = "\n".join(_read(p) for p in bundles)
        for text in GRADIO_UPLOAD_TEXTS:
            with self.subTest(text=text):
                self.assertIn('"%s"' % text, blob)

    def test_gradio_status_texts_are_keys(self):
        self.assertTranslated([text.strip() for text in GRADIO_STATUS_TEXTS])
        for code, data in self.locales.items():
            with self.subTest(locale=code):
                self.assertTrue(data["processing |"].endswith(" |"))

    @unittest.skipUnless(HOST_ROOT and _host_gradio_assets(HOST_ROOT),
                         "LD_HOST_ROOT not set or no Gradio in its venv or in this Python: host Gradio status texts not checked")
    def test_host_gradio_status_texts_exist(self):
        bundles = [p for p in _host_gradio_assets(HOST_ROOT)
                   if os.path.basename(p).lower().startswith("index-")]
        blob = "\n".join(_read(p) for p in bundles)
        for text in GRADIO_STATUS_TEXTS:
            with self.subTest(text=text):
                self.assertIn('"%s"' % text, blob)

    def test_gradio_4_uploading_text_is_a_key(self):
        self.assertTranslated([GRADIO4_UPLOADING_TEXT.strip()])
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code):
                self.assertNotIn("file", data)
                self.assertNotIn("files", data)

    @unittest.skipUnless(HOST_ROOT and _is_forge(HOST_ROOT) and _host_gradio_assets(HOST_ROOT),
                         "LD_HOST_ROOT is not a Forge Neo with Gradio: host Gradio 4 uploading text not checked")
    def test_host_gradio_4_uploading_text_exists(self):
        # Not in an index-*.js bundle: Gradio 4 has a separate Upload-*.js.
        self.assertTrue(any('"%s"' % GRADIO4_UPLOADING_TEXT in _read(p) for p in _host_gradio_assets(HOST_ROOT)))

    def test_gradio_assets_are_found_in_both_venv_layouts(self):
        # Windows: venv/Lib/site-packages; Linux and macOS: venv/lib/python3.x/site-packages.
        assets = ("site-packages", "gradio", "templates", "frontend", "assets")
        for layout in (("venv", "Lib"), ("venv", "lib", "python3.10"), ("venv", "lib", "python3.13")):
            with self.subTest(layout="/".join(layout)), tempfile.TemporaryDirectory() as tmp:
                root = os.path.join(tmp, "webui [neo]")
                folder = os.path.join(root, *(layout + assets))
                os.makedirs(folder)
                self.assertEqual(_gradio_assets(root), [])
                for name in ("index-x.js", "index-x.css"):
                    open(os.path.join(folder, name), "w").close()
                self.assertEqual([os.path.basename(p) for p in _gradio_assets(root)], ["index-x.js"])

    def test_gradio_of_the_running_python_serves_a_host_without_venv(self):
        # The one-click package, or VENV_DIR moved: the WebUI folder has no venv.
        assets = os.path.join("templates", "frontend", "assets")
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "webui")
            os.makedirs(os.path.join(root, "modules"))
            package = os.path.join(tmp, "python [3]", "site-packages", "gradio")
            os.makedirs(os.path.join(package, assets))
            for name, text in (("index-x.js", "Fallback text"), ("index-x.css", "")):
                with open(os.path.join(package, assets, name), "w", encoding="utf-8") as f:
                    f.write(text)
            spec = mock.Mock(origin=os.path.join(package, "__init__.py"))
            with mock.patch("importlib.util.find_spec", return_value=spec):
                self.assertEqual(_host_gradio_assets(root), [os.path.join(package, assets, "index-x.js")])
                self.assertIn("Fallback text", _core_ui_blob(root)[0])
            # No Gradio at all, a folder without __init__.py, a stub in sys.modules.
            for found in ({"return_value": None}, {"return_value": mock.Mock(origin=None)}, {"side_effect": ValueError}):
                with self.subTest(found=found), mock.patch("importlib.util.find_spec", **found):
                    self.assertEqual(_host_gradio_assets(root), [])
            # The Gradio of the host's own venv comes first.
            own = os.path.join(root, "venv", "Lib", "site-packages", "gradio", assets)
            os.makedirs(own)
            open(os.path.join(own, "index-own.js"), "w").close()
            with mock.patch("importlib.util.find_spec", return_value=spec):
                self.assertEqual([os.path.basename(p) for p in _host_gradio_assets(root)], ["index-own.js"])

    def test_host_checks_are_skipped_without_gradio(self):
        # None in sys.modules: this Python finds no Gradio, wherever it is installed.
        code = ("import sys, unittest; sys.modules['gradio'] = None; sys.path.insert(0, sys.argv.pop(1)); "
                "unittest.main(module=None)")
        names = ["test_core_ui_strings_exist_in_the_host_sources", "test_host_gradio_upload_texts_exist",
                 "test_host_gradio_status_texts_exist", "test_host_gradio_has_upload_texts_for_other_languages"]
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "modules"))
            env = dict(os.environ, LD_HOST_ROOT=root, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
            run = subprocess.run([sys.executable, "-c", code, TESTS]
                                 + ["test_host_strings.HostStringKeyTests." + name for name in names],
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 encoding="utf-8", errors="replace", timeout=120)
        self.assertEqual(run.stdout.strip().splitlines()[-1], "OK (skipped=4)", run.stdout[-2000:])

    def test_gradio_upload_comment_names_the_browser_language(self):
        # Gradio has its own upload texts for most of these languages and picks
        # them from the browser language, so the comment must not claim that
        # LD's keys cover every user.
        head = _read(os.path.abspath(__file__)).split("GRADIO_UPLOAD_TEXTS = [", 1)[0]
        comment = head.rsplit("\n\n", 1)[1]
        self.assertNotIn("ship no locale", comment)
        self.assertIn("browser language", comment)

    @unittest.skipUnless(HOST_ROOT and _host_gradio_assets(HOST_ROOT),
                         "LD_HOST_ROOT not set or no Gradio in its venv or in this Python: host Gradio upload locales not checked")
    def test_host_gradio_has_upload_texts_for_other_languages(self):
        # The fact behind the GRADIO_UPLOAD_TEXTS comment: Gradio ships its own
        # upload texts for several languages (German among them).
        bundles = [p for p in _host_gradio_assets(HOST_ROOT)
                   if os.path.basename(p).lower().startswith("index-")]
        drops = set(re.findall(r'drop_file:"([^"]*)"', "\n".join(_read(p) for p in bundles)))
        self.assertIn("Datei hier ablegen", drops)
        self.assertGreater(len(drops), 5)

    def test_emphasis_names_are_keys(self):
        self.assertTranslated(EMPHASIS_NAMES)

    def test_a1111_emphasis_help_names_the_translated_choices(self):
        # The line sits below the radio: same names, in the same order.
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code):
                self.assertIn(A1111_EMPHASIS_HELP, data)
                value = data[A1111_EMPHASIS_HELP]
                at = [value.find(data[name]) for name in EMPHASIS_NAMES]
                self.assertNotIn(-1, at, value)
                self.assertEqual(at, sorted(at), value)

    @unittest.skipUnless(HOST_ROOT and any(os.path.isfile(os.path.join(HOST_ROOT, p)) for p in EMPHASIS_SOURCES),
                         "LD_HOST_ROOT not set: host emphasis names not checked")
    def test_host_emphasis_names_are_listed(self):
        # The choices are computed ([x.name for x in sd_emphasis.options]), so
        # test_host_choice_groups_are_not_half_keyed cannot see them.
        path = next(os.path.join(HOST_ROOT, p) for p in EMPHASIS_SOURCES if os.path.isfile(os.path.join(HOST_ROOT, p)))
        names = set(re.findall(r'^\s+name\s*=\s*"([^"]+)"', _read(path), re.M))
        self.assertIn("Original", names)
        self.assertLessEqual(names, set(EMPHASIS_NAMES))

    def test_choices_with_translated_siblings_are_translated(self):
        for code, data in sorted(self.locales.items()):
            for key in UNTRANSLATED_CHOICES:
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    if (code, key) not in UNTRANSLATED_CHOICES_SAME:
                        self.assertNotEqual(data[key], key, "translate it or, if this language really spells it like "
                                                            "English, add the (locale, key) pair to "
                                                            "UNTRANSLATED_CHOICES_SAME in tests/test_host_strings.py")

    def test_a_choice_spelled_like_english_gets_a_hint(self):
        # These choices have their own exceptions, one language at a time: the
        # failure must name that list, SAME_AS_ENGLISH does not count here.
        class NewLanguage(HostStringKeyTests):
            locales = {"xx_XX": {key: key for key in UNTRANSLATED_CHOICES}}

        result = unittest.TestResult()
        NewLanguage("test_choices_with_translated_siblings_are_translated").run(result)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), len(UNTRANSLATED_CHOICES))
        for _, text in result.failures:
            message = text.strip().splitlines()[-1]
            self.assertIn("UNTRANSLATED_CHOICES_SAME in tests/test_host_strings.py", message)

    @unittest.skipUnless(HOST_ROOT and os.path.isdir(os.path.join(HOST_ROOT, "modules")),
                         "LD_HOST_ROOT not set: host choice groups not checked")
    def test_host_choice_groups_are_not_half_keyed(self):
        # A radio / dropdown whose choices are partly keys shows a mix of
        # translated and English entries.
        groups = _choice_groups(HOST_ROOT)
        self.assertGreater(len(groups), 20)
        data = self.locales["it_IT"]
        for group in sorted(groups):
            if not any(c in data and data[c] != c for c in group):
                continue
            with self.subTest(group=group):
                self.assertEqual([c for c in group if c not in data and c not in CHOICES_KEPT_ENGLISH], [])

    def test_html_template_texts_are_keys(self):
        self.assertTranslated(BOTH_HOSTS_HTML + FORGE_HTML + A1111_HTML + FORGE_TITLES)

    def test_forge_choices_are_keys(self):
        self.assertTranslated(FORGE_CHOICES)

    def test_forge_refiner_info_strings_are_keys(self):
        self.assertTranslated(FORGE_REFINER_INFO)

    def test_image_browser_sort_choices_are_keys(self):
        # Some locales write "model" / "ranking" like English: only presence is checked.
        for code, data in sorted(self.locales.items()):
            for key in IMAGE_BROWSER_SORT:
                with self.subTest(locale=code, key=key):
                    self.assertTrue(data.get(key, "").strip())
        self.assertTranslated(["model hash"])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, IMAGE_BROWSER_SCRIPT)),
                         "Image Browser not installed in LD_HOST_ROOT")
    def test_host_image_browser_sort_choices_are_listed(self):
        source = _read(os.path.join(HOST_ROOT, IMAGE_BROWSER_SCRIPT))
        match = re.search(r'choices=(\[[^\]]*\]), label="Sort by"', source)
        self.assertIsNotNone(match)
        choices = set(ast.literal_eval(match.group(1)))
        self.assertEqual(choices - IMAGE_BROWSER_SORT_KEPT_ENGLISH, set(IMAGE_BROWSER_SORT))

    def test_image_browser_fixed_texts_are_keys(self):
        self.assertEqual(len(IMAGE_BROWSER_FIXED), 12)
        self.assertTranslated(IMAGE_BROWSER_FIXED)
        for code, data in sorted(self.locales.items()):
            with self.subTest(locale=code, key="tab names"):
                # Typed in the box and read back in English.
                self.assertIn(", ".join(IMAGE_BROWSER_TABS), data.get(IMAGE_BROWSER_ACTIVE_TABS, ""))
            for key in IMAGE_BROWSER_DEBUG_LEVELS:
                with self.subTest(locale=code, key=key):
                    self.assertEqual(data.get(key, "")[:4], key[:4])
            with self.subTest(locale=code, key="empty box"):
                # Said of the box left blank, not of a folder with no images.
                self.assertIn(data["Images directory"], data.get("Images directory is empty", ""),
                              "name the box exactly as its label, for example in quotes")

    def test_an_empty_box_is_not_called_an_empty_folder(self):
        # The capital of the box name is what tells the two apart: this check
        # stays case sensitive, and its failure says what to write.
        for code, value in (("it_IT", "La cartella delle immagini è vuota"),
                            ("fr_FR", "Le dossier des images est vide")):
            class Reworded(HostStringKeyTests):
                locales = {code: dict(self.locales[code], **{"Images directory is empty": value})}

            with self.subTest(locale=code):
                result = unittest.TestResult()
                Reworded("test_image_browser_fixed_texts_are_keys").run(result)
                self.assertEqual(result.errors, [])
                self.assertEqual(len(result.failures), 1)
                self.assertIn("name the box", result.failures[0][1].strip().splitlines()[-1])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, IMAGE_BROWSER_SCRIPT)),
                         "Image Browser not installed in LD_HOST_ROOT")
    def test_host_image_browser_fixed_texts_are_listed(self):
        source = _read(os.path.join(HOST_ROOT, IMAGE_BROWSER_SCRIPT))
        found = {}
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                found.setdefault(_name(node.targets[0]), node.value)
        favorites = ast.literal_eval(found["favorite_tab_name"])
        tabs = [favorites if isinstance(e, ast.Name) else e.value for e in found["default_tab_options"].elts]
        self.assertEqual(tabs, IMAGE_BROWSER_TABS)
        label = "".join(v.value if isinstance(v, ast.Constant) else ", ".join(tabs)
                        for v in found["active_tabs_description"].values)
        self.assertEqual(label, IMAGE_BROWSER_ACTIVE_TABS)
        levels = ast.literal_eval(found["debug_level_types"])
        self.assertEqual(["%d - %s" % (i, level) for i, level in enumerate(levels)], IMAGE_BROWSER_DEBUG_LEVELS)
        self.assertEqual(ast.literal_eval(found["none_select"]), "Nothing selected")
        for text in IMAGE_BROWSER_MESSAGES:
            with self.subTest(text=text):
                self.assertTrue('"%s"' % text in source or ">%s</div>" % text in source)

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, "modules", "shared_options.py")),
                         "LD_HOST_ROOT not set: host settings categories not checked")
    def test_host_settings_categories_are_keys(self):
        # settings.js draws the sidebar header as localization[label] ?? label.
        labels = _settings_categories(HOST_ROOT)
        self.assertIn("Stable Diffusion", labels)
        self.assertGreater(len(labels), 4)
        for code, data in sorted(self.locales.items()):
            for label in sorted(labels):
                with self.subTest(locale=code, label=label):
                    self.assertIn(label, data)

    def test_core_ui_strings_are_keys(self):
        keys = CORE_UI_BOTH + CORE_UI_FORGE + CORE_UI_A1111
        self.assertGreater(len(keys), 190)
        for group in (CORE_UI_BOTH, CORE_UI_FORGE, CORE_UI_A1111):
            self.assertEqual(len(group), len(set(group)))
        self.assertEqual(set(CORE_UI_BOTH) & (set(CORE_UI_FORGE) | set(CORE_UI_A1111)), set())
        self.assertEqual(set(CORE_UI_FORGE) & set(CORE_UI_A1111), set())
        self.assertTranslated(keys)

    def test_nested_title_keys_are_keys(self):
        # Translated by hints_i18n_patch.js (see NESTED_TITLE_KEYS).
        self.assertEqual(len(NESTED_TITLE_KEYS), len(set(NESTED_TITLE_KEYS)))
        self.assertTranslated(NESTED_TITLE_KEYS)
        for code, data in sorted(self.locales.items()):
            for key in NESTED_TITLE_KEYS:
                with self.subTest(locale=code, key=key):
                    # Keyboard keys stay as written; the newline of the
                    # brush tooltip stays where it is.
                    for token in re.findall(r"\[(?:Ctrl \+ )?[A-Z][a-z]*\]", key):
                        self.assertIn(token, data[key])
                    self.assertEqual(data[key].count("\n"), key.count("\n"))

    @unittest.skipUnless(HOST_ROOT and os.path.isdir(os.path.join(HOST_ROOT, "modules")),
                         "LD_HOST_ROOT not set: host source check skipped")
    @unittest.skipUnless(HOST_ROOT and _host_gradio_assets(HOST_ROOT),
                         "LD_HOST_ROOT not set or no Gradio in its venv or in this Python: host source check skipped")
    def test_core_ui_strings_exist_in_the_host_sources(self):
        if _is_forge(HOST_ROOT):
            expected = CORE_UI_BOTH + CORE_UI_FORGE + NESTED_TITLE_KEYS_BOTH + NESTED_TITLE_KEYS_FORGE
        else:
            expected = CORE_UI_BOTH + CORE_UI_A1111 + NESTED_TITLE_KEYS_BOTH + NESTED_TITLE_KEYS_A1111
        blobs = _core_ui_blob(HOST_ROOT)
        for text in expected:
            with self.subTest(text=text):
                parts = [p for p in RUNTIME_BUILT_PARTS.get(text, []) if not any(p in b for b in blobs)]
                if text in RUNTIME_BUILT_PARTS and not any(text in b for b in blobs):
                    self.assertEqual(parts, [], "parts not found in host sources")
                    continue
                found = any(c in b for b in blobs for c in (text, json.dumps(text)[1:-1]))
                self.assertTrue(found, "not found in host sources")

    @unittest.skipUnless(HOST_ROOT and os.path.isdir(os.path.join(HOST_ROOT, "modules")),
                         "LD_HOST_ROOT not set: host source check skipped")
    def test_listed_strings_exist_in_the_host_sources(self):
        # Guards the lists above against typos: each string of this host must
        # appear verbatim (a hint without its parentheses) in its sources.
        if _is_forge(HOST_ROOT):
            expected = (FORGE_RESIZE_MODE + FORGE_MERGER + FORGE_SINCE_MAY + FORGE_SINCE_OCTOBER + FORGE_SINCE_DECEMBER
                        + FORGE_REFINER_INFO + BOTH_HOSTS_CORE
                        + BOTH_HOSTS_HTML + FORGE_HTML + FORGE_TITLES)
        else:
            expected = A1111_STRINGS + BOTH_HOSTS_CORE + A1111_CHOICES + HYPERTILE_XYZ_AXIS_LABELS + BOTH_HOSTS_HTML + A1111_HTML
        blob = "\n".join(_read(p) for p in _host_sources(HOST_ROOT, ("modules", "scripts", "extensions-builtin", "javascript")))
        html = os.path.join(HOST_ROOT, "html")
        if os.path.isdir(html):
            blob += "\n".join(_read(os.path.join(html, n)) for n in sorted(os.listdir(html)) if n.endswith(".html"))
        hints = _settings_hints(HOST_ROOT)
        for text in expected + RELOAD_HINTS:
            with self.subTest(text=text):
                inner = text[1:-1] if text.startswith("(") and text.endswith(")") else None
                found = text in blob or json.dumps(text)[1:-1] in blob or (inner is not None and (inner in hints or inner in blob))
                self.assertTrue(found, "not found in host sources")


if __name__ == "__main__":
    unittest.main()
