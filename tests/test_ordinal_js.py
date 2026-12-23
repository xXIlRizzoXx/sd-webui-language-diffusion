"""ADetailer tabs 2..N (javascript/adetailer_ordinal_i18n.js) on a fake DOM, run with Node.

ADetailer appends " 2nd", " 3rd", ... to every label of its later tabs, so
those texts are never exact dictionary keys. The simulation lives in
tests/ordinal_sim.js; without Node these tests are skipped.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from test_flags_js import NODE

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATCH_JS = os.path.join(REPO, "javascript", "adetailer_ordinal_i18n.js")
SIM_JS = os.path.join(REPO, "tests", "ordinal_sim.js")
LOCALE_DIR = os.path.join(REPO, "localizations")
PROMPT = "ADetailer prompt\nIf blank, the main prompt is used."
NEGATIVE = "ADetailer negative prompt\nIf blank, the main negative prompt is used."


def with_ordinal(translation, ordinal):
    # The ordinal goes at the end of the first line of a placeholder.
    first, sep, rest = translation.partition("\n")
    return first + " " + ordinal + sep + rest


@unittest.skipUnless(NODE, "node not found (set LD_NODE): ADetailer ordinal script tests skipped")
class AdetailerOrdinalScriptTests(unittest.TestCase):
    def simulate(self, locale):
        target = os.path.join(LOCALE_DIR, locale + ".json") if locale else "none"
        proc = subprocess.run(
            [NODE, SIM_JS, PATCH_JS, target],
            capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return {s["step"]: s for s in map(json.loads, proc.stdout.strip().splitlines())}

    def test_later_tabs_are_translated_in_every_locale(self):
        for code in sorted(f[:-5] for f in os.listdir(LOCALE_DIR) if f.endswith(".json")):
            with self.subTest(locale=code):
                with open(os.path.join(LOCALE_DIR, code + ".json"), encoding="utf-8") as f:
                    loc = json.load(f)
                self.assertIn("2", loc["2nd"], 'keep the digit 2 in the translation of "2nd": the script changes it '
                                               "to the number of the later tabs")
                steps = self.simulate(code)
                done = steps["loaded"]
                self.assertEqual(done["tab2"], loc["ADetailer detector"] + " " + loc["2nd"])
                self.assertEqual(done["padded"], loc["Inpaint denoising strength"] + " " + loc["3rd"])
                self.assertEqual(done["prompt"], with_ordinal(loc[PROMPT], loc["3rd"]))
                self.assertEqual(done["negative"], with_ordinal(loc[NEGATIVE], loc["2nd"]))
                self.assertEqual(done["tabName2"], loc["2nd"])
                # Tabs without an ordinal key reuse the "2nd" translation.
                self.assertEqual(done["seventh"], loc["ADetailer detector"] + " " + loc["2nd"].replace("2", "7", 1))
                self.assertEqual(done["eleventh"], loc["ADetailer detector"] + " " + loc["2nd"].replace("2", "11", 1))
                self.assertEqual(done["tabName5"], loc["2nd"].replace("2", "5", 1))
                updated = steps["updated"]
                self.assertEqual(updated["added"], loc["Mask min area ratio"] + " " + loc["4th"])
                self.assertEqual(updated["tab1"], loc["ADetailer detector"] + " " + loc["3rd"])
                # A second pass changes nothing.
                self.assertEqual(steps["again"], dict(updated, step="again"))

    def test_an_ordinal_without_the_digit_gets_the_reason(self):
        # A word, or the digit of another script: the labels of the later tabs
        # stay English, and comparing them does not say why.
        with open(os.path.join(LOCALE_DIR, "it_IT.json"), encoding="utf-8") as f:
            loc = json.load(f)
        for value, expected in (("secondo", 1), ("\u0662", 1), ("n. 2", 0)):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as folder:
                with open(os.path.join(folder, "xx_XX.json"), "w", encoding="utf-8") as f:
                    json.dump(dict(loc, **{"2nd": value}), f)
                result = unittest.TestResult()
                with mock.patch.object(sys.modules[__name__], "LOCALE_DIR", folder):
                    AdetailerOrdinalScriptTests("test_later_tabs_are_translated_in_every_locale").run(result)
                self.assertEqual(result.errors, [])
                self.assertEqual(len(result.failures), expected)
                for _, text in result.failures:
                    self.assertIn('keep the digit 2 in the translation of "2nd"', text.strip().splitlines()[-1])

    def test_other_texts_are_left_alone(self):
        steps = self.simulate("it_IT")
        before, done = steps["before"], steps["loaded"]
        self.assertEqual(before["update"], 1)
        self.assertEqual(before["loaded"], 1)
        # Tab 1 (no ordinal) is the WebUI's job; unknown bases, malformed
        # ordinals, script text and anything outside the ADetailer panel stay.
        for name in ("tab1", "unknownBase", "wrongOrdinal", "noSpace", "script", "outside", "outsidePrompt", "settingText"):
            with self.subTest(text=name):
                self.assertEqual(done[name], before[name])

    def test_placeholder_set_later_by_gr_update_is_translated(self):
        # ADetailer sets the YOLO-World classes placeholder only via
        # gr.update(): an attribute change the hosts' childList observer misses.
        key = "Comma separated class names to detect, ex: 'person,cat'. default: COCO 80 classes"
        for code in ("it_IT", "zh_CN"):
            with self.subTest(locale=code):
                with open(os.path.join(LOCALE_DIR, code + ".json"), encoding="utf-8") as f:
                    loc = json.load(f)
                steps = self.simulate(code)
                done = steps["placeholder"]
                self.assertEqual(done["world"], loc[key])
                self.assertEqual(done["notKey"], "person,cat")
                self.assertEqual(done["outsideWorld"], key)
                # One observer, even though onUiLoaded ran twice.
                self.assertEqual(done["observers"], [[{"root": True, "options": {
                    "attributes": True, "attributeFilter": ["placeholder"], "subtree": True}}]])
                again = dict(steps["placeholderAgain"], step="placeholder", observers=done["observers"])
                self.assertEqual(again, done)

    def test_no_language_selected_changes_nothing(self):
        steps = self.simulate(None)
        before = dict(steps["before"])
        before.pop("update")
        before.pop("loaded")
        self.assertEqual(dict(steps["loaded"], step="before"), before)
        # Closed dropdown values (AUTOMATIC1111) stay as Gradio wrote them.
        self.assertEqual(steps["valuesAgain"]["preset"], "(none)")
        self.assertEqual(steps["valuesAgain"]["late"], "None")

    def test_nodes_mounted_outside_the_panels_are_not_walked(self):
        # The hosts report every node of the UI while it mounts. Walking each
        # reported subtree outside the ADetailer panels froze AUTOMATIC1111
        # for about a minute with a language selected.
        steps = self.simulate("it_IT")
        mounted = steps["mountOutside"]
        self.assertEqual(mounted["records"], 601)
        self.assertEqual(mounted["walks"], 0)
        # Listing thousands of keys for every reported node is what froze it.
        self.assertEqual(mounted["keyListings"], 0)
        self.assertEqual(mounted["outside"], "ADetailer detector 2nd")

    def test_closed_dropdown_values_are_translated_on_gradio_3(self):
        # AUTOMATIC1111 1.10 (Gradio 3.41): the dropdown input has no role, so
        # ADetailer's own re-translation (role="listbox", Gradio 4) skips it
        # and the selected value stayed English in the closed box.
        for code in sorted(f[:-5] for f in os.listdir(LOCALE_DIR) if f.endswith(".json")):
            with self.subTest(locale=code):
                with open(os.path.join(LOCALE_DIR, code + ".json"), encoding="utf-8") as f:
                    loc = json.load(f)
                steps = self.simulate(code)
                done = steps["valuesLoaded"]
                self.assertEqual(done["preset"], loc["(none)"])
                self.assertEqual(done["detector"], loc["None"])
                self.assertEqual(done["checkpoint"], loc["Use same checkpoint"])
                self.assertEqual(done["sampler"], loc["Use same sampler"])
                # Not a key, being typed into, Gradio 4 (ADetailer's job), a
                # textbox, or outside the ADetailer panels: left alone.
                self.assertEqual(done["notKey"], "face_yolov8n.pt")
                self.assertEqual(done["focused"], "Use same VAE")
                self.assertEqual(done["gradio4"], "(none)")
                self.assertEqual(done["textbox"], "None")
                self.assertEqual(done["outside"], "None")
                # Settings > ADetailer dropdowns too (plus.9 "Upscaler for
                # ADetailer's inpaint area"), but no other setting's.
                self.assertEqual(done["setting"], loc["Use the WebUI's img2img upscaler"])
                self.assertEqual(done["otherSetting"], "None")
                # The plus.10 subject guide's LoRA menus take typed text:
                # Gradio sends the input's text once the user edits it, so a
                # translated "None" could become a LoRA name in a <lora:...> tag.
                for step in ("valuesLoaded", "valuesChanged", "valuesBlurred", "valuesAgain"):
                    self.assertEqual(steps[step]["guideLora"], "None", step)
                self.assertEqual(steps["valuesAgain"]["lateGuide"], "None")
                # After a pick: only "change"/"blur" queue one pass, a frame later.
                self.assertEqual(steps["valuesSelect"]["frames"], 0)
                self.assertEqual(steps["valuesSelect"]["preset"], "(none)")
                self.assertEqual(steps["valuesQueued"]["frames"], 1)
                self.assertEqual(steps["valuesChanged"]["preset"], loc["(none)"])
                self.assertEqual(steps["valuesChanged"]["checkpoint"], loc["Use same checkpoint"])
                self.assertEqual(steps["valuesSelect"]["setting"], "Use the WebUI's img2img upscaler")
                self.assertEqual(steps["valuesChanged"]["setting"], loc["Use the WebUI's img2img upscaler"])
                self.assertEqual(steps["valuesLateSetting"]["lateSetting"], loc["None"])
                self.assertEqual(steps["valuesBlurred"]["focused"], loc["Use same VAE"])
                again = steps["valuesAgain"]
                self.assertEqual(again["late"], loc["None"])
                # A second pass changes nothing.
                self.assertEqual(dict(again, step="valuesBlurred", late=None, lateGuide=None),
                                 dict(steps["valuesBlurred"], late=None, lateGuide=None))

    def test_typing_in_a_translated_box_and_undoing_keeps_the_choice(self):
        # Gradio 3 compares the text of the box with its English choice when
        # the box loses the focus. A letter typed and deleted left it the
        # translation: the box was emptied and null sent, and ADetailer then
        # skipped the whole tab.
        for code in [None] + sorted(f[:-5] for f in os.listdir(LOCALE_DIR) if f.endswith(".json")):
            with self.subTest(locale=code):
                loc = {}
                if code:
                    with open(os.path.join(LOCALE_DIR, code + ".json"), encoding="utf-8") as f:
                        loc = json.load(f)
                steps = self.simulate(code)["typing"]
                sampler, upscaler = "Use same sampler", "Use the WebUI's img2img upscaler"
                tl = loc.get(sampler, sampler)
                kept = {"value": sampler, "shown": tl}
                self.assertEqual(steps["untouched"], dict(kept, seen=[]))
                # Only the exact translation goes back to English.
                self.assertEqual(steps["typedBack"], dict(kept, seen=[tl + "d", sampler]))
                self.assertEqual(steps["typedBackAgain"], steps["typedBack"])
                self.assertEqual(steps["cleared"], dict(kept, seen=["d", ""]))
                self.assertEqual(steps["setting"]["value"], upscaler)
                self.assertEqual(steps["setting"]["shown"], loc.get(upscaler, upscaler))
                self.assertEqual(steps["guideLora"], [loc.get("None", "None")])
                self.assertEqual(steps["outside"], [loc.get("None", "None")])
                self.assertEqual(steps["wrong"], {"seen": ["Eul"], "value": None, "shown": ""})


if __name__ == "__main__":
    unittest.main()
