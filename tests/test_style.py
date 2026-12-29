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
        sels = [re.sub(r"\s*>\s*", ">", " ".join(s.split())) for s in re.split(r",(?![^()]*\))", selectors)]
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
            if PICKER in sels:
                self.assertEqual(sorted(sels), sorted([PICKER, PICKER_IN_ROW]))
                self.assertEqual(decls.get("margin-left"), "auto")
                self.assertEqual(decls.get("flex"), "0 0 auto")
                break
        else:
            self.fail("picker rule not found in style.css")

    def test_picker_goes_back_to_the_first_row_of_forge_neo(self):
        # The two rows of the host become one line that wraps, only while the
        # picker is pinned: no rule may reach a bar without it.
        rules = {s: decls for sels, decls in css_rules(read(os.path.join(REPO, "style.css"))) for s in sels
                 if ":has(" in s and not s.startswith("#quicksettings.forge-flag-only ")}
        pinned = "#quicksettings:has(.quicksettings_row>#setting_localization)"
        self.assertTrue(rules)
        for selector in rules:
            with self.subTest(selector=selector):
                self.assertTrue(selector.startswith(pinned))
        self.assertEqual(rules[pinned].get("flex-flow"), "row wrap")
        self.assertEqual(rules[pinned + ">.quicksettings_row"], {"display": "contents"})

    def test_picker_and_its_refresh_button_wrap_together(self):
        rules = [(sels, decls) for sels, decls in css_rules(read(os.path.join(REPO, "style.css")))]
        room = [d["margin-right"] for sels, d in rules if sels == [PICKER_IN_ROW]]
        back = [d["margin-left"] for sels, d in rules if sels == ["#quicksettings .quicksettings_row>#refresh_localization"]]
        self.assertEqual(len(room), 1)
        self.assertEqual(back, ["-" + room[0]])

    def test_picker_width_is_set_only_in_the_top_bar(self):
        # On the Settings page of AUTOMATIC1111 a narrow input leaves the arrow
        # in the middle of a box as wide as the page.
        for sels, decls in css_rules(read(os.path.join(REPO, "style.css"))):
            for selector in sels:
                if "#setting_localization" in selector and selector.endswith("input") and "width" in decls:
                    with self.subTest(selector=selector):
                        self.assertTrue(selector.startswith("#quicksettings"))

    def test_flag_only_picker_opens_a_full_list(self):
        # The class set by forge_language_flags.js in a narrow window hides the
        # name in the closed picker only; the list keeps flags and names.
        rules = {s: decls for sels, decls in css_rules(read(os.path.join(REPO, "style.css"))) for s in sels
                 if "forge-flag-only" in s}
        for selector in rules:
            with self.subTest(selector=selector):
                self.assertTrue(selector.startswith("#quicksettings.forge-flag-only "))
        bar = "#quicksettings.forge-flag-only "
        self.assertEqual(rules[bar + ".quicksettings_row>#setting_localization input"].get("width"), "3.6em")
        self.assertEqual(rules[bar + "#setting_localization ul.options"].get("width"), "158px !important")
        self.assertEqual(rules[bar + "#setting_localization ul.options li.item"], {"width": "100% !important"})

    def test_flag_only_picker_hides_its_text_only_behind_a_flag(self):
        # A locale of another extension has no flag: with its code hidden too
        # the box would be empty. The text typed to filter the list
        # shows too: forge_language_flags.js removes the flag meanwhile.
        hiding = [s for sels, decls in css_rules(read(os.path.join(REPO, "style.css"))) for s in sels
                  if "forge-flag-only" in s and decls.get("color") == "transparent"]
        self.assertTrue(hiding)
        for selector in hiding:
            self.assertIn(".wrap:has(>.forge-flag-indicator)", selector)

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
