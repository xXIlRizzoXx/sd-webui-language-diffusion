"""Texts with an emoji in them (javascript/hints_i18n_patch.js, fourth part) on a fake DOM, run with Node.

Both hosts' localization.js skip every text node that holds an emoji, so
Booru Tags Gacha's buttons ("🎲 Set [gacha]") and Settings labels such as
"What directory the [📂] button opens" stayed English unless another
extension translated them. The simulation (tests/emoji_sim.js) runs the
host's real localization.js when LD_HOST_ROOT points to a host, a stub with
the same emoji rule otherwise, with and without ADetailer Ultimate's emoji
script. Without Node these tests are skipped.
"""

import json
import os
import shutil
import subprocess
import tempfile
import unittest

from _host import HOST_ROOT
from test_flags_js import NODE

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATCH_JS = os.path.join(REPO, "javascript", "hints_i18n_patch.js")
SIM_JS = os.path.join(REPO, "tests", "emoji_sim.js")
LOCALE_DIR = os.path.join(REPO, "localizations")
# Simulated text nodes with an emoji that is a key.
EMOJI_KEYS = {
    "setGacha": "🎲 Set [gacha]",
    "replace": "🔄 Replace Prompt",
    "favorite": "⭐ Favorite",
    "autoGacha": "⚡ Auto-Gacha on Generate",
    "folder": "What directory the [📂] button opens",
    "upscale": "When using the [✨] button, insert the upscaled image to the gallery",
    "pasteGuard": 'Block "Read generation parameters" (↙️) when the negative prompt is not empty',
}


def host_script():
    """The host's real localization.js, or the stub."""
    path = os.path.join(HOST_ROOT, "javascript", "localization.js") if HOST_ROOT else ""
    return path if path and os.path.isfile(path) else "stub"


def emoji_script():
    """ADetailer Ultimate's emoji script installed in the host, or the stub."""
    path = os.path.join(HOST_ROOT, "extensions", "adetailer", "javascript", "localize_emoji_buttons.js") if HOST_ROOT else ""
    return path if path and os.path.isfile(path) else "stub"


def locale_codes():
    return sorted(f[:-5] for f in os.listdir(LOCALE_DIR) if f.endswith(".json"))


def load_locale(code):
    with open(os.path.join(LOCALE_DIR, code + ".json"), encoding="utf-8") as f:
        return json.load(f)


@unittest.skipUnless(NODE, "node not found (set LD_NODE): emoji text script tests skipped")
class EmojiTextScriptTests(unittest.TestCase):
    def simulate(self, locale, emoji="none", patch=PATCH_JS, host=None):
        target = locale if locale is None or os.path.isabs(locale) else os.path.join(LOCALE_DIR, locale + ".json")
        proc = subprocess.run(
            [NODE, SIM_JS, patch, target or "none", host or host_script(), emoji],
            capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return {s["step"]: s for s in map(json.loads, proc.stdout.strip().splitlines())}

    def test_emoji_texts_are_translated_without_another_extension(self):
        for code in locale_codes():
            with self.subTest(locale=code):
                loc = load_locale(code)
                steps = self.simulate(code)
                done = steps["loaded"]
                for name, key in EMOJI_KEYS.items():
                    self.assertEqual(done[name], loc[key], name)
                    self.assertEqual(done["writes"][name], 1, name)
                # The host still translates plain texts, once.
                self.assertEqual(done["width"], loc["Width"])
                self.assertEqual(done["writes"]["width"], 1)
                # Emoji text that is no key, the prompt box and a style entry stay.
                self.assertEqual(done["noKey"], "🎲 my own button")
                self.assertEqual(done["prompt"], "🎲 Set [gacha]")
                self.assertEqual(done["style"], "⭐ Favorite")
                self.assertLessEqual(done["rounds"], 2)
                late = steps["late"]
                self.assertEqual(late["lateAppend"], loc["➕ Append Prompt"])
                self.assertEqual(late["lone"], loc["🔄 Replace Prompt"])
                self.assertEqual(late["lateWidth"], loc["Width"])
                # Reported again: nothing is written twice.
                again = steps["again"]
                self.assertEqual(dict(again, step=None, rounds=None), dict(late, step=None, rounds=None))

    def test_text_in_an_editable_area_is_never_translated(self):
        # AUTOMATIC1111's "Custom code" script (--allow-code): the code editor
        # puts every word in its own span and reads the page back, so a
        # translated "None" or "or" changed the code sent to Python.
        for code in locale_codes():
            with self.subTest(locale=code):
                loc = load_locale(code)
                steps = self.simulate(code)
                for name, step in (("codeWord", "loaded"), ("codeEmoji", "loaded"), ("lateCodeWord", "late"),
                                   ("lateCodeEmoji", "late"), ("typedWord", "late"), ("typedText", "late"),
                                   ("cell", "late")):
                    self.assertEqual(steps[step][name], "🎲 Set [gacha]" if name.endswith("Emoji") else "None", name)
                    self.assertEqual(steps["inPlace"]["writes"][name], 0, name)
                # The same word anywhere else, also in a part of the editor
                # the user cannot type in, is still translated.
                self.assertEqual(steps["loaded"]["plain"], loc["None"])
                self.assertEqual(steps["loaded"]["codeWidget"], loc["None"])
                self.assertEqual(steps["late"]["lateCodeWidget"], loc["None"])

    def test_loads_without_the_host_function(self):
        # A host whose localization.js has no canBeTranslated: the script must
        # still load and translate the emoji texts.
        tmp = tempfile.mkdtemp(prefix="ld-nohost-")
        try:
            path = os.path.join(tmp, "localization.js")
            with open(path, "w", encoding="utf-8") as f:
                f.write("var ignore_ids_for_localization = {};\n")
            done = self.simulate("it_IT", host=path)["loaded"]
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(done["setGacha"], load_locale("it_IT")["🎲 Set [gacha]"])
        self.assertEqual(done["codeEmoji"], "🎲 Set [gacha]")

    def test_booru_tip_names_the_button_as_drawn(self):
        # The translated Booru tip (third part) names the translated button: the
        # button must show that same text on the page.
        for code in locale_codes():
            with self.subTest(locale=code):
                loc = load_locale(code)
                self.assertEqual(self.simulate(code)["loaded"]["setGacha"], loc["🎲 Set [gacha]"])

    def test_same_result_with_adetailer_emoji_script(self):
        # ADetailer Ultimate translates the same nodes: whichever runs first,
        # each node is written once and the page settles.
        for code in ("it_IT", "ru_RU", "zh_CN"):
            with self.subTest(locale=code):
                alone = self.simulate(code)
                both = self.simulate(code, emoji_script())
                for step in ("loaded", "late", "again"):
                    for name in EMOJI_KEYS:
                        self.assertEqual(both[step][name], alone[step][name], (step, name))
                        self.assertEqual(both[step]["writes"][name], 1, (step, name))
                    self.assertLessEqual(both[step]["rounds"], 3)

    def test_translation_that_is_another_key_is_not_written(self):
        tmp = tempfile.mkdtemp(prefix="ld-emoji-")
        try:
            path = os.path.join(tmp, "xx_XX.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"🎲 Loop A": "🎲 Loop B", "🎲 Loop B": "🎲 Loop A", "Width": "W"}, f, ensure_ascii=False)
            done = self.simulate(path)["loaded"]
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(done["loop"], "🎲 Loop A")
        self.assertEqual(done["writes"]["loop"], 0)
        self.assertEqual(done["width"], "W")

    def test_texts_rewritten_in_place_are_translated(self):
        # Gradio changes a button's text on the node already there (Svelte's
        # set_data): no node is added, so the host never sees it. Booru Tags
        # Gacha's "Check sites" said "Checking…" in English and stayed
        # "Check sites" until the page was reloaded.
        for code in locale_codes():
            with self.subTest(locale=code):
                loc = load_locale(code)
                steps = self.simulate(code)
                self.assertEqual(steps["loaded"]["checkSites"], loc["Check sites"])
                self.assertEqual(steps["checking"]["checkSites"], loc["Checking…"])
                done = steps["inPlace"]
                self.assertEqual(done["checkSites"], loc["Check sites"])
                # The host's write at load and one write per change; the
                # change caused by the write itself is left alone.
                self.assertEqual(done["writes"]["checkSites"], 3)
                self.assertLessEqual(steps["checking"]["rounds"], 2)
                self.assertLessEqual(done["rounds"], 2)
                # A text box, a menu entry the host leaves alone, a code editor
                # line and an emoji text (ADetailer Ultimate's job) stay as written.
                self.assertEqual(done["prompt"], "Check sites")
                self.assertEqual(done["style"], "Check sites")
                self.assertEqual(done["editable"], "Width")
                self.assertEqual(done["setGacha"], "🎲 Set [gacha]")
                for name in ("prompt", "style", "editable", "setGacha", "number", "width", "folder"):
                    self.assertEqual(done["writes"][name], steps["again"]["writes"][name], name)

    def test_in_place_rules_follow_the_host(self):
        # Numbers stay, and a text the host has just translated is never
        # translated a second time, even when it is itself a key.
        tmp = tempfile.mkdtemp(prefix="ld-inplace-")
        try:
            path = os.path.join(tmp, "xx_XX.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"12": "twelve", "Foo": "Bar", "Bar": "Baz", "Check sites": "CS", "Checking…": "CK"}, f,
                          ensure_ascii=False)
            steps = self.simulate(path)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        # The host's own write at load ("Foo" -> "Bar") is left alone.
        self.assertEqual(steps["loaded"]["chain"], "Bar")
        self.assertEqual(steps["loaded"]["writes"]["chain"], 1)
        self.assertEqual(steps["inPlace"]["number"], "12")
        self.assertEqual(steps["inPlace"]["writes"]["number"], 0)
        self.assertEqual(steps["checking"]["checkSites"], "CK")
        self.assertEqual(steps["inPlace"]["checkSites"], "CS")

    def test_translation_that_is_the_key_plus_a_space_settles(self):
        # "Model:" -> "Model: " (a LoRA's metadata table): the host's own
        # write trims back to the key, so it must not be written again and
        # again (the page froze in a mutation loop).
        tmp = tempfile.mkdtemp(prefix="ld-space-")
        try:
            path = os.path.join(tmp, "xx_XX.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"Model:": "Model: ", "Check sites": "CS", "Checking…": "CK"}, f, ensure_ascii=False)
            steps = self.simulate(path)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(steps["loaded"]["model"], "Model: ")
        self.assertEqual(steps["loaded"]["writes"]["model"], 1)
        self.assertEqual(steps["again"]["writes"]["model"], 1)
        # Gradio rewrites it in place: translated once, then it settles.
        self.assertEqual(steps["inPlace"]["model"], "Model: ")
        self.assertEqual(steps["inPlace"]["writes"]["model"], 2)
        self.assertLessEqual(steps["inPlace"]["rounds"], 2)
        # Other in-place changes are still translated.
        self.assertEqual(steps["inPlace"]["checkSites"], "CS")
        for code in locale_codes():
            with self.subTest(locale=code):
                loc = load_locale(code)
                steps = self.simulate(code)
                self.assertEqual(steps["loaded"]["model"], loc["Model:"])
                self.assertEqual(steps["loaded"]["writes"]["model"], 1)
                self.assertEqual(steps["inPlace"]["model"], loc["Model:"])
                self.assertEqual(steps["inPlace"]["writes"]["model"], 2)

    def test_in_place_with_adetailer_emoji_script(self):
        # ADetailer Ultimate also watches text changes: each change is still
        # written once and the page settles.
        for code in ("it_IT", "ja_JP"):
            with self.subTest(locale=code):
                loc = load_locale(code)
                steps = self.simulate(code, emoji_script())
                self.assertEqual(steps["checking"]["checkSites"], loc["Checking…"])
                self.assertEqual(steps["inPlace"]["checkSites"], loc["Check sites"])
                self.assertEqual(steps["inPlace"]["writes"]["checkSites"], 3)
                self.assertLessEqual(steps["inPlace"]["rounds"], 3)

    def test_no_language_selected_changes_nothing(self):
        steps = self.simulate(None)
        for step in ("loaded", "late", "again", "checking", "inPlace"):
            self.assertEqual(set(steps[step]["writes"].values()), {0}, step)
        self.assertEqual(steps["loaded"]["setGacha"], "🎲 Set [gacha]")


if __name__ == "__main__":
    unittest.main()
