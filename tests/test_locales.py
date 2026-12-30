"""Integrity of the bundled locale dictionaries (localizations/*.json).

The WebUI's javascript/localization.js translates a DOM text node only
when its trimmed text is EXACTLY a key of the dictionary, so keys must be
clean and every locale must carry the same keys.
"""

import glob
import json
import os
import re
import sys
import unittest
from unittest import mock

from _host import HOST_ROOT

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCALE_DIR = os.path.join(REPO, "localizations")
FLAGS_JS = os.path.join(REPO, "javascript", "forge_language_flags.js")
EXPECTED_LOCALES = {"it_IT", "es_ES", "fr_FR", "de_DE", "zh_CN", "ja_JP", "pt_BR", "ru_RU", "ko_KR", "pl_PL"}
# Each language's name for "trigger words" (a new language adds its own).
TRIGGER_WORDS = {"it_IT": "parole trigger", "es_ES": "palabras trigger", "fr_FR": "mots trigger",
                 "de_DE": "Trigger-Wörter", "zh_CN": "触发词", "ja_JP": "トリガーワード", "pt_BR": "palavras trigger",
                 "ru_RU": "триггерные слова", "ko_KR": "트리거 단어", "pl_PL": "słowa trigger"}
# The languages that write the name of a control inside a sentence as the
# control shows it. Not a list of every language: a new one may decline the
# names ("Шкала CFG", "шкалу CFG") and needs no entry here. The words that must
# not stay in English are looked for in these languages only, too: a new one may
# really use them ("i-detect" in Filipino).
UNDECLINED_NAMES = {"it_IT", "es_ES", "fr_FR", "de_DE", "zh_CN", "ja_JP", "pt_BR", "ru_RU", "ko_KR", "pl_PL"}
# "Masked content" choices that a language really spells like English.
MASKED_CONTENT_SAME = {("es_ES", "original"), ("pt_BR", "original")}
# Languages that really spell ADetailer's "📤 Export" button like English.
EXPORT_BUTTON_SAME = set()
# A choice with no tooltip of its own / the text whose tooltip it would show
# if a language translated the two in the same way.
TOOLTIP_PAIRS = (("Original", "original"), ("Keep", "Save"), ("No", "None"), ("Don't", "None"))
# A1111's tooltip of the "Denoising strength curve" menu (Loopback script).
LOOPBACK_CURVE = ("The denoising curve controls the rate of denoising strength change each loop. Aggressive: Most of the "
                  "change will happen towards the start of the loops. Linear: Change will be constant through all loops. "
                  "Lazy: Most of the change will happen towards the end of the loops.")
TAC_TEXT_AREAS_JS = ("extensions", "a1111-sd-webui-tagcomplete", "javascript", "_textAreas.js")
AGENT_SCHEDULER_JS = ("extensions", "agent-scheduler-neo", "javascript", "agent-scheduler.iife.js")


def _no_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise ValueError(f"duplicate key: {key!r}")
        seen[key] = value
    return seen


def load_locales():
    data = {}
    for path in sorted(glob.glob(os.path.join(LOCALE_DIR, "*.json"))):
        with open(path, "rb") as f:
            raw = f.read()
        code = os.path.splitext(os.path.basename(path))[0]
        data[code] = (raw, json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicates))
    return data


class LocaleFileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.locales = load_locales()

    def test_all_ten_locales_are_present(self):
        self.assertEqual(set(self.locales), EXPECTED_LOCALES)

    def test_files_are_utf8_without_bom(self):
        for code, (raw, _) in self.locales.items():
            with self.subTest(locale=code):
                self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))

    def test_every_locale_has_the_same_keys(self):
        reference = set(self.locales["it_IT"][1])
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertEqual(sorted(set(data) ^ reference), [])

    def test_values_are_non_empty_strings(self):
        for code, (_, data) in self.locales.items():
            for key, value in data.items():
                with self.subTest(locale=code, key=key):
                    self.assertIsInstance(value, str)
                    self.assertTrue(value.strip())

    def test_keys_have_no_outer_whitespace(self):
        # localization.js trims the DOM text before the lookup.
        for key in self.locales["it_IT"][1]:
            with self.subTest(key=key):
                self.assertEqual(key, key.strip())

    def test_keys_have_no_markdown_markup(self):
        # gr.Markdown renders "### Title" as <h3>Title</h3> and splits **bold**
        # into separate nodes, so markup in a key can never match.
        data = self.locales["it_IT"][1]
        for key in data:
            with self.subTest(key=key):
                self.assertFalse(key.startswith("#"))
                self.assertNotIn("**", key)
        self.assertIn("Pixel Composite Settings", data)
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertFalse(data["Pixel Composite Settings"].startswith("#"))

    def test_schedule_rho_is_not_called_a_scheduler(self):
        # "Schedule rho/min sigma/max sigma" are consecutive X/Y/Z axis options
        # about the sigma schedule, not the Scheduler setting; "Noise schedule
        # for sampling" is the Default / Zero Terminal SNR setting.
        for code, (_, data) in self.locales.items():
            for key in ("Schedule rho", "Schedule min sigma", "Schedule max sigma", "Noise Schedule",
                        "Noise schedule for sampling"):
                for word in ("Scheduler", "スケジューラ", "스케줄러", "调度器"):
                    with self.subTest(locale=code, key=key, word=word):
                        self.assertNotIn(word, data[key])

    def test_sampler_scheduler_upscaler_stay_english_in_cjk_and_russian(self):
        # Most keys of these locales keep the English word ("使用独立的 sampler");
        # the A1111 settings keys must follow the same convention.
        for code in ("zh_CN", "ja_JP", "ru_RU", "ko_KR"):
            for key, value in self.locales[code][1].items():
                for term in ("sampler", "scheduler", "upscaler"):
                    if term in key.lower():
                        with self.subTest(locale=code, key=key, term=term):
                            self.assertIn(term, value.lower())

    def test_noise_multiplier_is_translated_in_adetailer_keys(self):
        # "Noise multiplier for img2img" is also the A1111 core img2img setting.
        for code, (_, data) in self.locales.items():
            for key in ("Use separate noise multiplier", "Noise multiplier for img2img"):
                with self.subTest(locale=code, key=key):
                    self.assertNotEqual(data[key], key)
                    if code in UNDECLINED_NAMES:
                        self.assertNotIn("noise multiplier", data[key].lower())
            with self.subTest(locale=code, key="Noise multiplier for img2img"):
                self.assertEqual(data["Noise multiplier for img2img"].lower(),
                                 data["Noise Multiplier for img2img"].lower())

    def test_adetailer_hints_name_the_translated_settings_tab(self):
        # The top tab bar shows the translated "Settings", not the English word.
        keys = [
            '📖 A full guide to every option is available as its own top tab — turn on "Show the ADetailer Guide tab" in Settings → ADetailer to display it.',
            "Scales this tab's denoise by the detected region's size — smaller regions get more denoise. 0 = use the global Settings value (off unless set there); 2-4 is a good range.",
            "(Adds a '📖 ADetailer Guide' tab next to Settings with the full option reference)",
        ]
        for code, (_, data) in self.locales.items():
            settings = data["Settings"]
            self.assertNotEqual(settings, "Settings")
            for key in keys:
                with self.subTest(locale=code, key=key[:40]):
                    self.assertNotRegex(data[key], r"\bSettings\b")
            with self.subTest(locale=code, key="path"):
                self.assertIn(settings + " → ADetailer", data[keys[0]])

    def test_help_texts_name_the_translated_buttons_and_tabs(self):
        # A hint that names a button or tab must use the name the translated
        # UI shows, not the English one ("Generateクリック" counts too, so the
        # boundary is ASCII letters only, not \b).
        cases = [
            ("(requires Reload UI)", "Reload UI"),
            ("Reload UI scripts when using Reload UI option", "Reload UI"),
            ('Additionally reload the "modules.ui" scripts when using "Reload UI"', "Reload UI"),
            ("(when using Interrupt button, if generating more than one image, stop after the generation of an image has finished, instead of immediately)", "Interrupt"),
            ("(when using the Interrupt button, if generating more than one image, stop after the current generation of an image has finished instead of immediately)", "Interrupt"),
            ("when using the Interrupt button, if generating more than one image, stop after the current generation of an image has finished instead of immediately", "Interrupt"),
            ('For video longer than 1 minute, please extract the frames and use "Batch from Directory" instead', "Batch from Directory"),
            ("(When enabled, ADetailer's tab settings (detector, prompts, denoise, padding, etc.) are saved on every Generate click and restored at the next WebUI start. Cache file: extensions/<this-extension>/user_state.json. Disable to always start with the extension's defaults.)", "Generate"),
            ("Reset ADetailer settings — restores every option on this page (max tabs, save paths, bbox sort, manual mode, remember-last, etc.) to the value declared in the extension's source. Per-tab widget values saved in user_state.json are kept. To reset them, use Reset in the ADetailer panel; with Remember last-used settings enabled, the defaults are saved on the next Generate click.", "Generate"),
            ("(setting entries that appear at the top of page rather than in settings tab)", "Settings"),
            ("(settings that appear at the top of the page <b>instead of</b> in the Settings tab)", "Settings"),
            # (key, label, name as the English text writes it): the tab label is
            # "Generation", the hint calls it "Generate".
            ("(puts prompt and negative prompt inside the Generate tab, leaving more vertical space for the image on the right)", "Generation", "Generate"),
            ('Resize image to this width; use "Upscale by" if 0', "Upscale by"),
            ('Resize image to this height; use "Upscale by" if 0', "Upscale by"),
            ("For hires fix, use width/height sliders to set final resolution rather than first pass (disables Upscale by, Resize width/height to).", "Upscale by"),
            ("For hires fix, use width/height sliders to set final resolution rather than first pass (disables Upscale by, Resize width/height to).", "Resize width to", "Resize width"),
            ("Adjusts the size of the image by multiplying the original width and height by the selected value. Ignored if either Resize width to or Resize height to are non-zero.", "Resize width to"),
            ("Adjusts the size of the image by multiplying the original width and height by the selected value. Ignored if either Resize width to or Resize height to are non-zero.", "Resize height to"),
            ('(when using the "Only masked" option)', "Only masked"),
            ('when using the "Only masked" option', "Only masked"),
            # The message under the picture when no mask is drawn: Forge's, then A1111's.
            ('Unable to perform "Inpaint Only mask" because Mask is empty ; Switched to img2img mode', "Only masked", "Inpaint Only mask"),
            ('Unable to perform "Inpaint Only mask" because mask is blank, switch to img2img mode.', "Only masked", "Inpaint Only mask"),
            ('Process the "Mask blur" in fp32 instead of uint8 precision', "Mask blur"),
            ('Automatically set the "Scale by" factor based on the name of the selected Upscaler', "Scale by"),
            ("Automatically set the Scale by factor based on the name of the selected Upscaler.", "Scale by"),
            # Choice legends next to their (translated) radio.
            ("(when generating captions using postprocessing; Ignore = use generated; Keep = use original; Prepend/Append = combine both)", "Ignore"),
            ("(when generating captions using postprocessing; Ignore = use generated; Keep = use original; Prepend/Append = combine both)", "Keep"),
            ("(when generating captions using postprocessing; Ignore = use generated; Keep = use original; Prepend/Append = combine both)", "Prepend"),
            ("(when generating captions using postprocessing; Ignore = use generated; Keep = use original; Prepend/Append = combine both)", "Append"),
            ("None: do nothing, Merge: merge masks, Merge and Invert: merge all masks and invert", "None"),
            ("None: do nothing, Merge: merge masks, Merge and Invert: merge all masks and invert", "Merge"),
            ("None: do nothing, Merge: merge masks, Merge and Invert: merge all masks and invert", "Merge and Invert"),
            # Image Browser settings about its "Generation Info" panel.
            ("Initially display Generation Info as formatted", "Generation Info"),
            ("Display order for Generation Info as formatted", "Generation Info"),
            ("Show Additional Generation Info", "Generation Info"),
            ("Additional Generation Info", "Generation Info"),
            ("When using the [✨] button, lock the Batch Count and Batch Size to 1 regardless of the UI values", "Batch Count"),
            ("When using the [✨] button, lock the Batch Count and Batch Size to 1 regardless of the UI values", "Batch Size"),
            ("Grid row count; use -1 for autodetect and 0 for it to be same as batch size", "Batch size", "batch size"),
            ("(-1 for autodetect; 0 for the same as batch size)", "Batch size", "batch size"),
            ("-1 for autodetect; 0 for the same as batch size", "Batch size", "batch size"),
            ("Do not make DPM++ SDE deterministic across different batch sizes.", "Batch size", "batch size"),
            ("Do not make DPM++ SDE deterministic across different batch sizes.", "Batch size", "batch sizes"),
            # A1111: the tooltip of "Denoising strength" and the note of
            # Outpainting mk2 are plain text. Names alone in a <b> are left
            # out: localization.js translates that node by itself.
            ("Determines how little respect the algorithm should have for image's content. At 0, nothing will change, and at 1 you'll get an unrelated image. With values below 1.0, processing will take less steps than the Sampling Steps slider specifies.", "Sampling Steps"),
            ("Recommended settings: Sampling Steps: 80-100, Sampler: Euler a, Denoising strength: 0.8", "Sampling Steps"),
            ("Recommended settings: Sampling Steps: 80-100, Sampler: Euler a, Denoising strength: 0.8", "Denoising strength"),
            # Forge: the tooltip of "Hires steps".
            ("Sampling Steps for the img2img pass; use original if 0", "Sampling Steps"),
            # Forge's Settings about the "Send to txt2img / img2img / ..." buttons.
            ('Send the CFG information when using the "Send to" buttons', "Send to txt2img", "Send to"),
            ('Send the Parameters in the infotext instead of the UI fields when using the "Send to" buttons', "Send to txt2img", "Send to"),
            ('Send the Parameters too when using the "Send to" buttons in img2img tab', "Send to txt2img", "Send to"),
            ('Send the Resolution information when using the "Send to" buttons', "Send to txt2img", "Send to"),
            ('Send the Seed information when using the "Send to" buttons', "Send to txt2img", "Send to"),
        ]
        for code, (_, data) in self.locales.items():
            for case in cases:
                key, label = case[:2]
                name = case[2] if len(case) > 2 else label
                if data[label] == label:
                    continue
                with self.subTest(locale=code, key=key[:40], label=label):
                    self.assertNotRegex(data[key], r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(name))

    def test_empty_mask_messages_name_the_translated_choice(self):
        for code, (_, data) in self.locales.items():
            keys = [k for k in data if k.startswith('Unable to perform "Inpaint Only mask"')]
            self.assertEqual(len(keys), 2)
            for key in keys:
                with self.subTest(locale=code, key=key[35:]):
                    self.assertEqual(re.findall(r'"([^"]*)"', data[key]), [data["Only masked"]])

    def test_inpaint_padding_slider_names_the_translated_choice(self):
        # The slider only works with the "Only masked" choice next to it. It is
        # not a padding of the mask alone.
        for code in sorted(UNDECLINED_NAMES):
            data = self.locales[code][1]
            with self.subTest(locale=code):
                self.assertIn(data["Only masked"], data["Only masked padding, pixels"])

    def test_error_box_messages_name_the_translated_controls(self):
        # The type of the error stays as it is: it is what people search for.
        prefix = "AssertionError: "
        types = {"AssertionError": 46, "BufferError": 1, "Exception": 2, "ModuleNotFoundError": 1, "NansException": 4,
                 "RuntimeError": 1, "ValueError": 1}
        names = {
            'Failed to "Resize by" because no input image is provided': ("Resize by",),
            '"Preserve Aspect Ratio" does not support "Resize by"': ("Preserve Aspect Ratio", "Resize by"),
            '"Only masked" does not support "Resize by"': ("Only masked", "Resize by"),
        }
        for code, (_, data) in self.locales.items():
            for name, count in types.items():
                keys = [k for k in data if k.startswith(name + ": ")]
                with self.subTest(locale=code, type=name):
                    self.assertEqual(len(keys), count)
                for key in keys:
                    with self.subTest(locale=code, key=key):
                        self.assertTrue(data[key].startswith(name + ": "), data[key])
            for key, controls in names.items():
                with self.subTest(locale=code, key=key, controls=controls):
                    self.assertIn(prefix + key, data)
                    quoted = re.findall(r'"([^"]*)"', data[prefix + key])
                    self.assertEqual(sorted(quoted), sorted(data[c] for c in controls))

    def test_model_loading_errors_keep_the_name_of_the_missing_module(self):
        # Forge Neo: what to pick in "VAE / Text Encoder".
        for code, (_, data) in self.locales.items():
            for name in ("VAE", "CLIP", "T5", "Qwen3", "Qwen 2.5", "Qwen3.5", "Gemma2"):
                with self.subTest(locale=code, name=name):
                    self.assertRegex(data["AssertionError: You do not have %s state dict!" % name],
                                     r"(?i)(?<![\w.])%s(?![\d.])" % re.escape(name))
            with self.subTest(locale=code):
                self.assertRegex(data["RuntimeError: PiD does not support txt2img"], "PiD.*txt2img")
                self.assertRegex(data["SystemError: Nunchaku T5XXL does not support CPU!"],
                                 "^SystemError: .*Nunchaku T5XXL.*CPU")

    def test_train_tab_errors_name_the_translated_fields(self):
        for code, (_, data) in self.locales.items():
            for label, messages in {
                "Dataset directory": ("Dataset directory is empty", "Dataset directory doesn't exist"),
                "Log directory": ("Log directory is empty",),
                "Max steps": ("Max steps is empty or 0", "Max steps must be positive"),
                "Gradient accumulation steps": ("Gradient accumulation step must be integer",
                                                "Gradient accumulation step must be positive"),
            }.items():
                for message in messages:
                    with self.subTest(locale=code, message=message):
                        self.assertNotEqual(data["AssertionError: " + message], "AssertionError: " + message)
                        if code in UNDECLINED_NAMES:
                            self.assertIn(data[label].lower(), data["AssertionError: " + message].lower())
            # Shown as it is by A1111, whose source misses the "f" of the f-string.
            for message in ("Save {name} must be integer", "Save {name} must be positive or 0"):
                with self.subTest(locale=code, message=message):
                    self.assertNotIn("{", data["AssertionError: " + message],
                                     "A1111 never fills in {name}: say what is saved instead")

    def test_a_placeholder_kept_in_the_save_errors_gets_a_hint(self):
        # The guides ask to keep placeholders: the failure must say why not here.
        raw, data = self.locales["it_IT"]
        keys = [k for k in data if "Save {name}" in k]

        class NewLanguage(LocaleFileTests):
            locales = {"xx_XX": (raw, dict(data, **{key: key for key in keys}))}

        result = unittest.TestResult()
        NewLanguage("test_train_tab_errors_name_the_translated_fields").run(result)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), len(keys))
        for _, text in result.failures:
            self.assertIn("A1111 never fills in {name}", text.strip().splitlines()[-1])

    def test_long_a1111_errors_keep_the_setting_the_arguments_and_the_example(self):
        for code, (_, data) in self.locales.items():
            nans = [k for k in data if k.startswith("NansException: ")]
            self.assertEqual(len(nans), 4)
            for key in nans:
                with self.subTest(locale=code, key=key[:60], length=len(key)):
                    self.assertEqual(sorted(re.findall(r"--[a-z-]+", data[key])), sorted(re.findall(r"--[a-z-]+", key)))
                    self.assertIn("NaN", data[key][len("NansException: "):])
                    self.assertIn("VAE" if "VAE" in key else "Unet", data[key])
                    # The row to look for, under the name it has in Settings.
                    upcast = "Upcast cross attention layer to float32"
                    self.assertEqual(re.findall(r'"([^"]*)"', data[key]), [data[upcast]] if upcast in key else [])
                    self.assertEqual(data["Settings"] + " > Stable Diffusion" in data[key], upcast in key)
            with self.subTest(locale=code):
                schedule = next(k for k in data if k.startswith("Exception: Invalid learning rate schedule."))
                self.assertEqual(re.findall(r'"([^"]*)"', data[schedule]), re.findall(r'"([^"]*)"', schedule))
                self.assertEqual(sorted(re.findall(r"\d[\de.-]*\d", data[schedule])),
                                 sorted(re.findall(r"\d[\de.-]*\d", schedule)))
            for name in ("inpainting", "instruct-pix2pix"):
                with self.subTest(locale=code, name=name):
                    text = data["Error merging checkpoints: When merging %s model with a normal one, A must be the %s"
                                " model." % (name, name)]
                    self.assertEqual(text.count(name), 2)
                    self.assertRegex(text, r"(?<![A-Za-z])A(?![A-Za-z])")

    def test_short_fixed_errors_are_translated_and_keep_names_and_figures(self):
        assertion = "AssertionError: "
        no_images, interrupted = assertion + "No images have been found in the dataset.", "Exception: interrupted"
        uniform = assertion + "Only uniform Scaling is supported"
        divisible = assertion + "Inpaint only supports Scale divisible by 0.25"
        uni_pc = assertion + "UniPC order must be < sampling steps"
        old_emphasis = assertion + "Old emphasis implementation not supported for Open Clip"
        composition = (assertion + "AND is not supported for InstructPix2Pix checkpoint (unless using Image CFG scale"
                       " = 1.0)")
        merger = {"Error: Keys Mismatch between A & B...": ["A", "B"], "Error: Keys Mismatch between B & C...": ["B", "C"]}
        for code, (_, data) in self.locales.items():
            for key in (no_images, interrupted, uniform, divisible, uni_pc, old_emphasis, composition, *merger):
                with self.subTest(locale=code, key=key):
                    self.assertNotEqual(data.get(key, key), key)
            for key, names in merger.items():
                with self.subTest(locale=code, key=key, names=names):
                    found = re.findall(r"(?<![A-Za-zÀ-ž])[A-C](?![A-Za-zÀ-ž])", data.get(key, ""))
                    if code in UNDECLINED_NAMES:
                        self.assertEqual(found, names)
                    else:  # Hungarian: "A" is also the article.
                        self.assertLessEqual(set(names), set(found))
            with self.subTest(locale=code, key=divisible, figure="0.25"):
                self.assertRegex(data.get(divisible, ""), r"%s.*(?<![\d.])0\.25(?!\d)" % re.escape(data["Inpaint"]))
            with self.subTest(locale=code, key=uni_pc, setting="UniPC order"):
                # The name of the setting, and the sign when its help line has it.
                self.assertIn(data["UniPC order"].lower() if code in UNDECLINED_NAMES else "unipc",
                              data.get(uni_pc, "").lower())
                self.assertEqual("<" in data.get(uni_pc, ""), "<" in data["(must be < sampling steps)"])
            with self.subTest(locale=code, key=old_emphasis, name="Open Clip"):
                self.assertIn("Open Clip", data.get(old_emphasis, ""))
            with self.subTest(locale=code, key=composition, setting="Image CFG Scale"):
                self.assertRegex(data.get(composition, ""), r"(?<![A-Za-z])AND(?![A-Za-z]).*InstructPix2Pix"
                                 "|InstructPix2Pix.*(?<![A-Za-z])AND(?![A-Za-z])")
                self.assertIn(data["Image CFG Scale"] + " = 1.0", data.get(composition, ""))

    def test_errors_of_command_line_options_are_translated(self):
        # Extensions tab with --listen or --share, batches with
        # --hide-ui-dir-config, "Apply settings" with --freeze-settings.
        for code, (_, data) in self.locales.items():
            for key in ("Extension Access is Disabled because of Commandline Flags",
                        "extension access disabled because of command line flags",
                        "Launched with --hide-ui-dir-config, batch img2img disabled",
                        "--hide-ui-dir-config option must be disabled",
                        "changing settings is disabled", "saving settings is disabled"):
                with self.subTest(locale=code, key=key):
                    value = data.get("AssertionError: " + key, "")
                    self.assertTrue(value.startswith("AssertionError: "), value)
                    self.assertNotEqual(value, "AssertionError: " + key)
                    for name in ("--hide-ui-dir-config", "img2img"):
                        self.assertEqual(name in value, name in key, value)

    def test_prompt_placeholders_name_the_translated_buttons(self):
        # In these languages the verb of the button is also the one of the
        # sentence; others conjugate it ("Salta", "per saltare").
        for code in ("de_DE", "es_ES", "fr_FR"):
            data = self.locales[code][1]
            keys = [k for k in data if "Ctrl+Enter to" in k and "Esc to" in k]
            self.assertEqual(len(keys), 4)
            for key in keys:
                for button in ("Skip", "Interrupt"):
                    with self.subTest(locale=code, key=key[:30], button=button):
                        self.assertIn(data[button].lower(), data[key].lower())

    def test_send_to_settings_name_the_translated_buttons(self):
        # The part of "Send to txt2img" around the destination, where each
        # language puts it: "Invia a", "An … senden", "… へ送る". In a new
        # language the destination may take a suffix that changes from button
        # to button.
        for code, (_, data) in self.locales.items():
            parts = [p.strip() for p in data["Send to txt2img"].split("txt2img") if p.strip()]
            self.assertTrue(parts)
            keys = [k for k in data if k.startswith("Send the ") and '"Send to" buttons' in k]
            self.assertEqual(len(keys), 5)
            for key in keys:
                with self.subTest(locale=code, key=key[:40]):
                    quoted = re.findall(r'"([^"]*)"', data[key])
                    self.assertEqual(len(quoted), 1)
                    if code in UNDECLINED_NAMES:
                        self.assertEqual([p.strip() for p in quoted[0].split("…") if p.strip()], parts)
                    else:
                        self.assertNotIn("send to", data[key].lower())

    def test_a1111_notes_name_the_translated_controls(self):
        # The names the controls show on A1111. Compared in lower case: inside a
        # sentence a name may lose its capital letter.
        cases = {
            "Determines how little respect": ("Sampling steps",),
            "Recommended settings: Sampling Steps": ("Sampling steps", "Denoising strength"),
            "How strong of a variation to produce": ("Variation seed",),
            "(0 = disabled (default); should be lower than denoising strength)": ("Denoising strength",),
            # Script "img2img alternative test".
            "Override `Sampling method` to Euler": ("Sampling method",),
            "Override `prompt` to the same value": ("Original prompt", "Negative prompt"),
            "Override `Sampling Steps` to the same value": ("Sampling steps", "Decode steps"),
            "Override `Denoising strength` to 1": ("Denoising strength",),
        }
        # Here the name is a word of the sentence, which a language may decline.
        in_sentence = ("How strong of a variation to produce",
                       "(0 = disabled (default); should be lower than denoising strength)")
        for code, (_, data) in self.locales.items():
            for start, labels in cases.items():
                (value,) = [v for k, v in data.items() if k.startswith(start)]
                for label in labels:
                    with self.subTest(locale=code, key=start, label=label):
                        if code in UNDECLINED_NAMES or start not in in_sentence:
                            self.assertIn(data[label].lower(), value.lower())
                        if data[label].lower() != label.lower():
                            self.assertNotIn(label.lower(), value.lower())

    def test_preset_editor_notes_name_the_translated_controls(self):
        # Forge's Preset Editor: the names in quotes are controls of the page.
        cases = {
            'Rename: change the name of the currently selected Preset to "Preset Name" ; New: add a new Preset with'
            ' "Preset Name" name and "Architecture" values': ("Preset Name", "Preset Name", "Architecture"),
            'Use "Reload UI" to refresh the main Preset dropdown': ("Reload UI",),
        }
        for code, (_, data) in self.locales.items():
            for key, names in cases.items():
                with self.subTest(locale=code, key=key[:40]):
                    self.assertIn(key, data)
                    self.assertEqual(sorted(re.findall(r'"([^"]*)"', data[key])), sorted(data[n] for n in names))

    def test_choice_legends_use_the_translated_choice_names(self):
        # The legend sits right next to the radio, so it must name the choices
        # the radio shows.
        cases = [
            ("(when generating captions using postprocessing; Ignore = use generated; Keep = use original; Prepend/Append = combine both)",
             ("Ignore", "Keep", "Prepend", "Append")),
            ("None: do nothing, Merge: merge masks, Merge and Invert: merge all masks and invert",
             ("None", "Merge", "Merge and Invert")),
            (LOOPBACK_CURVE, ("Aggressive", "Linear", "Lazy")),
            ("(Remote = always automatically start; Local = only when not sharing the server, such as <b>--share</b>)",
             ("Remote", "Local")),
        ]
        for code, (_, data) in self.locales.items():
            for key, choices in cases:
                for choice in choices:
                    with self.subTest(locale=code, key=key[:40], choice=choice):
                        self.assertIn(data[choice], data[key])

    def test_adetailer_settings_hints_name_the_translated_off_choice(self):
        # Two radios of Settings > ADetailer whose hint speaks of "Off". Whole
        # words: German "Aus" is also in "Auswahl" and in "Ein/Aus".
        for code in sorted(UNDECLINED_NAMES):
            data = self.locales[code][1]
            for start in ("(Starts the ADetailer panel already switched on in the chosen tabs. Off keeps",
                          "(Any choice other than Off is used instead of 'Sort bounding boxes by'"):
                (key,) = [k for k in data if k.startswith(start)]
                with self.subTest(locale=code, key=key[:40]):
                    found = re.findall(r"(?<![\w/])%s(?!\w)" % re.escape(data["Off"]), data[key])
                    self.assertGreaterEqual(len(found), len(re.findall(r"\bOff\b", key)), data[key])

    def test_adetailer_bbox_size_hints_name_the_translated_choices(self):
        # Settings > ADetailer, "Try to match inpainting size to bounding box
        # size": Off and 1 megapixel were translated, the two choices in the
        # middle were not. The short hint belongs to older ADetailer versions.
        for code in sorted(UNDECLINED_NAMES):
            data = self.locales[code][1]
            strict = re.split(r"[ (（]", data["Strict (SDXL only)"])[0]
            with self.subTest(locale=code, key="choices"):
                self.assertNotEqual(data["Free"], "Free")
                # French spells it like English.
                (self.assertEqual if code == "fr_FR" else self.assertNotEqual)(strict, "Strict")
            hints = [k for k in data if k.startswith("(Strict is for SDXL only, ")]
            self.assertEqual(len(hints), 2)
            for key in hints:
                for name in (strict, data["Free"]):
                    with self.subTest(locale=code, key=len(key), choice=name):
                        self.assertRegex(data[key], r"(?<!\w)%s(?!\w)" % re.escape(name))

    def test_script_menu_has_one_name(self):
        # The menu at the bottom of txt2img and img2img, and the ADetailer hint
        # that names it. Italian, Spanish, French and Portuguese say "script".
        for code in sorted(UNDECLINED_NAMES):
            data = self.locales[code][1]
            (hint,) = [v for k, v in data.items() if k.startswith("(Adds the picture with the detection boxes of every")]
            with self.subTest(locale=code):
                self.assertRegex(hint, r"(?<!\w)%s(?!\w)" % re.escape(data["Script"]))
                if code not in ("it_IT", "es_ES", "fr_FR", "pt_BR"):
                    self.assertNotEqual(data["Script"], "Script")
                    self.assertNotIn("script", hint.lower())

    def test_loopback_curve_tooltip_keeps_the_english_choice_names_too(self):
        # A1111's Loopback menu: the open list shows the translated choices,
        # the closed box (an <input>, Gradio 3.41) the English one.
        for code, (_, data) in self.locales.items():
            for choice in ("Aggressive", "Linear", "Lazy"):
                name = data[choice] if data[choice] == choice else "%s (%s)" % (data[choice], choice)
                with self.subTest(locale=code, choice=choice):
                    self.assertIn(name, data[LOOPBACK_CURVE])

    def test_a1111_vae_and_unet_notes_name_none_like_the_menu(self):
        # Same menus as Loopback's: translated in the open list, English in the
        # closed box. "Automatic" is not a key and stays English in both.
        for code, (_, data) in self.locales.items():
            self.assertNotIn("Automatic", data)
            for start in ("(choose Unet model: Automatic = ", "(choose VAE model: Automatic = "):
                (value,) = [v for k, v in data.items() if k.startswith(start)]
                with self.subTest(locale=code, key=start):
                    self.assertIn("%s (None) = " % data["None"], value)
                    self.assertIn("Automatic = ", value)

    def test_merge_choices_use_the_same_verb(self):
        # ADetailer's "Mask merge mode" radio shows Merge next to Merge and
        # Invert; the hint of the per-class pass names the third choice too.
        hint = next(k for k in self.locales["it_IT"][1]
                    if k.startswith("Runs a separate detect and inpaint pass for each selected class"))
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertTrue(data["Merge and Invert"].startswith(data["Merge"]), data["Merge and Invert"])
                self.assertIn(data["Merge and Invert"], data[hint])

    def test_values_keep_the_spaces_the_layout_needs(self):
        # localization.js trims the text node and writes the bare value back,
        # so a space the layout needs ("Time taken: <span>", "<b>A</b> and
        # <b>B</b>", "images <a>[wiki]</a>") must be part of the value.
        # "Model:" is Civitai Helper's "<b>Model: <a>name</a></b>" line.
        # "stars:" (Extensions > Available), "queue:" (Gradio's waiting box) and
        # "Uploading" (Gradio 4's upload box) come right before a number.
        # "Where cleaned images are saved ..." comes before a bold menu path.
        trailing = ["Time taken:", "Model:", "stars:", "queue:", "Uploading",
                    "Train an embedding or Hypernetwork; you must specify a directory with a set of 1:1 ratio images",
                    "Where cleaned images are saved (dedicated folder / overwrite / copy in the same folder) is "
                    "configured in"]
        hint = "keep the space at the start or end of the value, the page glues the text to its neighbour: %r"
        for code, (_, data) in self.locales.items():
            for key in trailing:
                with self.subTest(locale=code, key=key[:40]):
                    self.assertTrue(data[key].endswith(" ") and not data[key].endswith("  "), hint % data[key])
                    self.assertFalse(data[key].startswith(" "))
            with self.subTest(locale=code, key="and"):
                value = data["and"]
                self.assertTrue(value.startswith(" ") and value.endswith(" "), hint % value)
                self.assertEqual(value, " %s " % value.strip())

    def test_generate_forever_hints_name_the_translated_menu_entry(self):
        # The Generate tooltip and the settings hint point at the right-click
        # menu entry, so they must use the name that menu shows.
        for code, (_, data) in self.locales.items():
            entry = data["Generate forever"]
            for key in ('(for "Generate forever")', "Right click generate forever menu"):
                with self.subTest(locale=code, key=key):
                    self.assertIn(entry.lower(), data[key].lower())
                    self.assertNotIn("generate forever", data[key].lower())

    def test_a_new_language_may_write_the_menu_entry_in_lowercase(self):
        # Without quotes, like the English tooltip, the name is lowercase
        # inside the sentence. Dutch is an example.
        def failures(tooltip):
            raw, data = self.locales["it_IT"]
            dutch = {"Generate forever": "Voor altijd genereren",
                     '(for "Generate forever")': '(voor "Voor altijd genereren")',
                     "Right click generate forever menu": tooltip}

            class NewLanguage(LocaleFileTests):
                locales = {"xx_XX": (raw, dict(data, **dutch))}

            result = unittest.TestResult()
            NewLanguage("test_generate_forever_hints_name_the_translated_menu_entry").run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        self.assertEqual(failures("Rechtsklikmenu voor altijd genereren"), 0)
        self.assertEqual(failures('Rechtsklikmenu "Voor altijd genereren"'), 0)
        # Another name, or the English one, is still caught.
        self.assertEqual(failures("Rechtsklikmenu eindeloos genereren"), 1)
        self.assertEqual(failures("Rechtsklikmenu voor altijd genereren (generate forever)"), 1)

    def test_masked_content_choices_are_translated(self):
        # Inpaint "Masked content" radio (type="index" on both hosts).
        for code, (_, data) in self.locales.items():
            for key in ("fill", "original", "latent noise", "latent nothing"):
                with self.subTest(locale=code, key=key):
                    if (code, key) in MASKED_CONTENT_SAME:
                        self.assertEqual(data[key], key)
                    else:
                        self.assertNotEqual(data[key], key, "translate it or, if this language really spells it like "
                                                            "English, add the (locale, key) pair to "
                                                            "MASKED_CONTENT_SAME in tests/test_locales.py")
                    if key.startswith("latent"):
                        self.assertIn("latent", data[key].lower(), "keep the technical term \"latent\" in English")

    def test_a_masked_content_choice_spelled_like_english_gets_a_hint(self):
        # The failure must name the list of the exceptions.
        choices = ("fill", "original", "latent noise", "latent nothing")

        class NewLanguage(LocaleFileTests):
            locales = {"xx_XX": (b"", {key: key for key in choices})}

        result = unittest.TestResult()
        NewLanguage("test_masked_content_choices_are_translated").run(result)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), len(choices))
        for _, text in result.failures:
            self.assertIn("MASKED_CONTENT_SAME in tests/test_locales.py", text.strip().splitlines()[-1])

    def test_a_translated_latent_or_a_dropped_space_gets_a_hint(self):
        # Dutch-like values: the failure must say what is wrong with them.
        code, (raw, data) = sorted(self.locales.items())[0]

        def last_lines(name, changes):
            class EditedLocale(LocaleFileTests):
                locales = {code: (raw, dict(data, **changes))}

            result = unittest.TestResult()
            EditedLocale(name).run(result)
            self.assertEqual(result.errors, [])
            return [text.strip().splitlines()[-1] for _, text in result.failures]

        lines = last_lines("test_masked_content_choices_are_translated", {"latent noise": "verborgen ruis"})
        self.assertEqual(len(lines), 1)
        self.assertIn("keep the technical term \"latent\" in English", lines[0])
        lines = last_lines("test_values_keep_the_spaces_the_layout_needs", {
            "Time taken:": "Benodigde tijd:", "and": "en",
            "Where cleaned images are saved (dedicated folder / overwrite / copy in the same folder) is "
            "configured in": "Waar de opgeschoonde afbeeldingen komen, staat in"})
        self.assertEqual(len(lines), 3)
        for line in lines:
            self.assertIn("keep the space at the start or end of the value", line)

    def test_inpaint_padding_is_not_called_a_fill(self):
        # The padding slider sits next to the "fill" choice of Masked content.
        for code, fill, padding in (("zh_CN", "填充", "边距"), ("pl_PL", "wypełni", "padding")):
            data = self.locales[code][1]
            self.assertIn(fill, data["fill"])
            keys = [k for k in data if "masked padding" in k.lower()]
            self.assertEqual(len(keys), 17)
            for key in keys:
                with self.subTest(locale=code, key=key):
                    self.assertIn(padding, data[key].lower())
                    self.assertNotIn(fill, data[key].lower())

    def test_class_filter_hint_says_inpaint_not_fill(self):
        # Spanish "rellenar" is the "fill" choice of Masked content.
        key = "If empty, ALL classes the model produces are inpainted. Select to narrow down to specific classes."
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertIn("inpaint", data[key].lower())
        self.assertNotIn("rellen", self.locales["es_ES"][1][key])

    def test_refiner_switch_at_names_the_point_of_the_switch(self):
        # A fraction of the steps (or a sigma), not what to switch to.
        for code, word in (("es_ES", "en"), ("pl_PL", "przy"), ("ru_RU", "при")):
            data = self.locales[code][1]
            for key in ("Switch at", "Refiner switch at"):
                with self.subTest(locale=code, key=key):
                    self.assertTrue(data[key].endswith(" " + word), data[key])

    def test_choices_do_not_take_the_tooltip_of_another_control(self):
        # hints.js finds a tooltip by the text on the page, and
        # hints_i18n_patch.js adds the translated texts to it: a choice with no
        # tooltip must not read like a control that has one. "Original"
        # (Emphasis mode) / "original" (Masked content), "Keep" (existing
        # captions) / "Save" (the button), "No" (Image Browser's "Search
        # negative prompt") and "Don't" (the Checkpoint Merger's "Copy config
        # from") / "None" (any script or model menu).
        # A language that is not listed here is free to choose its word for "copy".
        copy_words = {"it_IT": "copi", "es_ES": "copi", "fr_FR": "copi", "pt_BR": "copi", "de_DE": "kopi",
                      "pl_PL": "kopi", "ru_RU": "копир", "zh_CN": "复制", "ja_JP": "コピー", "ko_KR": "복사"}
        help_text = ("What fills the region before it is redrawn. Original keeps it as it is (the usual choice). Latent "
                     "noise and latent nothing redraw it from scratch and need a denoising strength of about 0.8 or more.")
        for code, (_, data) in self.locales.items():
            for key, other in TOOLTIP_PAIRS:
                with self.subTest(locale=code, key=key):
                    self.assertNotEqual(data[key], data[other],
                                        'choose another word than for "%s": the WebUI finds a tooltip by the text on '
                                        'the page' % other)
            with self.subTest(locale=code, key="texts that name them"):
                legend = data["<b>Original</b>: the default emphasis implementation"]
                self.assertTrue(legend.startswith("<b>%s</b>" % data["Original"]), legend)
                self.assertIn(data["original"].lower(), data[help_text].lower())
            with self.subTest(locale=code, key="Don't says what is not done"):
                self.assertIn(copy_words.get(code, ""), data["Don't"].lower())

    def test_a_choice_named_like_another_control_gets_a_hint(self):
        # A script without capital letters has one natural word for "Original"
        # and "original": "'x' == 'x'" alone does not say what is wrong.
        code, (raw, data) = sorted(self.locales.items())[0]
        for key, other in TOOLTIP_PAIRS:
            class EditedLocale(LocaleFileTests):
                locales = {code: (raw, dict(data, **{key: data[other]}))}

            result = unittest.TestResult()
            EditedLocale("test_choices_do_not_take_the_tooltip_of_another_control").run(result)
            with self.subTest(key=key):
                self.assertEqual(result.errors, [])
                lines = [text.strip().splitlines()[-1] for _, text in result.failures]
                self.assertEqual(len([n for n in lines if 'choose another word than for "%s"' % other in n]), 1, lines)

    def test_listed_values_are_not_left_in_english(self):
        # Keys a locale left untranslated although it translates their siblings.
        cases = {
            "de_DE": ["Generation Info", "ADetailer steps"],
            "ja_JP": ["Variation seed", "ADetailer steps"],
            "ko_KR": ["ADetailer steps"],
            "pl_PL": ["Postprocessing"],
            "zh_CN": ["ADetailer steps"],
        }
        for code, keys in cases.items():
            for key in keys:
                with self.subTest(locale=code, key=key):
                    self.assertNotEqual(self.locales[code][1][key], key)

    def test_japanese_variation_has_one_name(self):
        # The seed and its strength are side by side, under the "Extra" checkbox.
        ja = self.locales["ja_JP"][1]
        for key in ("Variation seed", "Var. seed", "Variation strength", "Var. strength"):
            with self.subTest(key=key):
                self.assertIn(ja["Variation"], ja[key])

    def test_technical_terms_stay_english_in_listed_values(self):
        cases = [
            ("zh_CN", "Eta noise seed delta", "seed"),
            ("zh_CN", "Hide Samplers", "Sampler"),
            ("zh_CN", "Eta for k-diffusion samplers", "sampler"),
            ("zh_CN", "Reduce the high-contrast burnt-color effects (mainly for v-pred checkpoints)", "checkpoint"),
            ("ja_JP", "Hide Samplers", "Sampler"),
            ("ja_JP", "Eta for k-diffusion samplers", "sampler"),
        ]
        for code, key, term in cases:
            with self.subTest(locale=code, key=key):
                self.assertIn(term, self.locales[code][1][key])

    def test_zh_cn_uses_one_word_for_mask(self):
        # 蒙版 is the term of the core keys; 掩码 made the same concept appear twice.
        data = self.locales["zh_CN"][1]
        self.assertEqual([k for k, v in data.items() if "掩码" in v], [])
        self.assertEqual(data["Mask blur"], "蒙版模糊")
        self.assertIn("蒙版", data["Inpaint mask blur"])

    def test_negative_prompt_has_one_name_per_language(self):
        # The placeholder is the only visible name of the negative prompt box
        # (show_label=False): Forge's and A1111's start like the label.
        # ru_RU mixes "prompt" and "промпт" in many other keys and is left out.
        for code, (_, data) in self.locales.items():
            boxes = [k for k in data if re.match(r"negative prompt\n\((?:Ctrl|Press)", k, re.I)]
            self.assertEqual(len(boxes), 2)
            for key in boxes if code != "ru_RU" else ():
                with self.subTest(locale=code, key=key[:25]):
                    self.assertEqual(data[key].split("\n")[0].lower(), data["Negative prompt"].lower())
        # Spellings that made one box look like several. German "der negative
        # Prompt" and the plural "Negative Prompts" are correct.
        other_names = {
            "es_ES": r"(?i)negative prompt",
            "de_DE": r"Negative Prompt(?!s)|(?:die|dieselbe) negative Prompt\b",
            "ja_JP": r"(?i)negative prompt|ネガティブ prompt",
            "zh_CN": r"反向|负面",
            "ko_KR": r"(?i)negative 프롬프트|부정 프롬프트",
            "ru_RU": r"(?i)негативн\w* запрос",
        }
        for code, pattern in other_names.items():
            for key, value in self.locales[code][1].items():
                if "negative" in key.lower():
                    with self.subTest(locale=code, key=key[:40]):
                        self.assertNotRegex(value, pattern)

    def test_live_preview_has_one_name_per_language(self):
        # The Settings search box hides the rows without the typed text, so
        # every row must use the name in the title of the Live previews page.
        names = {
            "ko_KR": ("라이브 미리보기", "실시간"),
            "pt_BR": (r"pré-visualizaç(?:ão|ões) ao vivo", "prévia"),
            "ru_RU": (r"жив\w+ предпросмотр", "превью"),
            "fr_FR": (r"aperçus? en direct", r"aperçus? live"),
        }
        for code, (name, other_name) in names.items():
            data = self.locales[code][1]
            for title in ("Live previews", "Live Previews"):
                self.assertRegex(data[title].lower(), name)
            for key in data:
                if "live preview" in key.lower():
                    with self.subTest(locale=code, key=key[:45]):
                        self.assertRegex(data[key].lower(), name)
                        self.assertNotRegex(data[key].lower(), other_name)
        # Rows of the same page that only say "preview": A1111's, then Forge's.
        rows = ("Show previews of all images generated in a batch as a grid", "Progressbar and preview update period",
                "Show previews of all images in a batch as a grid", "Progress Bar and Preview update interval")
        for code, name, other_name in (("pt_BR", "pré-visualizaç", "prévia"), ("ru_RU", "предпросмотр", "превью")):
            for key in rows:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn(name, self.locales[code][1][key].lower())
                    self.assertNotIn(other_name, self.locales[code][1][key].lower())

    def test_preset_has_one_name_per_language(self):
        # The languages that translate the word. user_presets.json is a file.
        note = 'Use "Reload UI" to refresh the main Preset dropdown'
        for code in ("zh_CN", "ja_JP", "ru_RU", "ko_KR"):
            data = self.locales[code][1]
            keys = [k for k in data if "preset" in k.lower()]
            self.assertGreater(len(keys), 30)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertNotIn("preset", data[key].replace("user_presets.json", "").lower())
            # The dropdown of the top bar, as the bar calls it.
            with self.subTest(locale=code, key="note"):
                self.assertIn(data["UI Preset"], data[note])

    def test_quicksettings_have_one_name_per_language(self):
        # The help of some settings says to pin them to the Quicksettings: the
        # Settings search box must find the list under that name.
        for code, (_, data) in self.locales.items():
            keys = [k for k in data if "quicksettings" in k.lower()]
            self.assertGreaterEqual(len(keys), 5)
            for key in keys if code in UNDECLINED_NAMES else ():
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn(data["Quicksettings"], data[key])
        self.assertEqual(self.locales["zh_CN"][1]["Quicksettings"], "快速设置")

    def test_face_restoration_and_emphasis_have_one_name_per_language(self):
        # Two A1111 settings about one feature must be found with one word.
        gfpgan = "Restore low quality faces using GFPGAN neural network"
        third_party = "(will use a third-party model on generation result to reconstruct faces)"
        faces = {
            "de_DE": ("gesichtsrestauration", "wiederherstellung", ("Move the model to CPU after restoration",)),
            "ja_JP": ("顔復元", "修復", (gfpgan,)),
            "es_ES": ("restauración de rostros", r"\bcaras?\b", (gfpgan, third_party)),
        }
        for code, (name, other_name, notes) in faces.items():
            data = self.locales[code][1]
            keys = [k for k in data if "face restoration" in k.lower()]
            self.assertGreaterEqual(len(keys), 7)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn(name, data[key].lower())
            for key in keys + list(notes):
                with self.subTest(locale=code, key=key[:45], other_name=other_name):
                    self.assertNotRegex(data[key].lower(), other_name)
        # Left out: "Class-guard emphasis" is an ADetailer slider, and "Emphasis"
        # alone is the field of the generation parameters ("Nacisk" in Polish).
        emphasis = {"de_DE": ("beton", "gewichtung"), "pl_PL": ("emphasis", "wzmocnieni"),
                    "ru_RU": ("emphasis", "усилени"), "ko_KR": ("emphasis", "강조(?!된)")}
        for code, (name, other_name) in emphasis.items():
            data = self.locales[code][1]
            keys = [k for k in data if "emphasis" in k.lower() and k != "Emphasis" and "class-guard" not in k.lower()]
            self.assertEqual(len(keys), 9)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn(name, data[key].lower())
                    self.assertNotRegex(data[key].lower(), other_name)

    def test_chinese_tab_has_one_name(self):
        zh = self.locales["zh_CN"][1]
        self.assertEqual([k for k, v in zh.items() if "选项卡" in v], [])
        for key in ("UI tab order", "Hidden UI tabs"):
            self.assertIn("标签页", zh[key])

    def test_chinese_gallery_has_one_name(self):
        # Searching Settings for the name of the "Gallery" page finds them all.
        zh = self.locales["zh_CN"][1]
        self.assertEqual([k for k, v in zh.items() if "图库" in v], [])
        for key in ("Gallery", "There is no image in gallery to save as a preview.",
                    "Do not append DetectMap to output Gallery", "Show detection previews in the results gallery",
                    "Show processed references in gallery"):
            with self.subTest(key=key):
                self.assertIn("画廊", zh[key])

    def test_italian_spanish_and_polish_tab_has_one_name(self):
        # Some of these settings are next to each other, and the Settings
        # search box only finds the rows with the typed word.
        keys = [k for k in self.locales["it_IT"][1] if re.search(r"(?i)\btabs?\b", k)]
        self.assertGreater(len(keys), 130)
        for code in ("it_IT", "es_ES"):
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertNotRegex(self.locales[code][1][key], r"(?i)\btabs?\b")
        # Polish: "karta" is also a model card of the Extra Networks, so only
        # the tabs of that page are called "zakładka".
        pl = self.locales["pl_PL"][1]
        extra_networks = [k for k in keys if k.lower() == "extra networks tab order" or "tab names" in k]
        self.assertEqual(len(extra_networks), 5)
        for key in keys:
            with self.subTest(locale="pl_PL", key=key[:45]):
                if key in extra_networks:
                    self.assertIn("zakład", pl[key].lower())
                    self.assertNotIn("kart", pl[key].lower())
                else:
                    self.assertNotIn("zakład", pl[key].lower())

    def test_postprocessing_has_one_name_per_language(self):
        # The title of the Settings page and its rows.
        names = {"ja_JP": ("後処理", "ポストプロセ"), "pl_PL": ("przetwarzani[ea] końcow", "postproces"),
                 "es_ES": ("postprocesado", "post-procesado")}
        for code, (name, other_name) in names.items():
            data = self.locales[code][1]
            keys = [k for k in data if "postprocessing" in k.lower()]
            self.assertEqual(len(keys), 8)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertRegex(data[key].lower(), name)
                    self.assertNotIn(other_name, data[key].lower())

    def test_token_merging_stays_english(self):
        # Three A1111 settings in a row are about it.
        for code, (_, data) in self.locales.items():
            keys = [k for k in data if "token merging" in k.lower()]
            self.assertGreaterEqual(len(keys), 12)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn("token merging", data[key].lower())

    def test_attention_stays_english_when_it_is_the_mechanism(self):
        # Not in "pay more attention to the prompt" and in the "ATTENTION:" of
        # a warning, which are common words.
        for code, (_, data) in self.locales.items():
            keys = [k for k in data if "attention" in k.lower() and not re.search("attention to |ATTENTION:", k)]
            self.assertGreaterEqual(len(keys), 21)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn("attention", data[key].lower())

    def test_token_merging_ratio_has_one_name(self):
        # Rows next to each other in Settings, and the help line below them.
        for code, (name, other_name) in {"es_ES": ("ratio", "proporción"), "ru_RU": ("коэффициент", "соотношени")}.items():
            data = self.locales[code][1]
            keys = [k for k in data if "token merging ratio" in k.lower() or "overrides base ratio" in k]
            self.assertGreaterEqual(len(keys), 10)
            for key in keys:
                with self.subTest(locale=code, key=key):
                    self.assertIn(name, data[key].lower())
                    self.assertNotIn(other_name, data[key].lower())

    def test_german_gamepad_repeat_period_is_not_called_a_rate(self):
        # The number is a pause in ms: a higher one scrolls more slowly.
        for key in ("[Lightbox]: gamepad repeat period", "Full page image viewer: gamepad repeat period"):
            with self.subTest(key=key):
                self.assertIn("Wiederholintervall", self.locales["de_DE"][1][key])
                self.assertNotIn("rate", self.locales["de_DE"][1][key].lower())

    def test_japanese_gamepad_repeat_period_is_an_interval(self):
        # The pause between two images, not how long the repetition lasts.
        for key in ("[Lightbox]: gamepad repeat period", "Full page image viewer: gamepad repeat period"):
            with self.subTest(key=key):
                self.assertIn("間隔", self.locales["ja_JP"][1][key])
                self.assertNotIn("期間", self.locales["ja_JP"][1][key])

    def test_img2img_batch_results_limit_counts_images(self):
        # The same setting on the two hosts: both cut the list of results to N
        # images, whatever the batch size, although Forge writes "N batch of".
        for code in sorted(UNDECLINED_NAMES):
            data = self.locales[code][1]
            with self.subTest(locale=code):
                self.assertEqual(data["Show the first N batch of img2img results in UI"],
                                 data["Show the first N batch img2img results in UI"])

    def test_extension_also_fits_a_file_type(self):
        # One key for the header of the extension tables and, in Forge's Saving
        # Videos settings, for the label of mp4 / mkv: the word for an add-on
        # alone is wrong there, the word for a file suffix alone in the tables.
        for code, (word, add_on, suffix) in {"ja_JP": ("拡張", "機能", "拡張子"), "ko_KR": ("확장", "기능", "확장자")}.items():
            value = self.locales[code][1]["Extension"]
            with self.subTest(locale=code):
                self.assertIn(word, value)
                self.assertEqual(add_on in value, suffix in value, value)

    def test_grid_stays_english_in_german_spanish_and_portuguese(self):
        # "Rasterbilder" are bitmap images, not the grid of the gallery.
        for code in ("de_DE", "es_ES", "pt_BR"):
            data = self.locales[code][1]
            keys = [k for k in data if re.search(r"(?i)\bgrids?\b", k)]
            self.assertGreaterEqual(len(keys), 42)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn("grid", data[key].lower())

    def test_italian_canvas_has_one_name(self):
        data = self.locales["it_IT"][1]
        for key in ("Generate Canvas", "0 for Blank Canvas"):
            with self.subTest(key=key):
                self.assertIn("canvas", data[key].lower())
        self.assertEqual([k for k, v in data.items() if re.search(r"(?i)\btel[ae]\b", v)], [])

    def test_controlnet_canvas_has_one_name(self):
        # Forge's ControlNet unit: with the "Region" type the canvas editor
        # stays next to the "Open New Canvas" box. A language that translates
        # the word (ja, ko, zh) does it in both.
        for code, (_, data) in self.locales.items():
            if "canvas" not in data["Create New Canvas"].lower():
                continue
            for key in ("Generate Canvas", "0 for Blank Canvas", "Open New Canvas", "Open new canvas",
                        "New Canvas Width", "New Canvas Height"):
                with self.subTest(locale=code, key=key):
                    self.assertIn("canvas", data[key].lower())

    def test_color_correction_matches_the_results_to_the_original_colors(self):
        # The results change, the original colors are the reference. The object
        # of "anpassen" and "dopasować" is the thing that changes. Forge spells
        # the setting without the final period, A1111 with it.
        key = "Apply color correction to img2img results to match original colors"
        for code, goal in {"de_DE": "zu den Originalfarben passen", "pl_PL": "je do oryginalnych kolorów"}.items():
            data = self.locales[code][1]
            for text in (key, key + "."):
                with self.subTest(locale=code, key=text[-7:]):
                    self.assertIn(goal, data[text])
            with self.subTest(locale=code, key="both"):
                self.assertEqual(data[key] + ".", data[key + "."])

    def test_new_canvas_size_is_the_size_of_a_new_canvas(self):
        # The two sliders of ControlNet's "Open New Canvas" box: its button
        # puts a new black canvas in, it does not resize the open one.
        for code, name in {"es_ES": "del nuevo canvas", "fr_FR": "du nouveau canvas", "de_DE": "des neuen Canvas"}.items():
            for key in ("New Canvas Width", "New Canvas Height"):
                with self.subTest(locale=code, key=key):
                    self.assertIn(name, self.locales[code][1][key])

    def test_dense_timestep_is_named_like_the_last_one(self):
        # Two sliders side by side in Forge's RadialAttention, "Dense Block"
        # is just above them.
        for code, block in {"it_IT": "Blocco Denso", "es_ES": "Bloque denso", "fr_FR": "Bloc dense", "de_DE": "Dense Block",
                            "zh_CN": "Dense Block", "ja_JP": "Dense Block", "pt_BR": "Bloco Denso", "ru_RU": "Плотный блок",
                            "ko_KR": "Dense Block", "pl_PL": "Blok gęsty"}.items():
            data = self.locales[code][1]
            with self.subTest(locale=code):
                self.assertIn(data["Dense Timestep"].lower(), data["Last Dense Timestep"].lower())
            with self.subTest(locale=code, key="Dense Block"):
                self.assertEqual(data["Dense Block"], block)

    def test_discoloration_is_not_called_a_loss_of_color(self):
        # Forge's PiD: "Color Correction" brings back any shifted color, a
        # yellow cast or too much saturation as well as a faded picture.
        for code, (colors, loss) in {"it_IT": ("colori", "scolor"), "es_ES": ("colores", "decolor"),
                                     "fr_FR": ("couleurs", "décolor"), "pt_BR": ("cores", "descolor")}.items():
            text = self.locales[code][1]["(fix discoloration issue)"]
            with self.subTest(locale=code):
                self.assertIn(colors, text)
                self.assertNotIn(loss, text)

    def test_input_clip_is_a_video_not_the_clip_model(self):
        # Forge's Extras > Single Video. In these languages "Clip" in Latin
        # letters is only the model, as in "Save Checkpoint (UNet + Clip + VAE)".
        for code, video in {"zh_CN": "视频", "ja_JP": "動画", "ru_RU": "видео", "ko_KR": "비디오"}.items():
            data = self.locales[code][1]
            with self.subTest(locale=code):
                self.assertIn(video, data["Input Clip"])
                self.assertIn(video, data["Single Video"])
                self.assertNotIn("clip", data["Input Clip"].lower())

    def test_common_words_of_settings_are_translated(self):
        for code, (_, data) in self.locales.items():
            # Forge and A1111 spell the same check box in two ways.
            with self.subTest(locale=code, key="Profile Memory"):
                self.assertEqual(data["Profile Memory"].lower(), data["Profile memory"].lower())
                self.assertNotEqual(data["Profile Memory"], "Profile Memory")
                if code in UNDECLINED_NAMES:
                    self.assertNotRegex(data["Profile Memory"], r"(?i)(?<![a-z])(profile|memory)(?![a-z])")
            with self.subTest(locale=code, key="Profile Filename"):
                self.assertEqual(data["Profile Filename"].lower(), data["Profile filename"].lower())
                self.assertNotEqual(data["Profile Filename"], "Profile Filename")
                if code in UNDECLINED_NAMES:
                    self.assertNotRegex(data["Profile Filename"], r"(?i)(?<![a-z])(profile|filename)(?![a-z])")
            with self.subTest(locale=code, key="Token Merging - No Random"):
                self.assertNotEqual(data["Token Merging - No Random"], "Token Merging - No Random")
                if code in UNDECLINED_NAMES:
                    self.assertNotIn("no random", data["Token Merging - No Random"].lower())
            # These translate "Upscale", so the settings page too. The others may
            # keep "Upscaling" in English, whatever they do with "Upscale".
            if code in ("zh_CN", "ja_JP", "ko_KR"):
                with self.subTest(locale=code, key="Upscaling"):
                    self.assertNotEqual(data["Upscaling"], "Upscaling")

    def test_area_as_a_measure_has_one_name(self):
        # A1111's "Auto-sized crop": "Maximize area" picks the largest width x
        # height between the two bounds, it is not about a zone of the image.
        # Same for ADetailer, which sorts and filters the masks by their size
        # (a hint names the choice "Area"), and for Anima's megapixels.
        for code, area in {"it_IT": "area", "es_ES": "área", "fr_FR": "surface", "de_DE": "fläche", "zh_CN": "面积",
                           "ja_JP": "面積", "pt_BR": "área", "ru_RU": "площад", "ko_KR": "면적", "pl_PL": "powierzchni"}.items():
            for key in ("Area lower bound", "Area upper bound", "Maximize area", "Area",
                        "Method to filter top k masks by (confidence or area)",
                        "What 'Mask only the top k' ranks the detections by: their area or their confidence.",
                        "Mask min area ratio", "Mask max area ratio", "Area (large to small)",
                        "Area (small to large)", "Dynamic denoise by area",
                        "Reference area for v2 and SnapRef (1.0 MP ≈ 1024 × 1024)"):
                with self.subTest(locale=code, key=key):
                    self.assertIn(area, self.locales[code][1][key].lower())

    def test_loopback_loops_have_one_name(self):
        # Script > Loopback: A1111's tooltips speak of what the slider counts.
        for code, name in {"it_IT": "Cicli", "es_ES": "Ciclos", "pt_BR": "Ciclos"}.items():
            data = self.locales[code][1]
            with self.subTest(locale=code, key="Loops"):
                self.assertEqual(data["Loops"], name)
            for start in ("How many times to process an image.", "Performs img2img processing multiple times.",
                          "The denoising strength for the final loop", LOOPBACK_CURVE):
                key = next(k for k in data if k.startswith(start))
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn("cicl", data[key].lower())

    def test_accordion_has_one_name_per_language(self):
        # The stem is enough: Polish and Russian decline the word.
        for code, stem in {"it_IT": "fisarmonic", "es_ES": "acorde", "fr_FR": "accordéon", "de_DE": "akkordeon",
                           "zh_CN": "折叠面板", "ja_JP": "アコーディオン", "pt_BR": "acorde", "ru_RU": "аккордеон",
                           "ko_KR": "아코디언", "pl_PL": "akordeon"}.items():
            data = self.locales[code][1]
            # ADetailer's long note is a sentence about its own panel.
            keys = [k for k in data if "accordion" in k.lower() and not k.startswith("(When enabled, ADetailer")]
            self.assertGreaterEqual(len(keys), 11)
            for key in keys:
                with self.subTest(locale=code, key=key):
                    self.assertIn(stem, data[key].lower())

    def test_italian_video_loop_setting_is_a_sentence(self):
        # Who repeats needs its preposition: "Fai ripetere X al lettore video".
        text = self.locales["it_IT"][1]["Make the video player loop the playback"]
        self.assertIn("al lettore video", text)
        self.assertNotIn("ripetere il", text)

    def test_autodetect_and_spellcheck_are_translated(self):
        for code, (_, data) in self.locales.items():
            for key, word in (("(-1 for autodetect; 0 for the same as batch size)", "autodetect"),
                              ("-1 for autodetect; 0 for the same as batch size", "autodetect"),
                              ("Disable auto-correct / spellcheck for prompt fields", "spellcheck")):
                with self.subTest(locale=code, key=key):
                    self.assertNotEqual(data[key], key)
                    if code in UNDECLINED_NAMES:
                        self.assertNotRegex(data[key], r"(?i)(?<![a-z])%s(?![a-z])" % word)

    def test_common_words_of_help_lines_are_translated(self):
        # Their twins of the other host, or the name of the tab, always were.
        words = {"tileable": ("(produce a tileable image)", "produce a tileable image"),
                 "deprecation": ("Show gradio deprecation warnings in console",),
                 "training": ("(e.g. training output directory)", "e.g. training output directory",
                              *(k for k in self.locales["it_IT"][1] if k.startswith((
                                  "How fast should training go.", "This regular expression will be used extract",
                                  "Train an embedding or Hypernetwork"))))}
        self.assertEqual(len(words["training"]), 5)
        for code, (_, data) in self.locales.items():
            for word, keys in words.items():
                if word == data["Training"].lower():
                    continue  # German: the same word.
                for key in keys:
                    with self.subTest(locale=code, key=key[:45], word=word):
                        self.assertNotEqual(data[key], key)
                        if code in UNDECLINED_NAMES:
                            self.assertNotRegex(data[key], r"(?i)(?<![a-z])%s(?![a-z])" % word)
        for code in ("ja_JP", "ko_KR"):
            for key in ("(do both positive and negative denoising in the same batch ; increase speed & VRAM usage)",
                        "append to positive prompt along with Lora",
                        "[Lumina] Positive Template", "[Lumina] Negative Template"):
                with self.subTest(locale=code, key=key):
                    self.assertNotRegex(self.locales[code][1][key], "(?i)positive|negative")
        for key in words["training"][:2]:
            with self.subTest(locale="ja_JP", key=key):
                self.assertIn("学習", self.locales["ja_JP"][1][key])

    def test_dropdown_top_and_aesthetic_score_are_translated(self):
        # Their twins always were. "Dropdown" is also a German word, and the
        # languages that keep both "Crop-Top" and "Crop-Left" are consistent.
        for code in ("it_IT", "es_ES", "fr_FR", "pt_BR", "pl_PL"):
            for key, value in self.locales[code][1].items():
                with self.subTest(locale=code, key=key[:45], word="dropdown"):
                    self.assertNotRegex(value, "(?i)dropdown")
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code, word="Crop"):
                self.assertEqual("Crop-Top" in data["[SDXL] Crop-Top Coordinate"],
                                 "Crop-Left" in data["[SDXL] Crop-Left Coordinate"],
                                 "translate both coordinates or neither")
            for key in ("[SDXL] High Aesthetic Score", "[SDXL] Low Aesthetic Score",
                        "SDXL high aesthetic score", "SDXL low aesthetic score"):
                with self.subTest(locale=code, key=key):
                    self.assertNotEqual(data[key], key)
                    if code in UNDECLINED_NAMES:
                        self.assertNotIn("aesthetic score", data[key].lower())

    def test_large_image_copy_is_saved_when_a_limit_is_exceeded(self):
        # Forge Neo: the English text says the opposite of what the code does,
        # which saves the JPG copy of the images above one of the limits.
        exceeded = {"it_IT": "superat", "es_ES": "supera", "fr_FR": "dépass", "de_DE": "überschritt", "zh_CN": "超过",
                    "ja_JP": "超え", "pt_BR": "ultrapass", "ru_RU": "превыш", "ko_KR": "초과", "pl_PL": "przekrocz"}
        key = "if the following limits are met"
        for code, word in exceeded.items():
            with self.subTest(locale=code):
                self.assertIn(word, self.locales[code][1][key])
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code, key="(%s)" % key):
                self.assertIn(data["(%s)" % key], ("(%s)" % data[key], "（%s）" % data[key]))

    def test_portuguese_threshold_is_not_called_a_limit(self):
        # "limite" is the word for "limit": "Limite de Cache" read as the
        # maximum size of the cache.
        pt = self.locales["pt_BR"][1]
        keys = [k for k in pt if "threshold" in k.lower()]
        self.assertGreaterEqual(len(keys), 35)
        for key in keys:
            with self.subTest(key=key[:45]):
                self.assertIn("limiar", pt[key].lower())
                self.assertNotIn("limite", pt[key].lower())

    def test_portuguese_input_has_one_name(self):
        # "Input", "Input directory" and thirty more keys say "entrada".
        # Italian keeps "input" everywhere. Tags hold a real <input>.
        data = self.locales["pt_BR"][1]
        self.assertEqual(data["Input"], "Entrada")
        for key, value in data.items():
            with self.subTest(key=key[:45]):
                self.assertNotRegex(re.sub(r"<[^>]*>", "", value), r"(?i)\binputs?\b")
        for key in ("For image inputs in Extras and PNG Info, remove the current image when dragging another image over it",
                    "(allow you to drag-and-drop images onto the input similar to AUTOMATIC1111 behavior)",
                    "allow you to drag-and-drop images onto the input similar to AUTOMATIC1111 behavior",
                    "List of prompt inputs", "Upload prompt inputs"):
            with self.subTest(key=key[:45]):
                self.assertRegex(data[key], r"\bentradas?\b")

    def test_portuguese_tab_order_settings_speak_of_several_tabs(self):
        # Both settings sort a list of tabs; "da Aba Extra Networks" reads as
        # the place of that single tab, which is what "UI tab order" sets.
        data = self.locales["pt_BR"][1]
        for name, keys in (("Extra Networks", ("Extra Networks Tab Order", "Extra networks tab order")),
                           ("UI", ("UI Tab Order", "UI tab order"))):
            for key in keys:
                with self.subTest(key=key):
                    self.assertRegex(data[key], r"^Ordem das Abas d[ae] " + name + "$")

    def test_prompt_styles_have_one_name_per_language(self):
        # Tags, folder names and the name of an extension stay as they are.
        # "style" is also a French and a Polish word: those two are left out, and
        # so is a language that is not listed here (it may be its word too).
        for code in ("it_IT", "es_ES", "de_DE", "pt_BR", "ru_RU", "zh_CN", "ja_JP", "ko_KR"):
            for key, value in self.locales[code][1].items():
                text = re.sub(r"<[^>]*>|style-vars|Subfolder=style|models/Lora/style", "", value)
                with self.subTest(locale=code, key=key[:45]):
                    self.assertNotRegex(text, r"(?i)(?<![a-z])styles?(?![a-z])")

    def test_tile_has_one_name_per_language(self):
        # Upscaling tiles. "Tiling" and "tileable" are about seamless pictures,
        # Hypertile is a proper name.
        other_names = {"pl_PL": r"(?i)kafel", "de_DE": r"(?i)kachel", "ja_JP": r"(?i)(?<!hyper)tile",
                       "fr_FR": r"(?i)(?<![a-z])tile[sd]?(?![a-z])", "ko_KR": r"(?i)(?<!hyper)tile",
                       "ru_RU": r"(?i)(?<!hyper)tile"}
        for code, pattern in other_names.items():
            data = self.locales[code][1]
            # Not every "tiled": "an image that can be tiled" is a seamless one.
            keys = [k for k in data if re.search(r"(?i)\btiles?\b|\btiled upscaling\b|\balways tiled\b", k)]
            self.assertGreater(len(keys), 20)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertNotRegex(data[key], pattern)

    def test_pass_and_preprocessor_have_one_name_in_chinese_and_japanese(self):
        # 遍 and パス name the passes of Hires. fix, プリプロセッサ the menu that
        # the ControlNet note speaks of.
        for code, pattern in (("zh_CN", r"(?i)(?<![a-z])pass(?:es)?(?![a-z])"),
                              ("ja_JP", r"(?i)(?<![a-z])(?:pass(?:es)?|preprocessors?)(?![a-z])")):
            for key, value in self.locales[code][1].items():
                with self.subTest(locale=code, key=key[:45]):
                    self.assertNotRegex(value, pattern)

    def test_preprocessor_stays_english_where_its_menu_does(self):
        # ControlNet's menu is called "Preprocessor": where a language keeps the
        # name, ADetailer's tooltip and the other texts use it too. "Mask
        # Preprocessing" is another word and is translated.
        for code, (_, data) in self.locales.items():
            if data["Preprocessor"] != "Preprocessor":
                continue
            keys = [k for k in data if re.search(r"(?i)\bpreprocessor\b", k)]
            self.assertGreaterEqual(len(keys), 6)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertRegex(data[key], r"(?i)preprocessor(?!e\b)")

    def test_model_cards_have_one_name_in_italian_and_portuguese(self):
        # Civitai Helper speaks of the cards of Extra Networks; "scheda" is
        # the Italian name of the tabs.
        for code in ("it_IT", "pt_BR"):
            data = self.locales[code][1]
            keys = [k for k in data if "model cards" in k or "Extra Networks cards" in k]
            self.assertEqual(len(keys), 6)
            for key in keys:
                with self.subTest(locale=code, key=key):
                    self.assertRegex(data[key].lower(), r"\bcards?\b")
                    self.assertNotRegex(data[key].lower(), "sched[ae]|cart(?:ão|ões)")

    def test_image_browser_ranking_is_a_grade_not_a_leaderboard(self):
        # Image Browser's ranking is a grade from 1 to 5 given to one image:
        # several images can have the same one. The words refused here mean a
        # position in a list. "Rating" (Booru Tags Gacha) is another setting
        # and must not get the same name.
        keys = ("Current ranking", "Maximum ranking", "Minimum ranking", "Ranking filter", "Ranking Filter",
                "Reapply ranking after moving files", "Rebuild ranking from exif info", "Set ranking to", "ranking",
                "Ranking", "Save ranking in image's pnginfo", "Ranking Bar")
        self.assertEqual(sorted(keys), sorted(k for k in self.locales["it_IT"][1] if "ranking" in k.lower()))
        names = {"it_IT": ("valutazione", "classific"), "fr_FR": ("note", "classement"), "ko_KR": ("평점", "순위"),
                 "ja_JP": ("評価", "ランキング"), "pl_PL": ("ocen", "ranking")}
        for code, (name, position) in names.items():
            data = self.locales[code][1]
            for key in keys:
                with self.subTest(locale=code, key=key):
                    self.assertIn(name, data[key].lower())
                    self.assertNotIn(position, data[key].lower())
            with self.subTest(locale=code, key="Rating"):
                self.assertNotIn(name, data["Rating"].lower())

    def test_image_browser_zero_entries_button_is_translated(self):
        # It drops from the cache the images whose values are all 0; ja and ko
        # use the word they have for the other entries.
        words = {"ja_JP": "項目", "ko_KR": "항목"}
        for code, (_, data) in self.locales.items():
            value = data["Delete 0-entries from exif cache"]
            with self.subTest(locale=code):
                self.assertNotEqual(value, "Delete 0-entries from exif cache")
                if code in UNDECLINED_NAMES:
                    self.assertNotIn("entries", value.lower())
                self.assertIn("0", value)
                self.assertIn(words.get(code, ""), value)

    def test_hash_is_translated_where_its_language_translates_it(self):
        # "by-hash" is part of an address of Civitai's API.
        for code in ("ja_JP", "ko_KR", "ru_RU", "zh_CN"):
            data = self.locales[code][1]
            keys = [k for k in data if re.search(r"(?i)(?<![a-z-])hash(?:es)?(?![a-z])", k)]
            self.assertGreater(len(keys), 15)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertNotRegex(data[key].replace("by-hash", ""), "(?i)hash")

    def test_interrogate_ranks_are_scores_not_positions(self):
        # A1111 writes the confidence next to the tag, as in (1girl:0.987).
        names = {"it_IT": ("punteggio", "posizion"), "es_ES": ("puntuación", "posici"), "fr_FR": ("score", "rang"),
                 "de_DE": ("score", "rang"), "zh_CN": ("分数", "排名"), "ja_JP": ("スコア", "順位"),
                 "pt_BR": ("pontuação", "posiç"), "ru_RU": ("оценк", "ранг"), "ko_KR": ("점수", "순위"),
                 "pl_PL": ("punktacj", "rang")}
        for code, (score, position) in names.items():
            value = self.locales[code][1]["Include ranks of model tags matches in results."].lower()
            with self.subTest(locale=code):
                self.assertIn(score, value)
                self.assertNotIn(position, value)

    def test_resize_by_is_not_just_resize(self):
        # "Resize to" and "Resize by" are two tabs side by side in img2img.
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertEqual(len({data["Resize"], data["Resize to"], data["Resize by"]}), 3)

    def test_chinese_restoration_and_hidden_directories_keep_their_meaning(self):
        # 恢复 is to resume or recover (backups, configurations): restoring
        # faces is 修复. The hidden directories hold the networks, they are
        # not the place where the networks get shown.
        zh = self.locales["zh_CN"][1]
        self.assertIn("修复", zh["Face restoration"])
        self.assertIn("修复", zh["Move the model to CPU after restoration"])
        self.assertNotIn("恢复", zh["Move the model to CPU after restoration"])
        self.assertIn("隐藏目录中的", zh["Show the Extra Networks in hidden directories"])

    def test_chinese_denoising_tooltip_says_how_much_is_ignored(self):
        # "How little respect": a high value keeps less of the image, not more.
        zh = self.locales["zh_CN"][1]
        text, = [value for key, value in zh.items() if key.startswith("Determines how little respect")]
        first = text.split("。")[0]
        self.assertIn("忽略", first)
        self.assertNotIn("保留", first)

    def test_chinese_token_wrap_help_speaks_of_room(self):
        # The text moves on when the chunk has no room for it (放不下), not
        # when it does not suit the chunk (不适合). Same option on both hosts.
        zh = self.locales["zh_CN"][1]
        forge = ("for prompts shorter than the threshold, move them to the next chunk of 75 tokens "
                 "if they do not fit inside the current chunk")
        a1111 = ("in tokens - for texts shorter than specified, if they don't fit into 75 token limit, "
                 "move them to the next 75 token chunk")
        for key in (forge, "(%s)" % forge, "(%s)" % a1111):
            with self.subTest(key=key):
                self.assertRegex(zh[key], "放不[下进]")
                self.assertNotIn("不适合", zh[key])

    def test_adetailer_denoising_is_named_like_the_main_slider(self):
        # Both sliders are on the page, and both names in the X/Y/Z menu.
        other_word = {"zh_CN": "去噪", "ja_JP": "デノイ", "ko_KR": "디노이", "pl_PL": "odszum", "fr_FR": "débruit",
                      "ru_RU": r"денойз|сил\w* denois", "it_IT": "intensità (?:di )?denoise", "es_ES": "intensidad de denoise",
                      "pt_BR": "intensidade de denoise", "de_DE": "denoise-stärke"}
        label = "Inpaint denoising strength"
        quoted_in = ("(Smaller areas get higher denoising", "Pick a LoRA and a few words for each subject")
        starts = quoted_in + (label, "[ADetailer] " + label, "Dynamic denoise by area", "Scales this tab's denoise",
                              "Power scaling for dynamic denoise strength", "(When enabled, ADetailer's tab settings",
                              "What fills the region before it is redrawn")
        for code, word in other_word.items():
            data = self.locales[code][1]
            self.assertIn("denoising", data["Denoising strength"].lower())
            keys = [k for k in data if k.startswith(starts)]
            self.assertEqual(len(keys), 23)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertRegex(data[key].lower(), "denois(?:e|ing)")
                    self.assertNotRegex(data[key].lower(), word)
                    if label in key and not key.startswith(quoted_in):
                        self.assertIn("denoising", data[key].lower())
                    if key.startswith(quoted_in):
                        self.assertIn(data[label], data[key])
                    if key.startswith("What fills the region"):
                        self.assertIn("denoising", data[key].lower())

    def test_adetailer_cfg_scale_is_named_like_the_main_slider(self):
        # The hyphens of the German "Decode-CFG-Scale" make no other name.
        def plain(text):
            return text.lower().replace("-", " ")

        label = "Use separate CFG scale"
        for code, (_, data) in self.locales.items():
            keys = [k for k in data if "cfg scale" in k.lower()]
            self.assertGreaterEqual(len(keys), 31)
            for key in keys:
                with self.subTest(locale=code, key=key[:45]):
                    self.assertIn(plain(data["CFG scale"]) if code in UNDECLINED_NAMES else "cfg", plain(data[key]))
            with self.subTest(locale=code, quoted=label):
                self.assertIn(data[label], data["The CFG scale of the detailer pass, with %s on." % label])

    def test_french_and_russian_denoising_strength_has_one_name(self):
        # French had four names for it, Russian two ("Сила" in ADetailer).
        label = "Inpaint denoising strength"
        fr, ru = self.locales["fr_FR"][1], self.locales["ru_RU"][1]
        named = ("Denoising", "Denoising strength", "Denoising Strength", "(denoising strength)", label,
                 "Denoising strength curve", "Denoising Strength Curve", "Final denoising strength",
                 "Final Denoising Strength", LOOPBACK_CURVE, "Power scaling for dynamic denoise strength based on bounding box size")
        starts = ("[ADetailer] " + label, "(0 = disabled (default); should be lower than denoising strength)",
                  "Fill the masked areas with", "The denoising strength for the final loop", "Skews whether partially masked",
                  "This may need to be adjusted depending on the Schedule bias", "Recommended settings: Sampling Steps",
                  "What fills the region before it is redrawn", "(Smaller areas get higher denoising",
                  "Pick a LoRA and a few words for each subject")
        keys = [k for k in fr if k in named or k.startswith(starts) and "denois" in k.lower()]
        self.assertEqual(len(keys), len(named) + 15 + 10)
        for key in keys:
            with self.subTest(locale="fr_FR", key=key[:50]):
                self.assertIn("intensité de denoising", fr[key].lower())
        self.assertTrue(ru["Denoising strength"].startswith("Интенсивность denoising"))
        for key in [k for k in ru if label in k]:
            with self.subTest(locale="ru_RU", key=key[:50]):
                self.assertIn("Интенсивность denoising inpaint", ru[key])
                self.assertNotIn("Сила denoise", ru[key])
        with self.subTest(locale="ru_RU", key="What fills the region"):
            (value,) = [v for k, v in ru.items() if k.startswith("What fills the region before it is redrawn")]
            self.assertIn(ru[label], value)

    def test_language_picker_labels_are_translated(self):
        with open(FLAGS_JS, encoding="utf-8") as f:
            js = f.read()
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertIn("English", data)
                self.assertIn("Language", data)
                english = data["English"]
                self.assertRegex(js, r'"%s"\s*:\s*"uk"' % re.escape(english))

    def test_no_value_is_another_key_with_a_different_translation(self):
        # localization.js translates a node each time it is processed, so a
        # value that is itself a key flips to that key's translation on the
        # next pass, and the title patch skips such a title altogether.
        for code, (_, data) in self.locales.items():
            for key, value in data.items():
                if value != key and value in data and data[value] != value:
                    with self.subTest(locale=code, key=key):
                        self.fail("%r -> %r -> %r" % (key, value, data[value]))

    def test_controlnet_region_suffix_uses_the_region_choice(self):
        # Forge ControlNet active_units.js appends "[<Control Type value>]" to
        # the unit tab; the value is the English choice, so the bracketed
        # form needs its own key, worded like the translated radio choice.
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertIn("[Region]", data)
                self.assertEqual(data["[Region]"], "[%s]" % data["Region"])

    def test_controlnet_unit_tabs_are_translated(self):
        # Forge builds f"ControlNet Unit {i + 1}" for each unit; the "Number of
        # ControlNet Units" slider goes up to 5. A new language may spell "Unit"
        # like English.
        for code, (_, data) in self.locales.items():
            for n in range(1, 6):
                key = "ControlNet Unit %d" % n
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    if code in UNDECLINED_NAMES:
                        self.assertNotEqual(data[key], key)
                    self.assertIn("ControlNet", data[key])
                    self.assertIn(str(n), data[key])
                    self.assertEqual(data[key], data["ControlNet Unit 1"].replace("1", str(n)))

    def test_every_adetailer_tab_has_its_enable_and_paste_keys(self):
        # ADetailer builds these labels with ordinal(n) for every tab up to
        # its "Max tabs" slider maximum (15); adetailer_ordinal_i18n.js only
        # handles a trailing ordinal, so each tab needs its own key.
        def ordinal(n):
            suffix = "th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
            return f"{n}{suffix}"

        for code, (_, data) in self.locales.items():
            for n in range(1, 16):
                for key in (f"Enable this tab ({ordinal(n)})", f"📥 Paste from {ordinal(n)} tab"):
                    with self.subTest(locale=code, key=key):
                        self.assertIn(key, data)
                        self.assertIn(str(n), data[key])
                        self.assertNotEqual(data[key], key)

    def test_preset_export_button_is_translated_under_both_labels(self):
        # ADetailer plus.8 labels the button "📤 Esport" (a typo); plus.9
        # fixed it to "📤 Export". Both must translate, to the same text.
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertIn("📤 Export", data)
                self.assertEqual(data["📤 Export"], data["📤 Esport"])
                if (code, "📤 Export") in EXPORT_BUTTON_SAME:
                    self.assertEqual(data["📤 Export"], "📤 Export")
                else:
                    self.assertNotEqual(data["📤 Export"], "📤 Export",
                                        "translate it or, if this language really spells it like English, add the "
                                        "(locale, key) pair to EXPORT_BUTTON_SAME in tests/test_locales.py")

    def test_a_new_language_may_spell_unit_and_export_like_english(self):
        # Dutch-like "Unit", Czech-like "Export". A forgotten unit tab is still
        # reported by test_core_ui_strings_are_keys, which reads SAME_AS_ENGLISH.
        code = sorted(UNDECLINED_NAMES)[0]
        raw, data = self.locales[code]
        units = {"ControlNet Unit %d" % n: "ControlNet Unit %d" % n for n in range(1, 6)}
        export = {"📤 Export": "📤 Export", "📤 Esport": "📤 Export"}
        units_test = "test_controlnet_unit_tabs_are_translated"
        export_test = "test_preset_export_button_is_translated_under_both_labels"

        def last_lines(name, locale, changes):
            class EditedLocale(LocaleFileTests):
                locales = {locale: (raw, dict(data, **changes))}

            result = unittest.TestResult()
            EditedLocale(name).run(result)
            self.assertEqual(result.errors, [])
            return [text.strip().splitlines()[-1] for _, text in result.failures]

        self.assertEqual(last_lines(units_test, "xx_XX", units), [])
        self.assertEqual(len(last_lines(units_test, "xx_XX", {"ControlNet Unit 2": "ControlNet Unit"})), 1)
        self.assertEqual(len(last_lines(units_test, code, units)), 5)
        for locale in ("xx_XX", code):
            lines = last_lines(export_test, locale, export)
            self.assertEqual(len(lines), 1)
            self.assertIn("EXPORT_BUTTON_SAME in tests/test_locales.py", lines[0])
        with mock.patch.object(sys.modules[__name__], "EXPORT_BUTTON_SAME", {("xx_XX", "📤 Export")}):
            self.assertEqual(last_lines(export_test, "xx_XX", export), [])
            self.assertEqual(len(last_lines(export_test, "xx_XX", dict(export, **{"📤 Esport": "📤 Esport"}))), 1)
            self.assertEqual(len(last_lines(export_test, code, export)), 1)

    def test_the_unit_and_export_test_holds_wherever_a_new_language_sorts(self):
        # Czech sorts before every shipped language, Chinese (Taiwan) after:
        # a finished new language must not fail the test above.
        for code in ("cs_CZ", "zh_TW"):
            class NewLanguage(LocaleFileTests):
                locales = {**self.locales, code: self.locales["de_DE"]}

            result = unittest.TestResult()
            NewLanguage("test_a_new_language_may_spell_unit_and_export_like_english").run(result)
            with self.subTest(locale=code):
                self.assertEqual([text for _, text in result.errors + result.failures], [])

    def test_paste_swap_status_names_each_tab(self):
        # ADetailer plus.9 reports a Paste swap as "🔁 Swapped with the Nth tab."
        # for every tab up to its "Max tabs" maximum (15).
        def ordinal(n):
            suffix = "th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
            return f"{n}{suffix}"

        for code, (_, data) in self.locales.items():
            for n in range(1, 16):
                key = f"🔁 Swapped with the {ordinal(n)} tab."
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    self.assertIn(str(n), data[key])
                    self.assertTrue(data[key].startswith("🔁 "))
                    self.assertNotEqual(data[key], key)
        # Russian: "with the Nth tab" takes the instrumental case, and "with"
        # is "со" before "второй" (2nd).
        for n in range(1, 16):
            key = f"🔁 Swapped with the {ordinal(n)} tab."
            with_ = "со" if n == 2 else "с"
            self.assertEqual(self.locales["ru_RU"][1][key], f"🔁 Поменяно местами {with_} {n}-й вкладкой.")

    def test_preset_export_failure_status_is_translated(self):
        # ADetailer plus.9 shows this in the preset status on Gradio 3 when the
        # browser cannot save the exported file.
        key = "⚠️ Export could not save the file in this browser. Back up user_presets.json from the extension folder instead."
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertIn(key, data)
                self.assertTrue(data[key].startswith("⚠️ "))
                self.assertIn("user_presets.json", data[key])
                self.assertNotEqual(data[key], key)

    def test_plus9_settings_info_lines_keep_their_parentheses(self):
        # Settings info lines are matched with the parentheses the WebUI adds.
        labels = (
            "Match the colors of each inpainted region to the picture",
            "Detailed region opacity",
            "Drop overlapping detections (max overlap, 0 = off)",
            "Upscaler for ADetailer's inpaint area",
            "Enable ADetailer at startup",
        )
        for code, (_, data) in self.locales.items():
            for label in labels:
                with self.subTest(locale=code, key=label):
                    self.assertIn(label, data)
                    self.assertNotEqual(data[label], label)
            infos = [k for k in data if k.startswith("(Starts the ADetailer panel already switched on")]
            self.assertEqual(len(infos), 1, code)
            self.assertTrue(data[infos[0]].startswith(("(", "（")), code)

    def test_plus9_beta2_texts_are_translated(self):
        # ADetailer Ultimate plus.9.beta.2: four settings (label and info line
        # in parentheses), the four "More sort orders" choices and the
        # "Show labels" switch of the detection preview with its tooltip.
        labels = (
            "Show detection previews in the results gallery",
            "Hide detection boxes from the live preview",
            "More sort orders (overrides Sort bounding boxes by)",
            "Max inpaint size, pixels per side (0 = no limit)",
            "Position (right to left)", "Position (top to bottom)",
            "Area (small to large)", "Confidence (high to low)",
            "Show labels",
            "Untick to see only the boxes, without names, scores and numbers.",
        )
        infos = (
            "(Adds the picture with the detection boxes of every ADetailer pass after the generated images, with the parameters of its image, up to 32 per generation. They are not saved to disk and API responses do not include them. They are not shown while a script of the Script menu is selected)",
            "(While ADetailer works, the live preview no longer shows the picture with the boxes it detected; it keeps its last picture until the inpainting steps replace it. The Detection preview button and 'Save mask previews' are not affected)",
            "(Any choice other than Off is used instead of 'Sort bounding boxes by', for example to give the first part of a [SEP] prompt to the face on the right. Off keeps 'Sort bounding boxes by')",
            "(With 'Inpaint only masked' and without 'Use separate width/height', a region whose inpaint size would have a side longer than this is inpainted smaller, with the same shape, so 'Scale inpaint to bbox' on a large detection does not run out of video memory. 0 = no limit)",
        )
        for code, (_, data) in self.locales.items():
            for key in labels:
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    self.assertNotEqual(data[key], key)
            for key in infos:
                with self.subTest(locale=code, info=key[:40]):
                    self.assertIn(key, data)
                    self.assertTrue(data[key].startswith(("(", "（")))
                    self.assertTrue(data[key].endswith((")", "）")))
            with self.subTest(locale=code, key="sort order spelled like the plus.8 choices"):
                self.assertIn(re.split(r"[ (（]", data["Position (left to right)"])[0], data["Position (right to left)"])

    def test_plus9_beta3_refresh_tooltip_is_translated(self):
        # ADetailer Ultimate plus.9.beta.3: the hover text of the 🔄 button
        # next to the detector menu (button-tooltips.js). It names the
        # detector menu, so it uses each locale's word for the detector.
        key = ("Read the detector folders again, so a model added or removed while the WebUI runs shows up in "
               "the detector menu of every tab on this side (txt2img or img2img); the other side's menus follow "
               "after a page reload or with their own refresh button.")
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertIn(key, data)
                self.assertNotEqual(data[key], key)
                self.assertIn("txt2img", data[key])
                self.assertIn("img2img", data[key])
                detector = data["ADetailer detector"].replace("ADetailer", "").strip().lower()
                if code in UNDECLINED_NAMES:
                    self.assertIn(detector, data[key].lower())

    def test_detection_preview_guide_names_the_translated_controls(self):
        # ADetailer's "Detection preview": the guide names the detector menu and
        # the confidence slider of the same panel. ASCII boundaries, not \b:
        # kana and hangul are word characters too.
        for code, (_, data) in self.locales.items():
            (value,) = [v.lower() for k, v in data.items()
                        if k.startswith("Drop or paste an image and press the button to run the detector with")]
            with self.subTest(locale=code):
                if code in UNDECLINED_NAMES:
                    self.assertIn(data["ADetailer detector"].replace("ADetailer", "").strip().lower(), value)
                self.assertIn(data["Confidence"].lower(), value)
                if code in UNDECLINED_NAMES:
                    self.assertNotRegex(value, r"(?<![a-z])(?:detect|confidence)(?![a-z])")
                    # "classes" is also the French and the Portuguese word.
                    if "classes" not in data["Process classes sequentially"].lower():
                        self.assertNotRegex(value, r"(?<![a-z])classes(?![a-z])")

    def test_run_adetailer_tooltip_names_the_translated_detector(self):
        # The tooltip of the button (ADetailer's button-tooltips.js) and the
        # guide of the same panel.
        for code, (_, data) in self.locales.items():
            values = [v.lower() for k, v in data.items()
                      if k.startswith("Run the full ADetailer detect + inpaint pass on the input image")
                      or k.startswith("Drop or paste an image and press the button to run the full ADetailer detect")
                      and k.endswith("saving each result.")]
            self.assertEqual(len(values), 2)
            for value in values:
                with self.subTest(locale=code, value=value[:45]):
                    if code in UNDECLINED_NAMES:
                        self.assertIn(data["ADetailer detector"].replace("ADetailer", "").strip().lower(), value)
                        self.assertNotRegex(value, r"(?<![a-z])detect(?![a-z])")

    def test_portuguese_run_adetailer_tooltip_speaks_of_a_pass(self):
        # "passo" is a step ("Passo de Resolução"); the guide of the same panel
        # says "passagem".
        data = self.locales["pt_BR"][1]
        for start, end in (("Run the full ADetailer detect + inpaint pass on the input image", ""),
                           ("Drop or paste an image and press the button to run the full ADetailer detect",
                            "saving each result.")):
            (value,) = [v for k, v in data.items() if k.startswith(start) and k.endswith(end)]
            with self.subTest(key=start[:45]):
                self.assertIn("passagem completa", value)

    def test_plus9_folder_batch_disabled_status_is_translated(self):
        # ADetailer Ultimate v26.2.0+plus.9 (stable): the status of "Run
        # ADetailer on an image" when a folder batch is asked for on a WebUI
        # started with --hide-ui-dir-config. The option name stays as typed.
        key = "⚠️ Folder batch is disabled: the WebUI was started with --hide-ui-dir-config."
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertIn(key, data)
                self.assertNotEqual(data[key], key)
                self.assertTrue(data[key].startswith("⚠️ "))
                self.assertIn("--hide-ui-dir-config", data[key])

    def test_metadata_removal_progress_and_overwrite_messages_are_translated(self):
        # Metadata Removal v1.0.0: the fixed messages of Batch from Directory
        # and of its Image Browser button. The bold "Done." is part of the key:
        # on its own it would stay English next to the translated sentence.
        done = "<b>Done.</b> Metadata removed (original overwritten)."
        for code, (_, data) in self.locales.items():
            for key in ("⏳ Cleaning metadata… please wait.", "⏳ Cleaning metadata…", done):
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    self.assertNotEqual(data[key], key)
                    if key.startswith("⏳"):
                        self.assertTrue(data[key].startswith("⏳ "), data[key])
            with self.subTest(locale=code, key="one bold word"):
                self.assertRegex(data.get(done, ""), r"^<b>[^<]+</b> ?[^<]+$")
                self.assertNotIn("Done.", data.get(done, ""))
                self.assertNotIn("Done.", data)
                self.assertNotIn("Metadata removed (original overwritten).", data)

    def test_metadata_removal_1_1_0_and_adetailer_plus_11_messages_are_translated(self):
        # Metadata Removal v1.1.0 and ADetailer Ultimate plus.11. The text under
        # the "Strip metadata" checkbox has two forms: Forge Neo also saves videos.
        kept = {
            "⏳ Preparing the result… please wait.": ("⏳ ",),
            "Not cleaned: the image changed while the previous one was still being cleaned. "
            "Click «Remove metadata» again.": ("Remove metadata",),
            "Not cleaned: the upload changed while the previous clean was still running. "
            "Click «Clean metadata» again.": ("Clean metadata",),
            "e.g. <web UI folder>\\output\\txt2img-images (outputs\\ on AUTOMATIC1111)":
                (">\\output\\txt2img-images", "outputs\\", "AUTOMATIC1111"),
            "Batch from Directory is disabled: the web UI was launched with "
            "<code>--hide-ui-dir-config</code>.": ("<code>--hide-ui-dir-config</code>",),
            "⚠️ The preset file could not be read, so nothing was exported: check user_presets.json "
            "in the extension folder.": ("⚠️ ", "user_presets.json"),
            "⚠️ The preset file could not be read, so nothing was loaded: check user_presets.json "
            "in the extension folder.": ("⚠️ ", "user_presets.json"),
            "⚠️ The preset file could not be read, so nothing was imported: check user_presets.json "
            "in the extension folder.": ("⚠️ ", "user_presets.json"),
            "⚠️ The preset file could not be read, so nothing was saved: check user_presets.json "
            "in the extension folder.": ("⚠️ ", "user_presets.json"),
            "⚠️ The preset file could not be read, so nothing was deleted: check user_presets.json "
            "in the extension folder.": ("⚠️ ", "user_presets.json"),
            "⚠️ The preset file could not be read, so nothing was renamed: check user_presets.json "
            "in the extension folder.": ("⚠️ ", "user_presets.json"),
            "(the preset file could not be read)": ("(", ")"),
        }
        for code, (_, data) in self.locales.items():
            for key, parts in kept.items():
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    self.assertNotEqual(data[key], key)
                    for part in parts:
                        # A quoted button is named as the page shows it.
                        self.assertIn(data.get(part, part), data[key])
            enabled = [k for k in data if k.startswith("When enabled, every image")]
            videos = [k for k in enabled if "every image and video" in k]
            with self.subTest(locale=code, key="When enabled, every image"):
                self.assertEqual((len(enabled), len(videos)), (3, 1))
                for key in enabled:
                    self.assertEqual("save_txt" in data[key], key in videos)
                    self.assertEqual("16" in data[key], "16" in key)
            with self.subTest(locale=code, key="Removes everything readable"):
                key = [k for k in data if k.startswith("Removes everything readable by «PNG Info»")
                       and "65.5" in k]
                self.assertEqual(len(key), 1)
                self.assertRegex(data[key[0]], r"65[.,]5")
                self.assertIn("ICC", data[key[0]])

    def test_forge_preferred_vae_text_encoder_matches_preferred_vae(self):
        # Forge Neo 2026-11-06: the checkpoint metadata editor's singular
        # "Preferred VAE / Text Encoder" (formerly "Text encoder(s)") and its
        # refresh button. They take the same adjective as "Preferred VAE",
        # agreeing with the singular VAE, and the refresh tooltip is the label
        # with the same ": refresh" ending as "Preferred VAE: refresh".
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                label = data["Preferred VAE / Text Encoder"]
                for word in data["Preferred VAE"].split():
                    if word != "VAE":
                        self.assertIn(word, label)
                ending = data["Preferred VAE: refresh"][len(data["Preferred VAE"]):]
                self.assertEqual(data["Preferred VAE / Text Encoder: refresh"], label + ending)

    def test_community_extension_keys_skip_words_shared_with_the_webui(self):
        # PR #1 (LeonWGal) added Agent Scheduler, Booru Tags Gacha, Anima Ref
        # Adapter, TIPO and Civitai Helper. A key matches its text anywhere on
        # the page, so these one-word texts stay out: they would also rename
        # the WebUI's own controls (precision full/half/autocast, the
        # Shuffle ControlNet type, Image Browser's Key/Value table, Forge
        # Couple's Basic/Advanced/Mask, the Restart sampler) or leave a
        # choice group half translated (Anima's full/partial).
        for code, (_, data) in self.locales.items():
            for key in ("full", "partial", "Key", "Shuffle", "Advanced", "Restart", "Auto"):
                with self.subTest(locale=code, key=key):
                    self.assertNotIn(key, data)
            for key in ("Agent Scheduler", "Booru Tags Gacha", "Ref 1", "Reference 4", "TIPO",
                        "Add an interface for browsing Civitai and downloading models within WebUI",
                        "Browse and Search Civitai", "Tag Autocomplete", "Lobe Autocomplete",
                        "Show live tag translation below prompt",
                        "Upsample with the seed of the image being generated, so the prompt tracks the image "
                        "instead of needing its own seed."):
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)

    def test_civitai_helper_file_types_are_translated(self):
        # Civitai Helper's Download Model tab uses FILE_TYPES (ch_lib/civitai.py)
        # as the labels of the rows under "Files": one left out would stay in
        # English next to the others. The code compares its own values with
        # Civitai's API, never the text on the page.
        for code, (_, data) in self.locales.items():
            for key in ("Model", "Config", "VAE"):
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
            if code in UNDECLINED_NAMES:
                with self.subTest(locale=code):
                    self.assertNotEqual(data.get("Config", "Config"), "Config")

    def test_civitai_helper_scan_progress_bar_is_translated(self):
        # Scanning models, Civitai Helper calls gr.Progress with these fixed
        # texts (ch_lib/model_action_civitai.py). Gradio draws the unit after
        # "3/57" in a text node of its own, so it is a key like the others.
        for code, (_, data) in self.locales.items():
            for key in ("Scanning...", "Requesting model information from Civitai", "models"):
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    if code in UNDECLINED_NAMES:
                        self.assertNotEqual(data[key], key)

    def test_agent_scheduler_checkpoint_choices_stay_english(self):
        # Agent Scheduler's enqueue script reads the value of its (hidden by
        # default) checkpoint menu and compares it with "Current Checkpoint";
        # ADetailer Ultimate's script writes the translation of every key into
        # the value of the page's dropdown inputs, so a key would enqueue the
        # translated text as the checkpoint name instead of the chosen model.
        for code, (_, data) in self.locales.items():
            for key in ("Current Checkpoint", "Runtime Checkpoint"):
                with self.subTest(locale=code, key=key):
                    self.assertNotIn(key, data)

    def test_agent_scheduler_grid_texts_are_translated(self):
        # Agent Scheduler's task lists are a data grid bundled in its script,
        # drawn inside the Gradio page: the empty-list overlay (the normal
        # state of the queue) and the page size label need a key. The paging
        # words Page / of / to stay English on purpose, like the other
        # one-word texts. The texts are also read from the host's bundle when
        # Agent Scheduler is installed.
        texts = {"noRowsToShow": "No Rows To Show", "pageSizeSelectorLabel": "Page Size:"}
        path = os.path.join(HOST_ROOT, *AGENT_SCHEDULER_JS) if HOST_ROOT else ""
        if path and os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                source = f.read()
            for name, text in texts.items():
                with self.subTest(bundle=name):
                    self.assertIn(f'("{name}","{text}")', source)
        for code, (_, data) in self.locales.items():
            for text in texts.values():
                with self.subTest(locale=code, key=text):
                    self.assertTrue(text in data, f"{text!r} is not a key")
                    self.assertNotEqual(data[text], text)
            with self.subTest(locale=code, key="Page Size: colon"):
                self.assertRegex(data.get("Page Size:", ""), r"[:：]$")
            for word in ("Page", "of", "to"):
                with self.subTest(locale=code, word=word):
                    self.assertFalse(word in data, f"{word!r} is a key")

    def test_tag_autocomplete_label_selectors_stay_english(self):
        # Tag Autocomplete finds the text boxes of extensions without an
        # elem_id (TIPO's "Tag Prompt" box, for example) by comparing the
        # text of the label next to them with an English selector, once,
        # after the page is translated: a key for that label stops the tag
        # completion in that box. The selectors are also read from the
        # host's Tag Autocomplete when it is installed. Image Browser's two
        # keyword search labels are keys since an earlier release and are
        # not covered here.
        selectors = {"Found tags", "Tag Prompt"}
        path = os.path.join(HOST_ROOT, *TAC_TEXT_AREAS_JS) if HOST_ROOT else ""
        if path and os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                source = f.read()
            blocks = re.findall(r'"hasIds"\s*:\s*false\s*,\s*"selectors"\s*:\s*\[(.*?)\]', source, re.S)
            self.assertTrue(blocks)
            for block in blocks:
                selectors.update(re.findall(r'"([^"]+)"', block))
        selectors -= {"Filename keyword search", "EXIF keyword search"}
        for code, (_, data) in self.locales.items():
            for text in sorted(selectors):
                with self.subTest(locale=code, text=text):
                    self.assertFalse(text in data, f"{text!r} is a key")
            # The placeholder of TIPO's box is not a selector: it stays translated.
            with self.subTest(locale=code, text="placeholder"):
                self.assertTrue("Tag Prompt for TIPO (Put Tags to Prompt region)" in data)
            # TIPO's setting that hides the box names it as the page shows it.
            with self.subTest(locale=code, text="setting"):
                setting = data["Disable extra input for TIPO, Natural Language Prompt and Tag Prompt will be hidden. "
                               "(UI Reload Needed)"]
                self.assertIn("Tag Prompt", setting)
                self.assertIn(data["Natural Language Prompt"], setting)

    def test_community_settings_info_lines_keep_their_parentheses(self):
        # Forge and A1111 render OptionInfo(...).info(text) as
        # <span class='info'>(text)</span>, so the key must carry the
        # parentheses. Booru Tags Gacha's info lines were added bare and
        # never matched anything on the page.
        for code, (_, data) in self.locales.items():
            for text in ("Account login name. Required together with API key for unlimited tags.",
                         "Optional username.",
                         "Comma-separated tags to always exclude from booru search rolls.",
                         "Comma-separated tags to strip from prompts during generation or prompt transfer.",
                         "When checked, every generation automatically rolls distinct tags for every image "
                         "in your batch."):
                with self.subTest(locale=code, text=text[:30]):
                    self.assertIn("(" + text + ")", data)
                    self.assertNotIn(text, data)
                    self.assertTrue(data["(" + text + ")"].startswith(("(", "（")))
                    self.assertTrue(data["(" + text + ")"].endswith((")", "）")))

    def test_any_is_shared_by_tags_logic_and_booru_rating_without_clashing_with_all(self):
        # One key serves Forge's Tags Logic radio (any / all) and the Rating
        # menu of Booru Tags Gacha (any / safe / ...): the wording must fit
        # both, and never be the word used for "all".
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertNotEqual(data["any"], data["all"])

    def test_community_extension_messages_and_states_are_translated(self):
        # Inventory of 27/11/2026: texts the six community extensions show but
        # the first dictionaries missed (pop-up messages, the Check sites table
        # of Booru Tags Gacha, the [Anima Ref] X/Y/Z axes, grid tooltips, the
        # Tag Autocomplete popup). Placeholders and line breaks must survive.
        keep = {
            "Prompt set to [gacha]! Every image in your batch will receive a unique random roll.": "[gacha]",
            "Added [gacha-wa] (Without Artist / Без автора)! Batch images will get unique tags & character, "
            "keeping your artist untouched.": "[gacha-wa]",
            "[Anima Ref] SnapRef Weight": "[Anima Ref] ",
            "✓ Applied: ER SDE / Simple / 30 steps / CFG 4.5": "ER SDE",
            "✨ Frequent tag. Ctrl/Cmd + click to reset usage count.": "✨",
            "] Do not use this option if you have made changes with the metadata editor without backing up "
            "your data!!": "] ",
        }
        plain = ("Run", "Requeue", "Queue with all checkpoints", "Signed in", "Rate limited", "Unsupported engine",
                 "Checking site APIs and saved credentials…", "Select an Anima checkpoint to use Anima Ref Adapter.",
                 "Original Prompt Loaded.", "Scanning...", "New Version:", "Custom tag", "Wildcard file")
        # Anima Ref Adapter's preset badge, "Custom" once a slider is moved by hand.
        badges = ("Balanced", "Turbo / Fast", "Strong likeness", "High guidance", "Custom")
        multiline = [k for k in self.locales["it_IT"][1] if "\n" in k and k.startswith(("stitch: glue", "Add URLs"))]
        for code, (_, data) in self.locales.items():
            for key in plain:
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
            for key in badges:
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
                    self.assertNotEqual(data[key], key)
            for key, part in keep.items():
                with self.subTest(locale=code, key=key[:30]):
                    self.assertIn(key, data)
                    self.assertIn(part, data[key])
            self.assertEqual(len(multiline), 2)
            for key in multiline:
                with self.subTest(locale=code, key=key[:30]):
                    self.assertEqual(data[key].count("\n"), key.count("\n"))
            for word in ("stitch:", "attention:", "blend:"):
                with self.subTest(locale=code, word=word):
                    self.assertIn(word, data[multiline[0] if multiline[0].startswith("stitch") else multiline[1]])

    def test_markdown_lines_are_keys_for_gradio_3_too(self):
        # Gradio 4 (Forge Neo) keeps a single line break of a gr.Markdown
        # paragraph inside one text node; Gradio 3.41 (A1111) turns it into
        # <br>, so each line is a text node of its own and needs its own key,
        # with the same words as the matching line of the whole key.
        keys = self.locales["it_IT"][1]
        civitai = [k for k in keys if k.startswith("Add URLs") and "\n" in k]
        self.assertEqual(len(civitai), 1)
        # Soft Inpainting's Help (both hosts), its four paragraphs of several lines.
        soft = [k for k in keys if "\n" in k and "<" not in k and k.startswith((
            "The blending strength of original content", "Skews whether partially masked", "Masks are generated based",
            "This parameter controls how the original latent"))]
        self.assertEqual(len(soft), 4)
        for code, (_, data) in self.locales.items():
            for key in civitai + soft:
                lines = data[key].split("\n")
                self.assertEqual(len(lines), key.count("\n") + 1, (code, key[:40]))
                for i, line in enumerate(key.split("\n")):
                    with self.subTest(locale=code, line=line[:30]):
                        self.assertIn(line, data)
                        self.assertEqual(data[line], lines[i])

    def test_anima_status_line_label_is_translated(self):
        # Anima Ref Adapter's status line is "**Active references** · Ref 1":
        # the bold label is a whole text node, in each language's word for
        # the references.
        for code, (_, data) in self.locales.items():
            with self.subTest(locale=code):
                self.assertIn("Active references", data)
                self.assertNotEqual(data["Active references"], "Active references")
                self.assertIn(data["References"].lower(), data["Active references"].lower())

    def test_trigger_words_have_one_name_per_language(self):
        # Civitai Helper and Tag Autocomplete are installed together: the same
        # words must have the same name in both, as the core's LoRA triggers.
        keys = ("Add Trigger Words", "Add trigger words to prompt",
                "Try to add known trigger words for LORA/LyCO models",
                "Fetch trigger words from CivitAI if not found in local .json")
        for code, (_, data) in self.locales.items():
            term = TRIGGER_WORDS.get(code)
            with self.subTest(locale=code):
                self.assertIsNotNone(term, "add this language's name for trigger words to TRIGGER_WORDS "
                                           "in tests/test_locales.py")
            for key in keys if term else ():
                with self.subTest(locale=code, key=key):
                    self.assertIn(term.lower(), data[key].lower())
        # Agent Scheduler's Polish bookmark filter, like its buttons and setting.
        pl = self.locales["pl_PL"][1]
        for key in ("Bookmarked", "Bookmark", "Unbookmark", "Auto delete queue history (bookmarked tasks excluded)"):
            with self.subTest(key=key):
                self.assertIn("zakład", pl[key])

    def test_a_new_language_gets_a_hint_not_a_key_error(self):
        # A contributor adding a language copies a dictionary under a new
        # code: the per-language check must fail once, saying what to add.
        class NewLanguage(LocaleFileTests):
            locales = dict(self.locales, xx_XX=self.locales["it_IT"])

        result = unittest.TestResult()
        NewLanguage("test_trigger_words_have_one_name_per_language").run(result)
        self.assertEqual(result.errors, [])
        new = [text for test, text in result.failures if "xx_XX" in test.id()]
        self.assertEqual(len(new), 1)
        self.assertIn("TRIGGER_WORDS", new[0])

    def test_a_new_language_may_open_a_label_with_its_trigger_words(self):
        # Dutch puts the verb last: the name opens the two labels, with a
        # capital, and is lowercase inside the two sentences.
        dutch = {"Add Trigger Words": "Triggerwoorden toevoegen",
                 "Add trigger words to prompt": "Triggerwoorden aan prompt toevoegen",
                 "Try to add known trigger words for LORA/LyCO models":
                     "Probeer bekende triggerwoorden voor LORA/LyCO-modellen toe te voegen",
                 "Fetch trigger words from CivitAI if not found in local .json":
                     "Haal triggerwoorden op van CivitAI als ze niet in de lokale .json staan"}

        def failures(term, **words):
            raw, data = self.locales["it_IT"]

            class NewLanguage(LocaleFileTests):
                locales = dict(self.locales, xx_XX=(raw, dict(data, **dict(dutch, **words))))

            result = unittest.TestResult()
            with mock.patch.dict(TRIGGER_WORDS, {"xx_XX": term}):
                NewLanguage("test_trigger_words_have_one_name_per_language").run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        for term in ("triggerwoorden", "Triggerwoorden"):
            with self.subTest(term=term):
                self.assertEqual(failures(term), 0)
                # Another name in a single text is still caught.
                self.assertEqual(failures(term, **{
                    "Add trigger words to prompt": "Activeringswoorden aan prompt toevoegen"}), 1)

    def test_a_new_language_may_use_its_own_words(self):
        # A contributor's language is in no table here: its words for "copy"
        # and "style" are not checked, the known languages still are.
        def failures(test, **extra):
            class OtherLocales(LocaleFileTests):
                locales = dict(self.locales, **extra)

            result = unittest.TestResult()
            OtherLocales(test).run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        def with_words(code, words):
            raw, data = self.locales[code]
            return raw, dict(data, **words)

        def with_dont(code, value):
            return with_words(code, {"Don't": value})

        tooltips = "test_choices_do_not_take_the_tooltip_of_another_control"
        for word in ("Kopyalama", "Không sao chép", "لا تنسخ", "कॉपी न करें"):
            with self.subTest(word=word):
                self.assertEqual(failures(tooltips, xx_XX=with_dont("it_IT", word)), 0)
        # Not the word for "None", whatever the language.
        none = self.locales["it_IT"][1]["None"]
        self.assertEqual(failures(tooltips, xx_XX=with_dont("it_IT", none)), 1)
        for code in ("it_IT", "es_ES", "fr_FR", "de_DE", "zh_CN", "ja_JP", "pt_BR", "ru_RU", "ko_KR", "pl_PL"):
            with self.subTest(locale=code):
                self.assertEqual(failures(tooltips, **{code: with_dont(code, "Nein")}), 1)
        styles = "test_prompt_styles_have_one_name_per_language"
        french = self.locales["fr_FR"]
        self.assertEqual(failures(styles, xx_XX=french), 0)
        for code in ("it_IT", "es_ES", "de_DE", "pt_BR", "ru_RU", "zh_CN", "ja_JP", "ko_KR"):
            with self.subTest(locale=code, text="style"):
                self.assertGreater(failures(styles, **{code: french}), 0)
        # Turkish: the "indir" inside a sentence is the "İndir" of the button.
        unload = "test_unload_buttons_do_not_read_as_downloads"
        turkish = {"Download": "İndir",
                   "Download localization template": "Yerelleştirme şablonunu indir",
                   "Unload All Models": "Tüm modelleri bellekten kaldır",
                   "Unload SD checkpoint to RAM": "SD checkpoint'i RAM'e taşı"}
        self.assertEqual(failures(unload, xx_XX=with_words("it_IT", turkish)), 0)
        # An "Unload" button that says "Download" is still caught.
        turkish["Unload All Models"] = "Tüm modelleri indir"
        self.assertEqual(failures(unload, xx_XX=with_words("it_IT", turkish)), 1)

    def test_a_new_language_may_decline_the_names_of_the_controls(self):
        # "Шкала CFG" becomes "шкалу CFG" inside a Ukrainian sentence: right in
        # a new language, another name in the languages of UNDECLINED_NAMES.
        def failures(test, code, words):
            raw, data = self.locales["it_IT" if code == "xx_XX" else code]

            class OtherLocales(LocaleFileTests):
                locales = dict(self.locales, **{code: (raw, dict(data, **words))})

            result = unittest.TestResult()
            OtherLocales(test).run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        def declined(part, name, inflected, label):
            words = {k: re.sub("(?i)" + re.escape(name), inflected[0].lower() + inflected[1:], v)
                     for k, v in self.locales["it_IT"][1].items() if part in k.lower()}
            return dict(words, **label)

        it = self.locales["it_IT"][1]
        run_tip = next(k for k in it if k.startswith("Run the full ADetailer detect + inpaint pass on the input image"))
        guide = next(k for k in it if k.startswith("Drop or paste an image and press the button to run the detector with"))
        variation = next(k for k in it if k.startswith("How strong of a variation to produce"))
        refresh = next(k for k in it if k.startswith("Read the detector folders again"))
        positive = "AssertionError: Max steps must be positive"
        uni_pc = "AssertionError: UniPC order must be < sampling steps"
        denoising = "(0 = disabled (default); should be lower than denoising strength)"
        send_to = [k for k in it if k.startswith("Send the ") and '"Send to" buttons' in k]
        cases = (
            ("test_adetailer_cfg_scale_is_named_like_the_main_slider",
             declined("cfg scale", it["CFG scale"], "шкалу CFG", {"CFG scale": "Шкала CFG"})),
            ("test_a1111_notes_name_the_translated_controls",
             dict(declined("denoising strength", it["Denoising strength"], "сила denoising",
                           {"Denoising strength": "Сила denoising"}),
                  **{denoising: "(0 = вимкнено (типово); має бути меншою за силу denoising)"})),
            # Czech: "seedem", as Polish already writes in other sentences.
            ("test_a1111_notes_name_the_translated_controls",
             {"Variation seed": "Seed variace", variation: "Při 1 získáte úplný obrázek se seedem variace."}),
            ("test_quicksettings_have_one_name_per_language",
             declined("quicksettings", "Quicksettings", "швидких налаштувань", {"Quicksettings": "Швидкі налаштування"})),
            # Finnish: "tunnistin" is "tunnistimen" in the genitive.
            ("test_detection_preview_guide_names_the_translated_controls",
             {"ADetailer detector": "ADetailer tunnistin", "Confidence": "Varmuus",
              guide: "Paina painiketta tunnistimen ajamiseksi (luokat, NOT, varmuus)."}),
            ("test_run_adetailer_tooltip_names_the_translated_detector",
             {"ADetailer detector": "ADetailer tunnistin", run_tip: "Käyttää tämän välilehden tunnistimen asetuksia."}),
            # Lithuanian: "detektorius" is "detektoriaus" in the genitive.
            ("test_plus9_beta3_refresh_tooltip_is_translated",
             {"ADetailer detector": "ADetailer detektorius", refresh: "Atnaujina detektoriaus meniu (txt2img, img2img)."}),
            # Finnish: the subject of "must be" is in the genitive.
            ("test_train_tab_errors_name_the_translated_fields",
             {"Max steps": "Enimmäisaskeleet", positive: "AssertionError: Enimmäisaskelten on oltava positiivisia"}),
            ("test_short_fixed_errors_are_translated_and_keep_names_and_figures",
             {"UniPC order": "UniPC-järjestys", uni_pc: "AssertionError: UniPC-järjestyksen on oltava < sampling steps"}),
            # Turkish: "txt2img'e gönder" but "extras'a gönder".
            ("test_send_to_settings_name_the_translated_buttons",
             dict({k: '"Gönder" düğmeleri kullanılırken bilgileri gönder' for k in send_to},
                  **{"Send to txt2img": "txt2img'e gönder"})),
        )
        # Hungarian: "A" is also the article. Filipino: "i-" makes a verb of an
        # English word, and many English nouns are its own words too.
        profile = "I-profile ang memory"
        keys_test = "test_short_fixed_errors_are_translated_and_keep_names_and_figures"
        words_test = "test_common_words_of_settings_are_translated"
        help_test = "test_common_words_of_help_lines_are_translated"
        cases += (
            (keys_test, {"Error: Keys Mismatch between A & B...": "Hiba: A kulcsok nem egyeznek A és B között..."}),
            (keys_test, {"Error: Keys Mismatch between B & C...": "Hiba: A kulcsok nem egyeznek B és C között..."}),
            (words_test, {"Profile Memory": profile, "Profile memory": profile}),
            (words_test, {"Profile Filename": "Filename ng profile", "Profile filename": "Filename ng profile"}),
            (words_test, {"Token Merging - No Random": "Token Merging - Walang random (no random)"}),
            ("test_autodetect_and_spellcheck_are_translated",
             {"-1 for autodetect; 0 for the same as batch size": "-1 para i-autodetect; 0 para katulad ng batch size"}),
            ("test_autodetect_and_spellcheck_are_translated",
             {"Disable auto-correct / spellcheck for prompt fields": "I-disable ang auto-correct / spellcheck ng prompt"}),
            # Together: "training" is also a German word.
            (help_test, {"produce a tileable image": "gumawa ng tileable na larawan",
                         "e.g. training output directory": "hal. output directory ng training"}),
            (help_test, {"Show gradio deprecation warnings in console": "Ipakita ang mga deprecation warning ng gradio"}),
            ("test_dropdown_top_and_aesthetic_score_are_translated",
             {"SDXL high aesthetic score": "Mataas na aesthetic score ng SDXL"}),
            ("test_noise_multiplier_is_translated_in_adetailer_keys",
             {"Use separate noise multiplier": "Gumamit ng hiwalay na noise multiplier"}),
            ("test_image_browser_zero_entries_button_is_translated",
             {"Delete 0-entries from exif cache": "I-delete ang mga 0-entries sa exif cache"}),
            ("test_detection_preview_guide_names_the_translated_controls",
             {"Confidence": "Antas ng confidence", guide: "Pindutin para i-detect (classes, NOT, antas ng confidence)."}),
            ("test_run_adetailer_tooltip_names_the_translated_detector",
             {run_tip: "Patakbuhin ang buong ADetailer (i-detect at i-inpaint) sa larawan."}),
        )
        for test, words in cases:
            with self.subTest(test=test, words=len(words)):
                self.assertEqual(failures(test, "xx_XX", words), 0)
            for code in ("it_IT", "es_ES", "fr_FR", "de_DE", "zh_CN", "ja_JP", "pt_BR", "ru_RU", "ko_KR", "pl_PL"):
                with self.subTest(test=test, words=len(words), locale=code):
                    self.assertGreater(failures(test, code, words), 0)
        # What stays English in every language is still checked in a new one, and
        # so is a text that is not translated at all.
        english = (
            (words_test, "Token Merging - No Random"),
            ("test_autodetect_and_spellcheck_are_translated", "-1 for autodetect; 0 for the same as batch size"),
            (help_test, "produce a tileable image"),
            ("test_dropdown_top_and_aesthetic_score_are_translated", "SDXL high aesthetic score"),
            ("test_noise_multiplier_is_translated_in_adetailer_keys", "Use separate noise multiplier"),
            ("test_image_browser_zero_entries_button_is_translated", "Delete 0-entries from exif cache"),
        )
        for test, words in (
            (cases[0][0], {"CFG scale": "Шкала CFG", "Image CFG Scale": "Шкала зображення"}),
            (cases[1][0], {denoising: "(0 = вимкнено (типово); має бути меншою за denoising strength)"}),
            (cases[4][0], {guide: it[guide].replace(it["Confidence"].lower(), "confidence")}),
            (cases[6][0], {refresh: "Atnaujina detektoriaus meniu (txt2img)."}),
            (cases[7][0], {positive: positive}),
            (cases[8][0], {uni_pc: "AssertionError: Järjestyksen on oltava < sampling steps"}),
            (cases[9][0], dict(cases[9][1], **{send_to[0]: '"Send to" düğmeleri kullanılırken bilgileri gönder'})),
            (cases[9][0], dict(cases[9][1], **{send_to[0]: "Düğmeler kullanılırken bilgileri gönder"})),
            (keys_test, {"Error: Keys Mismatch between A & B...": "Hiba: A kulcsok nem egyeznek..."}),
            (words_test, {"Profile Memory": profile}),
            (words_test, {k: k for k in ("Profile Filename", "Profile filename")}),
            *((test, {key: key}) for test, key in english),
        ):
            with self.subTest(test=test, still="checked"):
                self.assertGreater(failures(test, "xx_XX", words), 0)

    def test_a_new_language_may_keep_upscaling_in_english(self):
        # Dutch translates the verb ("Upscalen") and uses "Upscaling" as its own
        # noun; German could do the same.
        def failures(code, words):
            raw, data = self.locales["it_IT" if code == "xx_XX" else code]

            class OtherLocales(LocaleFileTests):
                locales = dict(self.locales, **{code: (raw, dict(data, **words))})

            result = unittest.TestResult()
            OtherLocales("test_common_words_of_settings_are_translated").run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        for code, verb in (("xx_XX", "Upscalen"), ("de_DE", "Hochskalieren")):
            with self.subTest(locale=code):
                self.assertEqual(failures(code, {"Upscale": verb, "Upscaling": "Upscaling"}), 0)
        for code in ("zh_CN", "ja_JP", "ko_KR"):
            with self.subTest(locale=code):
                self.assertEqual(failures(code, {"Upscaling": "Upscaling"}), 1)

    def test_help_lines_may_use_full_width_parentheses(self):
        # Chinese and Japanese write （…）: the page draws the value as it is.
        raw, data = self.locales["zh_CN"]
        lines = [k for k in data if k.startswith("(") and k.endswith(")")]
        self.assertGreater(len(lines), 250)

        def failures(test, form):
            class OtherLocales(LocaleFileTests):
                locales = dict(self.locales, xx_XX=(raw, dict(data, **{k: form % data[k][1:-1] for k in lines})))

            result = unittest.TestResult()
            OtherLocales(test).run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        for test in ("test_large_image_copy_is_saved_when_a_limit_is_exceeded",
                     "test_plus9_settings_info_lines_keep_their_parentheses",
                     "test_plus9_beta2_texts_are_translated",
                     "test_community_settings_info_lines_keep_their_parentheses"):
            with self.subTest(test=test):
                self.assertEqual(failures(test, "（%s）"), 0)
                self.assertGreater(failures(test, "%s"), 0)

    def test_a_new_language_may_attach_its_article_to_preprocessor(self):
        # Danish: "preprocessoren" is "the preprocessor", with the name kept in
        # English. The Italian "preprocessore" is still another name.
        def failures(code, words):
            raw, data = self.locales["it_IT" if code == "xx_XX" else code]

            class OtherLocales(LocaleFileTests):
                locales = dict(self.locales, **{code: (raw, dict(data, **words))})

            result = unittest.TestResult()
            OtherLocales("test_preprocessor_stays_english_where_its_menu_does").run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        invert = [k for k in self.locales["it_IT"][1] if "Set the preprocessor to [invert]" in k]
        self.assertEqual(len(invert), 2)
        danish = {k: k.replace("Set the preprocessor to", "Sæt preprocessoren til") for k in invert}
        danish["Preprocessor resolution"] = "Preprocessorens opløsning"
        self.assertEqual(failures("xx_XX", danish), 0)
        self.assertEqual(failures("xx_XX", {"Run preprocessor": "Kør preprocessorer"}), 0)
        for code, value in (("it_IT", "Esegui preprocessore"), ("it_IT", "Preprocessore: esegui"),
                            ("xx_XX", "Esegui preprocessore"), ("xx_XX", "Kør forbehandler")):
            with self.subTest(locale=code, value=value):
                self.assertEqual(failures(code, {"Run preprocessor": value}), 1)

    def test_unload_buttons_do_not_read_as_downloads(self):
        # Settings > Actions shows them next to "Download localization
        # template"; scaricare / descargar mean both download and unload.
        def lower(text):
            # Python lowers the Turkish "İ" to "i" plus a combining dot.
            return text.lower().replace("\u0307", "")

        for code, (_, data) in self.locales.items():
            verb = lower(data["Download"])
            with self.subTest(locale=code):
                self.assertIn(verb, lower(data["Download localization template"]))
            for key in ("Unload All Models", "Unload SD checkpoint to RAM"):
                with self.subTest(locale=code, key=key):
                    self.assertNotIn(verb, lower(data[key]))

    def test_korean_burnt_colors_are_not_called_bleeding(self):
        # The only explanation of "Rescale CFG": 번짐 is a color that spreads
        # over its edges, a different defect from an over-saturated one.
        data = self.locales["ko_KR"][1]
        text = data["Reduce the high-contrast burnt-color effects (mainly for v-pred checkpoints)"]
        self.assertNotRegex(text, "번[짐지]")
        self.assertIn("타 버리", text)
        self.assertIn("v-pred checkpoint", text)

    def test_korean_iterated_seed_is_not_called_repeated(self):
        # "Prompts from file or textbox" raises the seed after each line; 반복
        # next to "seed" reads as the same seed again, the box below this one.
        text = self.locales["ko_KR"][1]["Iterate seed every line"]
        self.assertNotIn("반복", text)
        self.assertIn("증가", text)

    def test_korean_main_prompt_has_one_name(self):
        # 기본 is "Default": an empty box uses the prompt at the top of the
        # page, there is no default prompt.
        ko = self.locales["ko_KR"][1]
        self.assertIn("(leave empty to use main prompt)", ko)
        for key, value in ko.items():
            if "main prompt" in key.lower():
                with self.subTest(key=key[:45]):
                    self.assertIn("메인 프롬프트", value)
                    self.assertNotIn("기본 프롬프트", value)

    def test_prompt_matrix_choices_keep_their_meaning_in_chinese_and_korean(self):
        # 变量 is the variable of a program; the parts of the prompt that
        # change are 可变部分. A1111 and Forge word the same label differently.
        zh = self.locales["zh_CN"][1]
        for key in ("Put the variable parts at the start of prompt", "Put variable parts at start of prompt"):
            with self.subTest(locale="zh_CN", key=key):
                self.assertIn("可变部分", zh[key])
        # The choice of the prompt is named like the box it stands for.
        ko = self.locales["ko_KR"][1]
        self.assertEqual(ko["negative"] + " 프롬프트", ko["Negative prompt"])

    def test_japanese_copy_source_and_destination_are_nouns(self):
        # コピー元 / コピー先 take の; を needs a verb after it.
        for key, value in self.locales["ja_JP"][1].items():
            with self.subTest(key=key[:45]):
                self.assertNotRegex(value, "をコピー[元先]")

    def test_russian_opacity_is_not_called_transparency(self):
        # прозрачность is the opposite of opacity: the viewer's sliders go
        # from 0 (invisible) to 1 (solid).
        ru = self.locales["ru_RU"][1]
        for key in ("[Lightbox]: tool bar opacity", "[Lightbox]: control icon unfocused opacity",
                    "Full page image viewer: tool bar opacity",
                    "Full page image viewer: control icon unfocused opacity"):
            with self.subTest(key=key):
                self.assertIn(key, ru)
        for key, value in ru.items():
            if "opacity" in key.lower():
                with self.subTest(key=key):
                    self.assertRegex(value.lower(), r"\bнепрозрачност")
                    self.assertNotRegex(value.lower(), r"\bпрозрачност")

    def test_russian_sampling_hints_speak_of_chance_and_low_confidence(self):
        # TIPO's Temperature, Top-p and Top-k sliders: редкий is a rare token,
        # not one the model is unsure of, and точнее promises accuracy.
        ru = self.locales["ru_RU"][1]
        tokens = ru["← less unconfident tokens | more unconfident tokens →"].lower()
        self.assertNotIn("редк", tokens)
        self.assertEqual(tokens.count("маловероятн"), 2)
        temperature = ru["← less random | more random →"].lower()
        self.assertNotIn("точн", temperature)
        halves = temperature.split("|")
        self.assertEqual(len(halves), 2)
        for half in halves:
            with self.subTest(half=half):
                self.assertIn("случайн", half)

    def test_russian_reference_images_are_not_called_links(self):
        # ImageStitch's button empties the gallery of "Reference Image(s)";
        # ссылка is a link (other keys use it for real links).
        ru = self.locales["ru_RU"][1]
        self.assertIn("эталонн", ru["Reference Image(s)"].lower())
        self.assertIn("эталонн", ru["Clear All References"].lower())
        self.assertNotIn("ссылк", ru["Clear All References"].lower())

    def test_korean_particles_after_markup_match_the_last_syllable(self):
        # A particle right after </code> or </b> agrees with the syllable
        # before the tag: 을/은/이/과/으로 after a final consonant, 를/는/가/와/로
        # after a vowel (로 also after ㄹ).
        pattern = re.compile(r"([가-힣])</(?:code|b|strong|em|a|i|u)>(을|를|은|는|이|가|과|와|으로|로)(?![가-힣])")
        after_consonant = {"을": True, "를": False, "은": True, "는": False, "이": True, "가": False,
                           "과": True, "와": False}
        for key, value in self.locales["ko_KR"][1].items():
            for m in pattern.finditer(value):
                final = (ord(m.group(1)) - 0xAC00) % 28
                particle = m.group(2)
                with self.subTest(key=key[:40], text=m.group(0)):
                    if particle in ("로", "으로"):
                        self.assertEqual(particle == "로", final in (0, 8))
                    else:
                        self.assertEqual(after_consonant[particle], final != 0)

    def test_korean_cleaned_images_hint_keeps_its_verb(self):
        # Metadata Removal draws only the bold name of the settings page and a
        # full stop after this piece: "is configured" must be in it.
        text = self.locales["ko_KR"][1]["Where cleaned images are saved (dedicated folder / overwrite / copy in the"
                                        " same folder) is configured in"]
        self.assertIn("설정합니다", text)

    def test_korean_tipo_length_choices_use_the_noun_form_of_each_verb(self):
        # TIPO's length radios (very short / short / long / very long, "long"
        # picked by default): the noun form of 짧다 is 짧음 and of 길다 is 긺
        # (the stem's ㄹ stays before ㅁ); 김 is another word (seaweed).
        for code, (_, data) in self.locales.items():
            for key in ("very short", "short", "long", "very long"):
                with self.subTest(locale=code, key=key):
                    self.assertIn(key, data)
        ko = self.locales["ko_KR"][1]
        self.assertEqual(ko["short"], "짧음")
        self.assertEqual(ko["long"], "긺")
        for size in ("short", "long"):
            with self.subTest(key="very " + size):
                self.assertEqual(ko["very " + size], "매우 " + ko[size])

    def test_korean_only_choice_of_search_negative_prompt_names_the_prompt(self):
        # Image Browser's "Search negative prompt" (No / Yes / Only): "Only"
        # looks in the negative prompt alone, it is not an exact-value search.
        # 만 is a particle and needs a noun before it.
        ko = self.locales["ko_KR"][1]
        self.assertEqual(ko["Only"], ko["Negative prompt"] + "만")
        self.assertIn(ko["Negative prompt"], ko["Search negative prompt"])

    def test_russian_guidance_is_not_called_a_guide_rail(self):
        # направляющая is a rail or a guide line; "guidance" stays in English
        # like in the reference extensions' "Ref guidance end".
        ru = self.locales["ru_RU"][1]
        self.assertEqual(ru["ControlNet guidance start"], "Начало guidance ControlNet")
        self.assertEqual(ru["ControlNet guidance end"], "Окончание guidance ControlNet")
        for key, value in ru.items():
            with self.subTest(key=key[:45]):
                self.assertNotIn("направляющ", value.lower())

    def test_polish_ctrl_enter_option_interrupts_and_does_not_pause(self):
        # przerwa is a break or a gap; the option makes the keys only stop the
        # generation, without starting a new one.
        text = self.locales["pl_PL"][1]["Revert [Ctrl + Enter] to only interrupt the generation"]
        self.assertIn("[Ctrl + Enter]", text)
        self.assertRegex(text, r"\b(przerywa|przerwani)")
        self.assertNotRegex(text, r"\bprzerw(a|y|ie|ę|ą)\b")

    def test_german_one_megapixel_resize_is_not_called_shrinking(self):
        # Older Forge Neo versions scale the image to 1 megapixel both ways:
        # a small one is enlarged.
        text = self.locales["de_DE"][1]["[Qwen-Image-Edit] Resize input image to 1 megapixel for ref_latent"]
        self.assertIn("skalieren", text)
        self.assertNotIn("verkleiner", text)

if __name__ == "__main__":
    unittest.main()
