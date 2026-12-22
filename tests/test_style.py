"""style.css: the top-bar picker keeps its own size on every host."""

import os
import re
import unittest

from _host import HOST_ROOT, REPO

# AUTOMATIC1111 and older Forge Neo: the settings are direct children of
# #quicksettings. Forge Neo since December 2026: #quicksettings is a column of
# two .quicksettings_row rows, with the pinned settings in the second one.
PICKER = "#quicksettings>div#setting_localization"
PICKER_IN_ROW = "#quicksettings .quicksettings_row>div#setting_localization"


def css_rules(text):
    """(selector list, {property: value}) for each plain rule of a stylesheet."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    rules = []
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", text):
        decls = {}
        for decl in body.split(";"):
            if ":" in decl:
                prop, value = decl.split(":", 1)
                decls[prop.strip().lower()] = " ".join(value.split())
        sels = [re.sub(r"\s*>\s*", ">", " ".join(s.split())) for s in selectors.split(",")]
        rules.append((sels, decls))
    return rules


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class PickerStyleTests(unittest.TestCase):
    def picker_decls(self):
        for sels, decls in css_rules(read(os.path.join(REPO, "style.css"))):
            if PICKER in sels:
                return decls
        self.fail(PICKER + " rule not found in style.css")

    def test_picker_rule_covers_both_top_bar_structures(self):
        # One rule for both, so the two layouts cannot drift apart.
        for sels, decls in css_rules(read(os.path.join(REPO, "style.css"))):
            if PICKER in sels or PICKER_IN_ROW in sels:
                self.assertEqual(sorted(sels), sorted([PICKER, PICKER_IN_ROW]))
                self.assertEqual(decls.get("margin-left"), "auto")
                self.assertEqual(decls.get("flex"), "0 0 auto")
                break
        else:
            self.fail("picker rule not found in style.css")

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, "modules", "ui_settings.py")),
                         "LD_HOST_ROOT not set: host layout check skipped")
    def test_picker_rule_reaches_the_host_top_bar(self):
        # The parent of the pinned settings, from the host's own source.
        source = read(os.path.join(HOST_ROOT, "modules", "ui_settings.py"))
        body = re.search(r"\n    def add_quicksettings\(.*?(?=\n    def )", source, re.S).group(0)
        containers = re.findall(r"with gr\.\w+\(([^\n]*)\)", body[:body.index("create_setting_component(")])
        self.assertTrue(containers, body)
        expected = {'elem_id="quicksettings"': PICKER, 'elem_classes="quicksettings_row"': PICKER_IN_ROW}
        wanted = [sel for attr, sel in expected.items() if attr in containers[-1]]
        self.assertEqual(len(wanted), 1, "unknown top-bar structure: " + containers[-1])
        selectors = [s for sels, _ in css_rules(read(os.path.join(REPO, "style.css"))) for s in sels]
        self.assertIn(wanted[0], selectors)

    def test_picker_min_width_beats_host_important_rules(self):
        # AUTOMATIC1111 1.10 forces `#quicksettings > div.gradio-dropdown
        # { min-width: 24em !important }`: a normal declaration loses to it
        # whatever its specificity, so LD's own min-width must be !important.
        decls = self.picker_decls()
        self.assertTrue(decls.get("min-width", "").endswith("!important"), decls)
        # Same effective value as Forge Neo's own rule for the top-bar items
        # (`#quicksettings .quicksettings_row>*`, once `#quicksettings>*`), so
        # the picker looks the same on both hosts.
        self.assertEqual(decls["min-width"], "unset !important")
        self.assertEqual(decls.get("max-width"), "14em")

    @unittest.skipUnless(HOST_ROOT and os.path.isfile(os.path.join(HOST_ROOT, "style.css")),
                         "LD_HOST_ROOT not set: host stylesheet check skipped")
    def test_no_host_important_quicksettings_size_rule_wins(self):
        decls = self.picker_decls()
        found = 0
        for sels, host_decls in css_rules(read(os.path.join(HOST_ROOT, "style.css"))):
            # Only rules that target the top-bar items themselves
            # (e.g. `#quicksettings>*`), not their descendants.
            if not any(re.fullmatch(r"#quicksettings(?: \.quicksettings_row)?>[^\s>+~]+", s) for s in sels):
                continue
            found += 1
            for prop in ("min-width", "max-width", "width"):
                value = host_decls.get(prop, "")
                if value.endswith("!important"):
                    with self.subTest(selector=sels, prop=prop):
                        self.assertTrue(decls.get(prop, "").endswith("!important"),
                                        f"host {sels} sets {prop}: {value}")
        self.assertTrue(found, "no top-bar rule recognised in the host stylesheet")


if __name__ == "__main__":
    unittest.main()
