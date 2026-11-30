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
import json
import os
import re
import subprocess
import tempfile
import unittest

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
MARKUP = re.compile(r"<(b|strong|i|em|a|ins|code|u|br)\b")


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
                            self.assertFalse(data[key].startswith("("), data[key][:40])
                        else:
                            self.assertTrue(key.startswith("(") and key.endswith(")") or key.startswith("<p "), key)
                            self.assertTrue(data[key].startswith(("(", "<p ")))
                        self.assertEqual(re.findall(r"</?\w+", data[key]), re.findall(r"</?\w+", key))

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
        # Help lines (.info) are drawn "(text)", notes (OptionHTML) as they are.
        forge = os.path.isdir(os.path.join(HOST_ROOT, "modules_forge"))
        found = []
        for path in (os.path.join(HOST_ROOT, "modules", "shared_options.py"),
                     os.path.join(HOST_ROOT, "modules_forge", "shared_options.py")):
            if not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)
                        and isinstance(node.args[0].value, str) and MARKUP.search(node.args[0].value)):
                    continue
                name = getattr(node.func, "attr", getattr(node.func, "id", ""))
                text = node.args[0].value
                if name == "info":
                    found.append("(" + text + ")")
                elif name == "OptionHTML":
                    found.append(text.strip())
        self.assertGreaterEqual(len(found), 25 if forge else 2)
        self.assertIn(NOTE if forge else GALLERY, found)
        if forge:
            self.assertIn(PROFILER, found)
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
                # A long note whose first sentence the WebUI translated on its own at load.
                self.assertNotEqual(loc["These settings allow you to enable PyTorch profiler during generation."],
                                    "These settings allow you to enable PyTorch profiler during generation.")
                self.assertEqual(plain(load["profiler"]["html"]), shown(loc[PROFILER], loc))
                self.assertEqual(load["profiler"]["writes"], 1)
                self.assertEqual(load["profiler"]["html"].count("<a "), 2)
                # A help line inside a label with a checkbox is never rewritten.
                self.assertTrue(load["boxed"]["html"].startswith('<input type="checkbox">'))
                self.assertEqual(load["boxed"]["writes"], 0)
                # A second pass changes nothing.
                for name in ("quick", "cpu", "resize", "upscaleWrap", "upscaleP", "other", "plain", "boxed", "late",
                             "gallery", "note", "profiler"):
                    self.assertEqual(again[name], late[name], name)

    def test_many_added_nodes_stay_cheap(self):
        # The key index is built once per dictionary, not once per added node:
        # Gradio mounts a tab as thousands of single-node mutations.
        steps = self.simulate("it_IT")
        self.assertEqual(steps["flood"]["nodes"], 5000)
        self.assertLess(steps["flood"]["ms"], 400)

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
