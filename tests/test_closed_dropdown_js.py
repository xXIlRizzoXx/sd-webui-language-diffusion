"""The translated choice of a closed dropdown (javascript/closed_dropdown_i18n.js), run with Node.

The fake page lives in tests/closed_dropdown_sim.js; without Node those tests
are skipped.
"""

import json
import os
import subprocess
import unittest

from _host import REPO
from test_flags_js import NODE
from test_style import css_rules, read

SCRIPT = os.path.join(REPO, "javascript", "closed_dropdown_i18n.js")
SIM_JS = os.path.join(REPO, "tests", "closed_dropdown_sim.js")
LOCALE_DIR = os.path.join(REPO, "localizations")


@unittest.skipUnless(NODE, "node not found (set LD_NODE): closed dropdown script tests skipped")
class ClosedDropdownScriptTests(unittest.TestCase):
    def simulate(self, locale):
        target = os.path.join(LOCALE_DIR, locale + ".json") if locale else "none"
        proc = subprocess.run([NODE, SIM_JS, SCRIPT, target],
                              capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return {s["step"]: s for s in map(json.loads, proc.stdout.strip().splitlines())}

    def test_the_choice_is_translated_and_the_value_is_not(self):
        with open(os.path.join(LOCALE_DIR, "it_IT.json"), encoding="utf-8") as f:
            loc = json.load(f)
        none, same = ["None", loc["None"]], ["Use same checkpoint", loc["Use same checkpoint"]]
        self.assertNotEqual(*none)
        steps = self.simulate("it_IT")
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                self.assertEqual(steps["loaded"][gradio], none)
                self.assertEqual(steps["picked"][gradio], same)
        self.assertEqual(steps["typed"]["gradio4"], ["Use same checkpointx", None])
        self.assertEqual(steps["typed"]["gradio3"], ["my_file.safetensors", None])
        self.assertEqual(steps["mounted"]["late"], none)

    def test_the_picker_and_the_menus_of_names_are_left_alone(self):
        loaded = self.simulate("it_IT")["loaded"]
        self.assertEqual(loaded["picker"], ["None", None])
        self.assertEqual(loaded["ignored"], ["None", None])
        self.assertEqual(loaded["file"], ["my_file.safetensors", None])
        self.assertEqual(loaded["styleName"], ["None", None])

    def test_menus_whose_list_is_translated_are_not_skipped(self):
        # localization.js translates "None" in the list of the upscalers, and
        # "localization" inside another id is no language picker.
        with open(os.path.join(LOCALE_DIR, "it_IT.json"), encoding="utf-8") as f:
            none = json.load(f)["None"]
        loaded = self.simulate("it_IT")["loaded"]
        self.assertEqual(loaded["upscaler"], ["None", none])
        self.assertEqual(loaded["other"], ["None", none])

    def test_nothing_happens_without_a_language(self):
        for step in self.simulate(None).values():
            for name, state in step.items():
                if name != "step":
                    self.assertIsNone(state[1], name)


class ClosedDropdownStyleTests(unittest.TestCase):
    def test_the_own_text_is_hidden_only_while_the_translation_is_drawn(self):
        # Both rules need the attribute and a box without the focus: otherwise
        # the box would look empty, or show two texts.
        closed = ".secondary-wrap[data-ld-choice]:not(:focus-within)"
        rules = {s: d for sels, d in css_rules(read(os.path.join(REPO, "style.css"))) for s in sels
                 if "secondary-wrap[" in s}
        self.assertEqual(rules[closed + "::before"].get("content"), "attr(data-ld-choice)")
        self.assertEqual(rules[closed + "::before"].get("pointer-events"), "none")
        hiding = [s for s, d in rules.items() if "transparent" in d.get("color", "")]
        self.assertEqual(hiding, [closed + ">input"])

    def test_the_box_is_not_positioned(self):
        # Gradio 4 places the arrow against the nearest positioned ancestor:
        # a positioned box would move it over the text.
        for sels, decls in css_rules(read(os.path.join(REPO, "style.css"))):
            if any(s.endswith(".secondary-wrap[data-ld-choice]") for s in sels):
                self.assertNotIn("position", decls)


if __name__ == "__main__":
    unittest.main()
