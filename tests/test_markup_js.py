"""Help lines split by inline markup (javascript/hints_i18n_patch.js, third part).

Forge draws a Settings help line as <span class="info">(text)</span> and many
have bold words in them: "(pin to <b>Quicksettings</b> is recommended if
changed often)". The WebUI's localization.js translates a text node only when
its whole text is a key, so the bold splits the sentence and the line never
translated. The patch matches the whole block on its text and writes the
translation, bold included. tests/markup_sim.js runs it on a fake DOM.
"""

import ast
import glob
import inspect
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from html import unescape
from unittest import mock

from _host import HOST_ROOT
from test_flags_js import NODE

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATCH_JS = os.path.join(REPO, "javascript", "hints_i18n_patch.js")
SIM_JS = os.path.join(REPO, "tests", "markup_sim.js")
LOCALE_DIR = os.path.join(REPO, "localizations")
QUICK = "(pin to <b>Quicksettings</b> is recommended if changed often)"
CPU = "(use <b>CPU</b> for the maximum recreatability across different systems)"
LATE = "(in megapixels; only affect <b>X/Y/Z Plot</b>)"
RESIZE = "(disable <b>Upscale by</b> / <b>Resize to</b>)"
UPSCALE = ('<p align="center">Upscale the image by the selected <b>Scale Factor</b>;\n'
           "            use the <b>Width</b> and <b>Height</b> to set the tile size</p>")
# Metadata Removal v1.0.0, after its Image Browser button in overwrite mode.
METADATA_DONE = "<b>Done.</b> Metadata removed (original overwritten)."
# Forge rewrote these two help lines (commit 9d444214): the old keys matched nothing.
GONE = ["if empty, default to the <b>four</b> folders below", "if empty, default to the <b>two</b> folders below"]
NEW = ["(override the following <b>five</b> settings below)", "(override the following <b>two</b> settings below)"]
# A1111's only help line with markup: a link, inside a div.settings-comment.
GALLERY = ("(you can also manually enter any of themes from the "
           "<a href='https://huggingface.co/spaces/gradio/theme-gallery'>gallery</a>.)")
# Forge's Settings notes (OptionHTML) are drawn as they are, with no parentheses.
NOTE = "<b>Note:</b> Remember to change the setting before txt2img to clear the references"
# Forge's profiler note over several lines: its first sentence is a key of its
# own, which the WebUI translates before the whole block is matched.
PROFILER = ("These settings allow you to enable PyTorch profiler during generation.<br>\n"
            "Profiling allows you to see which code uses how much of the computer's resources.\n"
            "Each generation writes its own profile to one file, overwriting previous ones.\n"
            'The file can be viewed in <a href="chrome:tracing">Chrome</a> or on the '
            '<a href="https://ui.perfetto.dev/">Perfetto</a> website.\n'
            "<br><b>Warning:</b> Writing profile can take up to 30 seconds, and the file itself "
            "can be around 500MB in size.")
# Forge's Settings lists (OptionInfo(...).html), inserted after load in a
# div.settings-comment: one key per <li>, the choice name in bold.
FORGE_STYLES = "<b>Ignore:</b> keep prompt and styles dropdown as it is"
FORGE_EMPHASIS = ["<b>None</b>: disable Emphasis and treat parentheses as literal characters",
                  "<b>No norm</b>: implementation without normalization (for SD1/SDXL only)"]
FORGE_PREVIEW = "<b>Approx NN</b>: legacy preview method"
FORGE_LAYOUT = "<b>Default:</b> the original Automatic1111 layout"
# Reworded on 12/12/2026; the older line ("put Prompts inside fixed-height
# containers with a scrollbar") stays a key for the earlier versions.
FORGE_SCROLLABLE = "<b>Scrollable:</b> give Prompts a vertical scrollbar and a handle to resize them"
FORGE_LISTS = [FORGE_STYLES] + FORGE_EMPHASIS + [FORGE_PREVIEW, FORGE_LAYOUT, FORGE_SCROLLABLE]
# The note on top of Forge's Settings > Settings in UI (a builtin extension).
SETTINGS_IN_UI = ("This page allows you to duplicate settings into the txt2img and img2img tabs, which override the set "
                  "value <ins>during</ins> generation. The changes are reverted once the generation is finished."
                  "<br><b>e.g.</b> for quick A/B testing")
MARKUP = re.compile(r"<(b|strong|i|em|a|ins|code|u|br|abbr)\b")
# The Settings > VAE note of each host: two <abbr>, each with its own tooltip.
VAE_A1111 = ("<abbr title='Variational autoencoder'>VAE</abbr> is a neural network that transforms a standard "
             "<abbr title='red/green/blue'>RGB</abbr>\n"
             "image into latent space representation and back. Latent space representation is what stable "
             "diffusion is working on during sampling\n"
             "(i.e. when the progress bar is between empty and full). For txt2img, VAE is used to create a "
             "resulting image after the sampling is finished.\n"
             "For img2img, VAE is used to process user's input image before the sampling, and to create an image "
             "after sampling.")
VAE_FORGE = ("<abbr title='Variational AutoEncoder'>VAE</abbr> is a neural network that transforms a standard "
             "<abbr title='Red/Green/Blue'>RGB</abbr>\n"
             "image to and from latent space representation. Latent space is what Stable Diffusion works on "
             "during generation. For txt2img, VAE is used\n"
             "to create the resulting image after the sampling is finished. For img2img, VAE is additionally used "
             "to process user's input image before the sampling.")
# A1111 only: the note of the builtin Hypertile extension, the first line of the
# Train tab (inside a <p style>) and the img2img alternative test's list item.
HYPERTILE = ("<a href='https://github.com/tfernd/HyperTile'>Hypertile</a> optimizes the self-attention layer "
             "within U-Net and VAE models,\n"
             "    resulting in a reduction in computation time ranging from 1 to 4 times. The larger the "
             "generated image is, the greater the\n"
             "    benefit.")
TRAIN_WIKI = ("See <b><a "
              'href="https://github.com/AUTOMATIC1111/stable-diffusion-webui/wiki/Textual-Inversion">wiki</a></b> '
              "for detailed explanation.")
CFG_ITEM = "<code>CFG Scale</code> should be 2 or lower."
# Community extensions (PR #1): blocks split by inline markup, as the live page
# draws them (live check of 01/12/2026). Markdown renders `x` as <code>x</code>,
# **x** as <strong>x</strong> and _x_ as <em>x</em>.
TIPO_AFTER = ("Prompt upsampling will be applied to <strong>all images in batch</strong>, <strong>after</strong> "
              "sd-dynamic-promps and the webui's styles feature are applied")
TIPO_BEFORE = ("Prompt upsampling will be applied to <strong>only the first image in batch</strong>, "
               "<strong>before</strong> sd-dynamic-promps and the webui's styles feature are applied")
# Booru Tags Gacha writes its placeholder guide in Russian: ru_RU keeps it as it is.
GACHA = [
    "<code>[gacha]</code> — <strong>Полный арт (Художник + Персонаж + Теги)</strong>. "
    "Каждый кадр в Batch получает полностью случайную уникальную карту!",
    "<code>[gacha-oa]</code> — <strong>ТОЛЬКО имя автора/художника</strong> (Only Artist). "
    "Остальной текст промпта остается общим для всех кадров.",
    "<code>[gacha-wa]</code> — <strong>Без художника</strong> (персонаж + все общие теги).",
    "<code>[gacha-oc]</code> — <strong>Только имя персонажа</strong> (Only Character).",
    "<code>[gacha-gen]</code> — <strong>Только общие теги</strong> (Only General tags).",
    "<code>[gacha-all]</code> — Все теги без фильтрации.",
    "Совет: Чтобы получить 4 совершенно разные картинки в батче, нажмите кнопку "
    "<code>🎲 Set [gacha] (Full Roll per Image)</code> или напишите в окне промпта только <code>[gacha]</code>!",
]
CIVITAI_TIP = ("Tip: You can save your choices as defaults by selecting the options you'd like and then going to "
               "<code>Settings -&gt; Other -&gt; Defaults</code> and hitting <code>Apply</code>!")
TAC_README = ('(See <a href="https://github.com/DominikDoom/a1111-sd-webui-tagcomplete#-features" target="_blank">'
              "README</a> for supported extensions)")
TAC_STYLES = ("(Suggests style names from the webui dropdown with '$'. Currently requires a secondary extension like "
              '<a href="https://github.com/SirVeggie/extension-style-vars" target="_blank">style-vars</a> '
              "to actually apply the styles before generating.)")
# Civitai Helper's Batch Download list: one key per item as Gradio 4 (Forge
# Neo) draws it, the line breaks of the last item kept in the text, and the
# last item as Gradio 3.41 (A1111) draws it, every line break a <br>.
CIVITAI_ALLFILES = "<code>AllFiles</code>: Downloads all model files, including unsupported files, from a model."
CIVITAI_ALLVERSIONS = "<code>AllVersions</code>: Downloads every version of a model."
CIVITAI_SUBFOLDER = ("<code>Subfolder</code>: Downloads the model files to a specified subdirectory of the model type "
                     "folder. A lora with <code>Subfolder=style</code> will download to <code>models/Lora/style</code>. "
                     "This option will fail if the subfolder does not already exist.\ne.g., "
                     "<code>https://civitai.com/models/XXXXXX::AllFiles::AllModels</code> would download every file "
                     "from every version of a model with ID <code>XXXXXX</code>.\nParameters are not case-senstive.")
CIVITAI_SUBFOLDER_G3 = CIVITAI_SUBFOLDER.replace("\n", "<br>")
CIVITAI_BATCH = [CIVITAI_ALLFILES, CIVITAI_ALLVERSIONS, CIVITAI_SUBFOLDER, CIVITAI_SUBFOLDER_G3]
# Its paragraph, a single text node in Gradio 4 and two lines split by a <br> in Gradio 3.41.
CIVITAI_PARA = ("Add URLs to the textbox, one per line, or enter them individually to the helper form to download "
                'multiple models. You can also add additional parameters by adding "::" after the URL, followed by a '
                "parameter.\nCurrently supported parameters:")
# Tag Autocomplete's Dropdown help lines: A1111 draws them (Forge Neo does not).
TAC_FREQUENCY = ("(<b>Logarithmic (weak)</b>: Will respect the base order and slightly prefer often used tags; "
                 "<b>Logarithmic (strong)</b>: Same as Logarithmic (weak), but with a stronger bias; "
                 "<b>Usage first</b>: Will list used tags by frequency before all others)")
TAC_KEYWORDS = ("(Will use &amp; prefer the native activation keywords settable in the extra networks UI. Other "
                'functionality requires the <a href="https://github.com/mix1009/model-keyword" target="_blank">'
                "model-keyword</a> extension to be installed, but will work with it disabled.)")
# Soft Inpainting (img2img, builtin in both hosts): the list items of its Help
# and its first sentence, which each host words and draws in its own way: a
# line break of the Markdown is a <br> in Gradio 3.41 (A1111), kept in the text
# in Gradio 4 (Forge Neo).
SOFT_INTRO_A1111 = ("Soft inpainting allows you to <strong>seamlessly blend original content with inpainted content"
                    "</strong> according to the mask opacity.<br><strong>High <em>Mask blur</em></strong> values are "
                    "recommended!")
SOFT_INTRO_FORGE = ("Soft inpainting allows you to <strong>seamlessly blend original content with inpainted content"
                    "</strong> according to the mask opacity.\nHigh <strong>Mask blur</strong> values are recommended!")
SOFT_ITEMS = [
    "<strong>Below 1</strong>: Stronger preservation near the end (with low sigma)",
    "<strong>1</strong>: Balanced (proportional to sigma)",
    "<strong>Above 1</strong>: Stronger preservation in the beginning (with high sigma)",
    "<strong>Low values</strong>: Favors generated content.",
    "<strong>High values</strong>: Favors original content.",
    "<strong>Low values</strong>: Softer blending, details may fade.",
    "<strong>High values</strong>: Stronger contrast, may over-saturate colors.",
    "<strong>0</strong>: Ignore the mask, only consider differences in image content.",
    "<strong>1</strong>: Follow the mask closely despite image content changes.",
    "<strong>Low values</strong>: Two images patches must be almost the same in order to retain original pixels.",
    "<strong>High values</strong>: Two images patches can be very different and still retain original pixels.",
    "<strong>Low values</strong>: The blend will be more gradual and have longer transitions, but may cause ghosting.",
    "<strong>High values</strong>: Ghosting will be less common, but transitions may be very sudden.",
]
SOFT_INPAINTING = os.path.join("extensions-builtin", "soft-inpainting", "scripts", "soft_inpainting.py")
# The help of Forge's Refiner > LoRA Replacements and Torch Compile boxes, one key
# per paragraph or list item as Gradio draws the Markdown.
REFINER_MD = os.path.join("modules", "processing_scripts", "refiner.py")
COMPILE_MD = os.path.join("extensions-builtin", "sd_forge_compile", "scripts", "compile.py")
REFINER_HELP = [
    "Use this setting to load different LoRAs between the normal pass and the refiner pass",
    "Each line can contain one rule to process the LoRA names",
    "Available Rules:",
    "<code>AAA=BBB</code> : the <code>AAA</code> within a LoRA would be replaced with <code>BBB</code> during the refiner pass",
    "<code>-CCC</code> : any LoRA that contains <code>CCC</code> would be removed during the refiner pass",
    "<code>DDD+EEE</code> : the LoRA named <code>DDD</code> would be added with strength <code>EEE</code> during the refiner pass",
    "Example:",
    'The default value would replace any occurrence of "<code>high_noise</code>" with "<code>low_noise</code>"',
]
COMPILE_HELP = [
    "<strong>torch.compile</strong> speeds up the inference by compiling the model ahead of time",
    "<strong>guard_filter_fn:</strong> Compile the Fastest ; Require recompilation if Resolution / Batch Size is changed",
    "<strong>dynamic:</strong> Support any Resolution / Batch Size ; Slower to Compile",
    "<strong>max-autotune:</strong> Best Runtime Speed ; Require recompilation if Resolution / Batch Size is changed ; "
    "Does not work with --cuda-malloc",
    "<strong>max-autotune-no-cudagraphs:</strong> Support any Resolution / Batch Size ; Faster than "
    "<strong>dynamic</strong> ; Even Slower to Compile",
    "<strong>reduce-overhead:</strong> Similar to <strong>max-autotune</strong> ; Require recompilation if Resolution / "
    "Batch Size is changed ; Does not work with --cuda-malloc",
]
# The note on top of Forge's ImageStitch box (gr.HTML), one per tab: the whole
# block, with the <span> that lists the edit models in its tooltip.
STITCH_PY = os.path.join("extensions-builtin", "sd_forge_image_stitch", "scripts", "image_stitch.py")
STITCH_MODELS = ('For <span title="Flux.1-Kontext, Flux.2-Klein, Qwen-Image-Edit, Qwen-Image-2.1, Anima Edit, Krea2 Edit, '
                 'Moss Image Edit"><b><ins>Edit Models</ins></b></span>: ')
STITCH_NOTE = ("<b>Note:</b> This doesn't actually stitch the images ; <b>Tip:</b> Use the \"Image to Upload\" to paste "
               "images")
STITCH_T2I = (STITCH_MODELS + "Use in <b>txt2img</b> to achieve the effect of empty latent with custom resolution<br>\n"
              "For <b>Wan 2.2 I2V</b>: Use in <b>txt2img</b> to set as the Last Frame to achieve LastFrameToVideo<br>\n"
              + STITCH_NOTE)
STITCH_I2I = (STITCH_MODELS + "Use in <b>img2img</b> to achieve the effect of multiple input images<br>\n"
              "For <b>Wan 2.2 I2V</b>: Use in <b>img2img</b> to set as the Last Frame to achieve FirstLastFrameToVideo<br>\n"
              + STITCH_NOTE)
COMMUNITY_MARKUP = ([TIPO_AFTER, TIPO_BEFORE] + GACHA + [CIVITAI_TIP, TAC_README, TAC_STYLES] + CIVITAI_BATCH
                    + [TAC_FREQUENCY, TAC_KEYWORDS])


def plain(html):
    text = re.sub(r"<[^>]*>", "", html)
    for a, b in (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&amp;", "&")):
        text = text.replace(a, b)
    return " ".join(text.split())


def shown(html, loc):
    """The text of a written translation once the WebUI translated its whole
    text nodes too: a bold label left in English inside a translation (the
    SD upscale "Scale Factor") becomes the label's own translation."""
    parts = re.split(r"(<[^>]*>)", html)
    out = []
    for part in parts:
        t = part.strip()
        out.append(part.replace(t, loc[t]) if t and not part.startswith("<") and isinstance(loc.get(t), str) else part)
    return plain("".join(out))


def code_texts(html):
    """The texts in <code> of a value, a colon after a parameter name dropped:
    "<code>Subfolder:</code>" names the parameter Subfolder."""
    return [re.sub(r"\s*[:：]$", "", t) for t in re.findall(r"<code>(.*?)</code>", html)]


def soft_inpainting_blocks(root):
    """The blocks of Soft Inpainting's gr.Markdown texts as the host draws them."""
    with open(os.path.join(root, SOFT_INPAINTING), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    # ui_labels = SoftInpaintingSettings("Schedule bias", ...), in the order of its fields.
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "SoftInpaintingSettings")
    init = next((n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"), None)
    names = ([a.arg for a in init.args.args[1:]] if init
             else [n.target.id for n in cls.body if isinstance(n, ast.AnnAssign)])
    call = next(n.value for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "ui_labels")
    labels = dict(zip(names, (a.value for a in call.args)))
    line_break = "\n" if os.path.isdir(os.path.join(root, "modules_forge")) else "<br>"
    blocks = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "Markdown"):
            continue
        arg = node.args[0]
        text = "".join(v.value if isinstance(v, ast.Constant) else labels[v.value.attr]
                       for v in (arg.values if isinstance(arg, ast.JoinedStr) else [arg]))
        for block in re.split(r"\n\s*\n|\n(?=- )", inspect.cleandoc(text)):
            block = re.sub(r"^(#+|-) ", "", block.strip())
            block = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", block)
            block = re.sub(r"\b_(.+?)_\b", r"<em>\1</em>", block)
            blocks.append(block.replace("\n", line_break))
    return blocks


def constant_texts(path):
    """Every text of a source file as written: the assigned names and the
    gr.Markdown arguments, f-strings filled with the constants of the file."""
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    names, markdown = {}, []

    def text(node):
        if isinstance(node, ast.JoinedStr):
            return "".join(v.value if isinstance(v, ast.Constant) else names[v.value.id] for v in node.values)
        return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None

    nodes = [n for n in ast.walk(tree) if isinstance(n, (ast.Assign, ast.Call))]
    for node in sorted(nodes, key=lambda n: n.lineno):
        if isinstance(node, ast.Call):
            if getattr(node.func, "attr", "") == "Markdown":
                markdown.append(inspect.cleandoc(text(node.args[0])))
        elif isinstance(node.targets[0], ast.Name) and (isinstance(node.value, ast.Constant)
                                                        or node.targets[0].id.endswith("_info")):
            names[node.targets[0].id] = text(node.value)
    return names, markdown


def markdown_items(text):
    """A Markdown paragraph and its (nested) list, one text per line, as drawn;
    a line all in bold is a text node of its own, its key has no tag."""
    items = []
    for line in text.strip().split("\n"):
        line = re.sub(r"^\s*- ", "", line).strip()
        line = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", line)
        line = re.sub(r"`(.+?)`", r"<code>\1</code>", line)
        items.append(re.sub(r"^<strong>([^<]*)</strong>$", r"\1", line))
    return items


def locales():
    out = {}
    for path in sorted(glob.glob(os.path.join(LOCALE_DIR, "*.json"))):
        with open(path, encoding="utf-8") as f:
            out[os.path.basename(path)[:-5]] = json.load(f)
    return out


class MarkupKeyTests(unittest.TestCase):
    def test_bold_keys_are_drawn_forms(self):
        # A help line is drawn "(text)"; the other blocks are SD upscale's <p>
        # and the Settings notes, drawn as they are.
        for code, data in locales().items():
            for key in data:
                if "<b>" in key or key == GALLERY:
                    with self.subTest(locale=code, key=key[:40]):
                        if not key.startswith(("(", "<p ")):
                            # A Settings note (OptionHTML), drawn as it is: its tags are checked below.
                            self.assertFalse(data[key].startswith(("(", "（")), data[key][:40])
                        else:
                            self.assertTrue(key.startswith("(") and key.endswith(")") or key.startswith("<p "), key)
                            self.assertTrue(data[key].startswith(("(", "（", "<p ")))
                        self.assertEqual(re.findall(r"</?\w+", data[key]), re.findall(r"</?\w+", key))

    def test_bold_help_lines_may_use_full_width_parentheses(self):
        # Chinese and Japanese write （…）; a Settings note still has none.
        data = locales()["zh_CN"]

        def failures(key, form):
            changed = dict(data, **{key: form % data[key].strip("()（）")})
            result = unittest.TestResult()
            with mock.patch.object(sys.modules[__name__], "locales", lambda: {"xx_XX": changed}):
                MarkupKeyTests("test_bold_keys_are_drawn_forms").run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        for key, form, expected in ((QUICK, "（%s）", 0), (QUICK, "(%s)", 0), (QUICK, "%s", 1),
                                    (NOTE, "%s", 0), (NOTE, "（%s）", 1), (NOTE, "(%s)", 1)):
            with self.subTest(key=key[:40], form=form):
                self.assertEqual(failures(key, form), expected)

    def test_community_blocks_split_by_markup_are_keys(self):
        # Seen in English (or Russian) on the live page: TIPO's timing line,
        # Booru Tags Gacha's placeholder guide, Civitai Helper's browser tip,
        # two Tag Autocomplete help lines with a link.
        gacha_tip = GACHA[-1]
        for code, data in locales().items():
            set_button = "<code>%s</code>" % data["🎲 Set [gacha]"]
            for key in COMMUNITY_MARKUP:
                with self.subTest(locale=code, key=key[:40]):
                    self.assertIn(key, data)
                    value = data[key]
                    self.assertEqual(re.findall(r"<[^>]*>", value), re.findall(r"<[^>]*>", key))
                    self.assertEqual(value, value.strip())
                    # Every placeholder, as many times as the key has it.
                    self.assertEqual(sorted(re.findall(r"\[gacha[\w-]*\]", value)),
                                     sorted(re.findall(r"\[gacha[\w-]*\]", key)))
                    if code == "ru_RU" and key in GACHA and key != gacha_tip:
                        self.assertEqual(value, key)  # the guide is written in Russian
                    else:
                        self.assertNotEqual(value, key)
            with self.subTest(locale=code, key="tips name today's controls"):
                # The Booru tip names the button as it is now ("🎲 Set [gacha]",
                # not the old "(Full Roll per Image)" one), translated as the
                # fourth part draws the button (tests/test_emoji_js.py); the Civitai tip the
                # translated Settings > Other > Defaults path and Apply button.
                self.assertIn(set_button, data[gacha_tip])
                self.assertNotIn("Full Roll", data[gacha_tip])
                path = " -&gt; ".join(data[k] for k in ("Settings", "Other", "Defaults"))
                self.assertIn("<code>%s</code>" % path, data[CIVITAI_TIP])
                self.assertIn("<code>%s</code>" % data["Apply"], data[CIVITAI_TIP])
            with self.subTest(locale=code, key="Batch Download parameters and Dropdown help lines"):
                # Parameter names, paths and the example address stay as typed
                # (the colon after a name may sit inside its <code>, see
                # test_code_texts_in_translations_are_no_keys); the bold choice
                # names are the translated menu choices.
                for key in CIVITAI_BATCH:
                    self.assertEqual(code_texts(data[key]), re.findall(r"<code>(.*?)</code>", key))
                self.assertEqual(data[CIVITAI_SUBFOLDER_G3], data[CIVITAI_SUBFOLDER].replace("\n", "<br>"))
                self.assertEqual(re.findall(r"<b>(.*?)</b>", data[TAC_FREQUENCY]),
                                 [data[k] for k in ("Logarithmic (weak)", "Logarithmic (strong)", "Usage first")])
                self.assertEqual(re.findall(r">([^<]*)</a>", data[TAC_KEYWORDS]), ["model-keyword"])
            with self.subTest(locale=code, key="plain TIPO lines"):
                self.assertTrue(data["Settings:"].startswith(data["Settings"]), data["Settings:"])
                self.assertNotEqual(data["Settings:"], "Settings:")
                gguf = data["gguf device: cpu (cuda have reproducibility issue)"]
                self.assertTrue(gguf.startswith("gguf device"), gguf)
                self.assertNotIn("reproducibility", gguf)
        # The words each dictionary already uses: "etiqueta(s)" for tags in
        # Spanish, "батч" for batch in Russian.
        es, ru = locales()["es_ES"], locales()["ru_RU"]
        for key in GACHA:
            self.assertNotRegex(es[key], r"\b[Tt]ags?\b")
        for key in (TIPO_AFTER, TIPO_BEFORE):
            self.assertIn("батч", ru[key])
            self.assertNotIn("batch", ru[key])

    def test_code_texts_in_translations_are_no_keys(self):
        # The third part writes a translation with innerHTML and the WebUI's
        # localization.js then translates each new text node whose whole
        # text is a key, <code> included. A parameter name such as Civitai
        # Helper's <code>Subfolder</code> must not be one ("Subfolder" is the
        # label of its folder menu), or the page shows the translated name,
        # which the extension ignores: the colon goes inside the <code>.
        for code, data in locales().items():
            for key, value in data.items():
                if "<code>" not in key or not isinstance(value, str):
                    continue
                for text in re.findall(r"<code>([^<]*)</code>", value):
                    t = unescape(text).strip()
                    with self.subTest(locale=code, key=key[:40], code=t):
                        self.assertFalse(t in data and data[t] != t, "the WebUI renames <code>%s</code>" % t)

    def test_core_notes_keep_their_markup(self):
        # The third part writes the whole block, so the <abbr> tooltips come
        # from the value: they must be the translated ones.
        for code, data in locales().items():
            for key in (VAE_A1111, VAE_FORGE, HYPERTILE, TRAIN_WIKI, CFG_ITEM):
                with self.subTest(locale=code, key=key[:40]):
                    self.assertIn(key, data)
                    tags = [re.sub(r"title='([^']*)'", lambda m: "title='%s'" % data[m.group(1)], t)
                            for t in re.findall(r"<[^>]*>", key)]
                    self.assertEqual(sorted(re.findall(r"<[^>]*>", data[key])), sorted(tags))

    def test_scrollable_note_names_the_translated_choice(self):
        for code, data in locales().items():
            with self.subTest(locale=code):
                self.assertIn(FORGE_SCROLLABLE, data)
                bold = re.findall(r"<b>(.*?)\s*[:：]</b>", data[FORGE_SCROLLABLE])
                self.assertEqual(bold, [data["Scrollable"]])

    def test_soft_inpainting_help_is_translated(self):
        for code, data in locales().items():
            for key in SOFT_ITEMS + [SOFT_INTRO_A1111, SOFT_INTRO_FORGE]:
                with self.subTest(locale=code, key=key[:60]):
                    self.assertIn(key, data)
                    self.assertNotEqual(data[key], key)
                    self.assertEqual(sorted(re.findall(r"<[^>]*>", data[key])), sorted(re.findall(r"<[^>]*>", key)))
                    self.assertEqual(data[key].count("\n"), key.count("\n"))
            with self.subTest(locale=code, key="Mask blur"):
                # The sentence names the slider as the page shows it.
                self.assertIn("<em>%s</em>" % data["Mask blur"], data[SOFT_INTRO_A1111])
                self.assertIn("<strong>%s</strong>" % data["Mask blur"], data[SOFT_INTRO_FORGE])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT or "", SOFT_INPAINTING)),
                         "no Soft Inpainting in LD_HOST_ROOT: its help not checked against it")
    def test_host_soft_inpainting_blocks_are_keys(self):
        forge = os.path.isdir(os.path.join(HOST_ROOT, "modules_forge"))
        blocks = soft_inpainting_blocks(HOST_ROOT)
        self.assertEqual([b for b in blocks if MARKUP.search(b) and b.endswith("recommended!")],
                         [SOFT_INTRO_FORGE if forge else SOFT_INTRO_A1111])
        self.assertLessEqual(set(SOFT_ITEMS), set(blocks))
        texts = []
        for block in blocks:
            # A block with markup is matched whole; in one that has only line
            # breaks, every line is a text node of its own.
            texts += [block] if re.search("<(strong|em)>", block) else block.split("<br>")
        self.assertGreater(len(texts), 25)
        for code, data in locales().items():
            with self.subTest(locale=code):
                self.assertEqual([t for t in texts if t not in data], [])

    def test_refiner_and_torch_compile_help_is_translated(self):
        for code, data in locales().items():
            for key in REFINER_HELP + COMPILE_HELP:
                with self.subTest(locale=code, key=key[:60]):
                    self.assertTrue(key in data, "not a key")
                    self.assertNotEqual(data[key], key)
                    self.assertEqual(re.findall(r"<[^>]*>", data[key]), re.findall(r"<[^>]*>", key))
                    # The rules as they are typed, the menu choices as the menu shows them.
                    for tag in ("code", "strong"):
                        self.assertEqual(re.findall("<%s>(.*?)</%s>" % (tag, tag), data[key]),
                                         re.findall("<%s>(.*?)</%s>" % (tag, tag), key))
                    self.assertEqual("--cuda-malloc" in data[key], "--cuda-malloc" in key)
            for word in ("dynamic", "guard_filter_fn", "max-autotune", "reduce-overhead"):
                with self.subTest(locale=code, choice=word):
                    self.assertNotIn(word, data)

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT or "", COMPILE_MD)),
                         "no Torch Compile in LD_HOST_ROOT: Forge's Markdown help not checked against it")
    def test_host_refiner_and_torch_compile_help_is_listed(self):
        for path, expected in ((REFINER_MD, REFINER_HELP), (COMPILE_MD, COMPILE_HELP)):
            with self.subTest(source=path):
                (text,) = constant_texts(os.path.join(HOST_ROOT, path))[1]
                self.assertEqual(markdown_items(text), expected)

    def test_image_stitch_note_is_translated(self):
        for code, data in locales().items():
            for key in (STITCH_T2I, STITCH_I2I):
                with self.subTest(locale=code, key=key[-150:-110]):
                    self.assertTrue(key in data, "not a key")
                    value = data[key]
                    self.assertEqual(re.findall(r"<[^>]*>", value), re.findall(r"<[^>]*>", key))
                    self.assertEqual(value.count("<br>\n"), 2)
                    # The tip names the field as the page shows it.
                    self.assertEqual(re.findall(r'"([^"]*)"', re.sub(r"<[^>]*>", "", value)), [data["Image to Upload"]])
                    self.assertNotIn("Image to Upload", value)
                    for word in ("Wan 2.2 I2V", "txt2img" if key == STITCH_T2I else "img2img",
                                 "LastFrameToVideo" if key == STITCH_T2I else "FirstLastFrameToVideo"):
                        self.assertIn(word, value)

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT or "", STITCH_PY)),
                         "no ImageStitch in LD_HOST_ROOT: its note not checked against it")
    def test_host_image_stitch_note_is_listed(self):
        # The tooltip too: the page's own list of models is kept, but the key
        # should show the current one.
        names = constant_texts(os.path.join(HOST_ROOT, STITCH_PY))[0]
        self.assertEqual([names["t2i_info"].strip(), names["i2i_info"].strip()], [STITCH_T2I, STITCH_I2I])

    def test_link_keys_keep_their_address(self):
        for code, data in locales().items():
            with self.subTest(locale=code):
                self.assertIn(GALLERY, data)
                self.assertEqual(re.findall(r"<a [^>]*>", data[GALLERY]), re.findall(r"<a [^>]*>", GALLERY))

    def test_rewritten_help_lines(self):
        for code, data in locales().items():
            with self.subTest(locale=code):
                for key in GONE:
                    self.assertFalse(key in data, key)
                for key in NEW:
                    self.assertTrue(key in data, key)
                    self.assertIn("<b>", data[key])

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT or "", "modules", "shared_options.py")),
                         "no WebUI in LD_HOST_ROOT: Settings texts with markup not checked against it")
    def test_every_settings_text_with_markup_is_a_key(self):
        # Help lines (.info) are drawn "(text)", notes (OptionHTML) as they are,
        # and the lists added with .html() one <li> at a time (Forge's lists
        # put the choice names in bold).
        forge = os.path.isdir(os.path.join(HOST_ROOT, "modules_forge"))
        found = []
        paths = [os.path.join(HOST_ROOT, "modules", "shared_options.py"),
                 os.path.join(HOST_ROOT, "modules_forge", "shared_options.py")]
        # Builtin extensions add Settings sections too: A1111's Hypertile, Forge's Settings in UI.
        paths += sorted(glob.glob(os.path.join(glob.escape(HOST_ROOT), "extensions-builtin", "*", "scripts", "*.py")))
        for path in paths:
            if not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Call) and node.args):
                    continue
                arg = node.args[0]
                if isinstance(arg, ast.JoinedStr) and all(isinstance(v, ast.Constant) for v in arg.values):
                    text = "".join(v.value for v in arg.values)  # an f-string with nothing to fill
                elif isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    text = arg.value
                else:
                    continue
                if not MARKUP.search(text):
                    continue
                name = getattr(node.func, "attr", getattr(node.func, "id", ""))
                if name == "info":
                    found.append("(" + text + ")")
                elif name == "OptionHTML":
                    found.append(text.strip())
                elif name == "html":
                    found.extend(li.strip() for li in re.findall(r"<li>(.*?)</li>", text, re.S) if MARKUP.search(li))
        # Forge's Emphasis Mode list, built from the emphasis classes.
        path = os.path.join(HOST_ROOT, "backend", "text_processing", "emphasis.py")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                source = f.read()
            self.assertIn("<b>{x.name}</b>: {x.description}", source)
            tree = ast.parse(source)
            fields = {}
            for cls in tree.body:
                if isinstance(cls, ast.ClassDef):
                    fields[cls.name] = {t.targets[0].id: t.value.value for t in cls.body
                                        if isinstance(t, ast.Assign) and isinstance(t.targets[0], ast.Name)
                                        and isinstance(t.value, ast.Constant)}
            options = next(n.value for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign))
                           and getattr(n.targets[0] if isinstance(n, ast.Assign) else n.target, "id", "") == "options")
            for item in options.elts:
                found.append("<b>%s</b>: %s" % (fields[item.id]["name"], fields[item.id]["description"]))
        self.assertGreaterEqual(len(found), 25 if forge else 2)
        self.assertIn(NOTE if forge else GALLERY, found)
        self.assertIn(VAE_FORGE if forge else VAE_A1111, found)
        if forge:
            self.assertIn(PROFILER, found)
            self.assertIn(SETTINGS_IN_UI, found)
            for item in FORGE_LISTS:
                self.assertIn(item, found)
        else:
            self.assertIn(HYPERTILE, found)
        for code, data in locales().items():
            for key in found:
                with self.subTest(locale=code, key=key[:40]):
                    self.assertTrue(key in data, key)


@unittest.skipUnless(NODE, "node not found (set LD_NODE): help line markup script tests skipped")
class MarkupScriptTests(unittest.TestCase):
    def simulate(self, code):
        proc = subprocess.run([NODE, SIM_JS, PATCH_JS, os.path.join(LOCALE_DIR, code + ".json")],
                              capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return {s["step"]: s for s in map(json.loads, proc.stdout.strip().splitlines())}

    def test_help_lines_split_by_bold_are_translated_once(self):
        for code, loc in locales().items():
            with self.subTest(locale=code):
                steps = self.simulate(code)
                load, late, again = steps["load"], steps["late"], steps["again"]
                for name, key in (("quick", QUICK), ("cpu", CPU)):
                    self.assertEqual(plain(load[name]["html"]), shown(loc[key], loc), name)
                    self.assertEqual(load[name]["html"].count("<b>"), key.count("<b>"), name)
                    self.assertEqual(load[name]["writes"], 1, name)
                self.assertEqual(plain(late["late"]["html"]), shown(loc[LATE], loc))
                # Forge's Settings lists inserted later: each <li> once, its bold kept.
                for name, key in (("forgeStyles", FORGE_STYLES), ("forgePreview", FORGE_PREVIEW),
                                  ("forgeNone", FORGE_EMPHASIS[0]), ("forgeNoNorm", FORGE_EMPHASIS[1])):
                    self.assertEqual(plain(late[name]["html"]), shown(loc[key], loc), name)
                    self.assertEqual(late[name]["html"].count("<b>"), 1, name)
                    self.assertEqual(late[name]["writes"], 1, name)
                # Metadata Removal's message: whole, no English "Done." left.
                self.assertEqual(late["metadataDone"]["html"], loc.get(METADATA_DONE))
                self.assertEqual(late["metadataDone"]["writes"], 1)
                self.assertEqual(plain(load["upscaleWrap"]["html"]), shown(loc[UPSCALE], loc))
                self.assertTrue(load["upscaleWrap"]["html"].startswith('<p align="center">'))
                self.assertEqual(load["upscaleP"]["writes"], 1)
                # Its bold words were already translated by the WebUI at load.
                self.assertNotEqual(loc["Upscale by"], "Upscale by")
                self.assertEqual(plain(load["resize"]["html"]), shown(loc[RESIZE], loc))
                self.assertEqual(load["resize"]["writes"], 1)
                # Bold text that is no key, and a plain key: left to the WebUI.
                self.assertEqual(load["other"]["html"], "(a <b>bold</b> line that is no key)")
                self.assertEqual(load["other"]["writes"], 0)
                self.assertEqual(load["plain"]["html"], loc["Width"])
                self.assertEqual(load["plain"]["writes"], 0)
                # A1111's help line with a link and Forge's bold note: once, markup kept.
                for name, key in (("gallery", GALLERY), ("note", NOTE)):
                    self.assertEqual(plain(load[name]["html"]), shown(loc[key], loc), name)
                    self.assertEqual(load[name]["writes"], 1, name)
                self.assertIn('<a href="https://huggingface.co/spaces/gradio/theme-gallery">', load["gallery"]["html"])
                self.assertEqual(load["note"]["html"].count("<b>"), 1)
                # The core notes: once, links and code kept, the <abbr> tooltips translated.
                for name, key in (("vaeA1111", VAE_A1111), ("vaeForge", VAE_FORGE), ("hypertile", HYPERTILE),
                                  ("trainWiki", TRAIN_WIKI), ("cfgItem", CFG_ITEM),
                                  ("scrollable", FORGE_SCROLLABLE), ("settingsInUi", SETTINGS_IN_UI),
                                  ("softIntroA1111", SOFT_INTRO_A1111), ("softIntroForge", SOFT_INTRO_FORGE),
                                  ("softItem", SOFT_ITEMS[0]), ("refinerRule", REFINER_HELP[5]),
                                  ("compileItem", COMPILE_HELP[4])):
                    self.assertEqual(plain(load[name]["html"]), shown(loc[key], loc), name)
                    self.assertEqual(load[name]["writes"], 1, name)
                    self.assertEqual(load[name]["html"].count("<abbr "), key.count("<abbr "), name)
                    self.assertEqual(re.findall(r'title="([^"]*)"', load[name]["html"]),
                                     [loc[t] for t in re.findall(r"title='([^']*)'", key)], name)
                    self.assertEqual(re.findall(r'href="([^"]*)"', load[name]["html"]),
                                     re.findall(r"href=['\"]([^'\"]*)['\"]", key), name)
                # ImageStitch's note in each tab: once, its tooltip kept, no English left.
                for name, key in (("stitchT2i", STITCH_T2I), ("stitchI2i", STITCH_I2I)):
                    self.assertEqual(load[name]["html"], loc.get(key), name)
                    self.assertEqual(load[name]["writes"], 1, name)
                # Another Forge version lists other models: the page's list stays.
                for name, key, models in (("stitchOld", STITCH_T2I, "Krea2 Edit"),
                                          ("stitchNew", STITCH_I2I, "Krea2 Edit, Moss Image Edit, Future Edit")):
                    self.assertEqual(load[name]["html"],
                                     loc[key].replace("Krea2 Edit, Moss Image Edit", models), name)
                    self.assertEqual(load[name]["writes"], 1, name)
                # An <abbr> that is no part of a key stays as it is (Extensions table).
                self.assertEqual(load["abbrTh"]["writes"], 0)
                # A long note whose first sentence the WebUI translated on its own at load.
                self.assertNotEqual(loc["These settings allow you to enable PyTorch profiler during generation."],
                                    "These settings allow you to enable PyTorch profiler during generation.")
                self.assertEqual(plain(load["profiler"]["html"]), shown(loc[PROFILER], loc))
                self.assertEqual(load["profiler"]["writes"], 1)
                self.assertEqual(load["profiler"]["html"].count("<a "), 2)
                # Community blocks: once, code and bold kept; Russian stays Russian in ru_RU.
                for name, key in (("gachaLi", GACHA[1]), ("civitaiTip", CIVITAI_TIP), ("tipoEm", TIPO_AFTER),
                                  ("tacInfo", TAC_README), ("gachaTip", GACHA[-1])):
                    if loc[key] == key:
                        self.assertEqual(load[name]["writes"], 0, name)
                        self.assertEqual(plain(load[name]["html"]), plain(key), name)
                    else:
                        self.assertEqual(plain(load[name]["html"]), shown(loc[key], loc), name)
                        self.assertEqual(load[name]["writes"], 1, name)
                    self.assertEqual(load[name]["html"].count("<code>"), key.count("<code>"), name)
                self.assertNotEqual(loc["Apply"], "Apply")
                # Markdown's _..._ / *...*: the <em> gets the translation, its <p> stays as it is.
                for name in ("tipoP", "gachaTipP"):
                    self.assertEqual(load[name]["writes"], 0, name)
                    self.assertTrue(load[name]["html"].startswith("<em>"), name)
                self.assertIn('<a href="https://github.com/DominikDoom/a1111-sd-webui-tagcomplete#-features" '
                              'target="_blank">', load["tacInfo"]["html"])
                # Civitai Helper's Batch Download list in both hosts' forms and
                # Tag Autocomplete's A1111 help lines: once, markup kept.
                for name, key in (("civAllFiles", CIVITAI_ALLFILES), ("civAllVersions", CIVITAI_ALLVERSIONS),
                                  ("civSubfolder", CIVITAI_SUBFOLDER), ("civSubfolderG3", CIVITAI_SUBFOLDER_G3),
                                  ("tacFrequency", TAC_FREQUENCY), ("tacKeywords", TAC_KEYWORDS)):
                    self.assertEqual(plain(load[name]["html"]), shown(loc[key], loc), name)
                    self.assertEqual(load[name]["writes"], 1, name)
                    for tag in ("<code>", "<b>", "<br>", "<a "):
                        self.assertEqual(load[name]["html"].count(tag), key.count(tag), (name, tag))
                self.assertIn('<a href="https://github.com/mix1009/model-keyword" target="_blank">',
                              load["tacKeywords"]["html"])
                # The parameter names on the page, after the WebUI's own pass:
                # English as the extension reads them ("::Subfolder=style").
                for name, key in (("civAllFiles", CIVITAI_ALLFILES), ("civAllVersions", CIVITAI_ALLVERSIONS),
                                  ("civSubfolder", CIVITAI_SUBFOLDER), ("civSubfolderG3", CIVITAI_SUBFOLDER_G3)):
                    for step in (load, again):
                        self.assertEqual(code_texts(step[name]["html"]), re.findall(r"<code>(.*?)</code>", key), name)
                # Its paragraph is left to the WebUI, a whole text node per line in each host.
                first, second = CIVITAI_PARA.split("\n")
                self.assertEqual(unescape(load["civParaG4"]["html"]), loc[CIVITAI_PARA])
                self.assertEqual([unescape(p) for p in load["civParaG3"]["html"].split("<br>")], [loc[first], loc[second]])
                for name in ("civParaG4", "civParaG3"):
                    self.assertEqual(load[name]["writes"], 0, name)
                # A help line inside a label with a checkbox is never rewritten.
                self.assertTrue(load["boxed"]["html"].startswith('<input type="checkbox">'))
                self.assertEqual(load["boxed"]["writes"], 0)
                self.assertTrue(load["spanBoxed"]["html"].startswith('<span><input type="checkbox">'))
                self.assertEqual(load["spanBoxed"]["writes"], 0)
                # A second pass changes nothing.
                for name in ("quick", "cpu", "resize", "upscaleWrap", "upscaleP", "other", "plain", "boxed", "late",
                             "gallery", "note", "profiler", "gachaLi", "civitaiTip", "tipoP", "tipoEm",
                             "tacInfo", "gachaTipP", "gachaTip", "civParaG4", "civParaG3", "civList", "civAllFiles",
                             "civAllVersions", "civSubfolder", "civSubfolderG3", "tacFrequency", "tacKeywords",
                             "forgeStyles", "forgePreview", "forgeNone", "forgeNoNorm", "vaeA1111", "vaeForge",
                             "hypertile", "trainWiki", "cfgItem", "abbrTh", "scrollable", "settingsInUi",
                             "softIntroA1111", "softIntroForge", "softItem", "metadataDone", "refinerRule",
                             "compileItem", "stitchT2i", "stitchI2i", "stitchOld", "stitchNew", "spanBoxed"):
                    self.assertEqual(again[name], late[name], name)

    def test_many_added_nodes_stay_cheap(self):
        # The key index is built once per dictionary, not once per added node:
        # Gradio mounts a tab as thousands of single-node mutations.
        steps = self.simulate("it_IT")
        self.assertEqual(steps["flood"]["nodes"], 5000)
        self.assertLess(steps["flood"]["ms"], 400)
        # Spans added one by one to the same element (a code editor line, a
        # result list): its whole text is not read again for each of them.
        self.assertEqual(steps["spans"]["nodes"], 2000)
        self.assertEqual(steps["spans"]["reads"], 0)

    def test_no_language_selected_changes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = os.path.join(tmp, "none.json")
            with open(empty, "w", encoding="utf-8") as f:
                f.write("{}")
            proc = subprocess.run([NODE, SIM_JS, PATCH_JS, empty], capture_output=True, text=True,
                                  encoding="utf-8", timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        steps = {s["step"]: s for s in map(json.loads, proc.stdout.strip().splitlines())}
        self.assertEqual(steps["again"]["quick"]["html"], QUICK)
        self.assertEqual(steps["again"]["quick"]["writes"], 0)


if __name__ == "__main__":
    unittest.main()
