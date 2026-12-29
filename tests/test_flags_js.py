"""Language picker script (javascript/forge_language_flags.js) on a fake DOM, run with Node.

The simulation lives in tests/flags_sim.js. Node is taken from LD_NODE, PATH or
the default Windows install folder; without it these tests are skipped.
"""

import json
import os
import re
import shutil
import subprocess
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAGS_JS = os.path.join(REPO, "javascript", "forge_language_flags.js")
SIM_JS = os.path.join(REPO, "tests", "flags_sim.js")


def find_node():
    # LD_NODE, then PATH, then the default Windows install folder (the test
    # commands may run with a PATH that holds only the system folders).
    node = os.environ.get("LD_NODE") or shutil.which("node")
    if node:
        return node
    for var in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)"):
        base = os.environ.get(var)
        if base:
            candidate = os.path.join(base, "nodejs", "node.exe")
            if os.path.isfile(candidate):
                return candidate
    return None


NODE = find_node()



def _js_block(start):
    # Body of a map in the picker script, from its "const NAME = {" line to
    # the matching closing "};" (same indentation).
    with open(FLAGS_JS, encoding="utf-8") as f:
        text = f.read().replace("\r\n", "\n")
    m = re.search(r"^([ \t]*)const %s = \{\n" % re.escape(start), text, re.M)
    return text[m.end():text.index("\n%s};" % m.group(1), m.end())]


_PAIR = re.compile(r'^\s*"([^"]+)": "([^"]+)",(?:\s*//.*)?$', re.M)


def _js_pairs(name):
    return dict(_PAIR.findall(_js_block(name)))


def _locale_codes():
    folder = os.path.join(REPO, "localizations")
    return {os.path.splitext(n)[0] for n in os.listdir(folder) if n.endswith(".json")}


class PickerNamesTests(unittest.TestCase):
    def test_gradio_3_names_match_the_setup_script(self):
        # Gradio 3 must show the same names Forge Neo gets from the setup script,
        # for "None" (English) and every shipped locale file.
        with open(os.path.join(REPO, "scripts", "language_diffusion_setup.py"), encoding="utf-8") as f:
            text = f.read()
        text = text[text.index("LOCALE_DISPLAY_NAMES = {"):]
        py = dict(_PAIR.findall(text[:text.index("}")]))
        self.assertEqual(set(py), {"None"} | _locale_codes())
        self.assertEqual(_js_pairs("RAW_CODE_TO_NAME"), py)

    def test_raw_code_maps_agree(self):
        # Gradio 3: the flag of a raw code is the flag of its name.
        names = _js_pairs("RAW_CODE_TO_NAME")
        flags = _js_pairs("RAW_CODE_TO_FLAG")
        labels = _js_pairs("LABEL_TO_CODE")
        self.assertEqual(set(flags), set(names))
        for code, flag in flags.items():
            with self.subTest(code=code):
                self.assertEqual(labels.get(names[code]), flag)

    def test_every_flag_has_an_svg(self):
        svgs = set(re.findall(r"^\s*(\w+):\s*$", _js_block("FLAG_SVG"), re.M))
        used = set(_js_pairs("LABEL_TO_CODE").values()) | set(_js_pairs("RAW_CODE_TO_FLAG").values())
        self.assertTrue(used)
        self.assertEqual(used - svgs, set())

    def test_korean_flag_is_not_a_plain_circle(self):
        # Without its four trigrams the Korean flag reads as Japan's at icon
        # size; the taegeuk is red above and blue below.
        block = _js_block("FLAG_SVG")
        kr = block[block.index("kr:"):block.index("pl:")]
        self.assertEqual(kr.count('<g transform="translate('), 4)
        self.assertIn("a4,4 0 0 0 8,0", kr)

    def test_every_locale_english_word_has_the_uk_flag(self):
        # Forge Neo shows "English" through the UI translation: the English
        # entry keeps its flag only if that word is in LABEL_TO_CODE.
        labels = _js_pairs("LABEL_TO_CODE")
        for code in sorted(_locale_codes()):
            with self.subTest(locale=code):
                with open(os.path.join(REPO, "localizations", code + ".json"), encoding="utf-8") as f:
                    english = json.load(f)["English"]
                self.assertEqual(labels.get(english), "uk")


@unittest.skipUnless(NODE, "node not found (set LD_NODE): picker script tests skipped")
class LanguagePickerScriptTests(unittest.TestCase):
    def simulate(self, gradio, scenario="default"):
        proc = subprocess.run(
            [NODE, SIM_JS, FLAGS_JS, gradio, scenario],
            capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return {s["step"]: s for s in map(json.loads, proc.stdout.strip().splitlines())}

    def test_gradio_3_raw_code_picker_gets_flags_and_reloads_after_a_pick(self):
        # AUTOMATIC1111 1.10: the input has no role and shows raw locale codes.
        steps = self.simulate("gradio3")
        self.assertEqual(steps["mounted"]["pollers"], 1)
        self.assertEqual(steps["mounted"]["indicator"], "it")
        self.assertEqual(steps["untouched-change"]["reloads"], 0)
        self.assertEqual(steps["opened"]["optionFlags"], ["flag", "flag", "flag", "-"])
        self.assertEqual(steps["picked"]["reloads"], 1)
        self.assertEqual(steps["picked"]["indicator"], "it")

    def test_unknown_locale_of_the_simulation_is_no_real_language(self):
        # The simulation needs a locale the picker does not know. A real code
        # would break these tests the day that language is added.
        with open(SIM_JS, encoding="utf-8") as f:
            codes = set(re.findall(r"\b[a-z]{2,3}_[A-Z]{2}\b", f.read()))
        self.assertEqual(codes - _locale_codes(), {"xx_XX"})

    def test_a_setting_of_another_extension_is_no_language_picker(self):
        # Its id only contains "localization": no flag, no poller, no reload.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                for step in self.simulate(gradio).values():
                    self.assertFalse(step["otherTouched"], step["step"])

    def test_unknown_locale_does_not_keep_the_name_of_another_language(self):
        # Gradio 3: the option is reused while filtering, the input always.
        steps = self.simulate("gradio3")
        self.assertEqual(steps["refiltered"]["optionTitles"][0], "Italiano")
        self.assertEqual(steps["refilteredUnknown"]["optionTitles"][0], "")
        self.assertEqual(steps["english"]["inputTitle"], "Inglese")
        self.assertEqual(steps["unknown"]["inputTitle"], "")

    def test_settings_page_instance_does_not_reload_before_apply(self):
        # Not pinned: the setting is on the Settings page, where a pick is
        # saved only by "Apply settings". Flags still apply there.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                picked = self.simulate(gradio, "settings-page")["picked"]
                self.assertEqual(picked["reloads"], 0)
                self.assertEqual(picked["indicator"], "de")
                self.assertIn("flag", picked["optionFlags"])

    def test_english_entry_has_no_do_nothing_tooltip(self):
        # AUTOMATIC1111 hints.js titles "None" as "Do not do anything special";
        # on Gradio 3 the English entry and the input hold that raw code.
        steps = self.simulate("gradio3", "tooltip")
        self.assertEqual(steps["hovered"]["options"], ["Inglese", "Italiano", "Deutsch", ""])
        self.assertEqual(steps["hovered"]["input"], "Inglese")
        self.assertEqual(steps["relisted"]["input"], "Inglese")
        # Forge Neo (Gradio 4): no title set by the picker script.
        steps = self.simulate("gradio4", "tooltip")
        self.assertEqual(steps["hovered"]["options"], ["", "", ""])
        self.assertEqual(steps["hovered"]["input"], "")

    def test_gradio_3_picker_shows_language_names_like_forge_neo(self):
        # The list and the closed input show the names Forge Neo shows
        # ("English" through the UI translation); the raw codes stay the
        # stored values, which Gradio 3 reads on click and the poller compares.
        steps = self.simulate("gradio3")
        names = ["✓|Inglese", "✓|Italiano", "✓|Deutsch", "✓|xx_XX"]
        values = ["None", "it_IT", "de_DE", "xx_XX"]
        self.assertEqual(steps["opened"]["optionLabels"], names)
        self.assertEqual(steps["opened"]["optionValues"], values)
        self.assertEqual(steps["opened"]["optionFlags"], ["flag", "flag", "flag", "-"])
        # Svelte reuses an option for another choice while filtering.
        self.assertEqual(steps["refiltered"]["optionLabels"][0], "✓|Italiano")
        self.assertEqual(steps["unfiltered"]["optionLabels"], names)
        self.assertEqual(steps["mounted"]["indicatorName"], "Italiano")
        self.assertEqual(steps["english"]["indicatorName"], "Inglese")
        self.assertTrue(steps["english"]["named"])
        self.assertEqual(steps["english"]["inputValue"], "None")
        # Unknown locale: no flag, no name, the raw code stays visible.
        self.assertIsNone(steps["unknown"]["indicatorName"])
        self.assertFalse(steps["unknown"]["named"])
        self.assertEqual(steps["picked"]["inputValue"], "it_IT")
        self.assertEqual(steps["picked"]["indicatorName"], "Italiano")
        self.assertEqual(steps["picked"]["reloads"], 1)

    def test_gradio_4_labels_unchanged_and_raw_codes_never_count_as_a_pick(self):
        # Forge Neo: role=listbox, (label, value) choices; the raw code that
        # shows while mounting must not be read as a language pick.
        steps = self.simulate("gradio4")
        self.assertEqual(steps["mounted"]["reloads"], 0)
        self.assertEqual(steps["opened"]["optionFlags"], ["flag", "flag", "flag"])
        self.assertIsNone(steps["raw-code"]["indicator"])
        self.assertEqual(steps["after-raw"]["reloads"], 0)
        self.assertEqual(steps["picked"]["reloads"], 1)
        # Labels already come from the (label, value) choices: untouched.
        self.assertEqual(steps["picked"]["optionLabels"], ["Inglese", "Italiano", "Deutsch"])
        self.assertIsNone(steps["picked"]["indicatorName"])
        self.assertFalse(steps["picked"]["named"])

    def test_pick_after_typing_a_filter_reloads_once(self):
        # Typed text is not a pick, even the exact label while still typing;
        # the option picked after it is (Gradio has saved it by then).
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "typed")
                self.assertEqual(steps["typing"]["reloads"], 0)
                self.assertEqual(steps["picked"]["reloads"], 1)

    def test_typing_then_leaving_without_a_pick_does_not_reload(self):
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "typed-blur")
                self.assertEqual(steps["left"]["reloads"], 0)
                self.assertEqual(steps["picked"]["reloads"], 1)

    def test_picks_to_and_from_a_locale_of_another_extension_reload(self):
        for gradio in ("gradio3", "gradio4"):
            for scenario in ("thirdparty-to", "thirdparty-from"):
                with self.subTest(gradio=gradio, scenario=scenario):
                    steps = self.simulate(gradio, scenario)
                    self.assertEqual(steps["opened"]["reloads"], 0)
                    self.assertEqual(steps["picked"]["reloads"], 1)

    def test_mount_after_an_early_click_is_not_a_pick(self):
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "mount-click")
                self.assertEqual(steps["mounted"]["reloads"], 0)
                self.assertEqual(steps["picked"]["reloads"], 1)

    def test_first_pick_reloads_when_the_saved_locale_is_not_listed(self):
        # The saved locale is not among the choices (a removed language pack):
        # Gradio 4.40 shows an empty box. A click or Enter on an option is a
        # pick that the host saves, so it reloads like any other pick.
        for gradio in ("gradio3", "gradio4"):
            for scenario in ("missing-locale", "missing-locale-enter"):
                with self.subTest(gradio=gradio, scenario=scenario):
                    steps = self.simulate(gradio, scenario)
                    self.assertEqual(steps["mounted"]["reloads"], 0)
                    self.assertEqual(steps["picked"]["reloads"], 1)

    def test_reused_option_gets_the_flag_of_its_new_language(self):
        # Filtering reuses the first option element for another language.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "refilter-flags")
                uk, it = steps["opened"]["optionFlagSrcs"][:2]
                self.assertEqual(len(uk), 1)
                self.assertNotEqual(uk, it)
                self.assertEqual(steps["filtered"]["optionFlagSrcs"][0], it)
                self.assertEqual(steps["again"]["optionFlagSrcs"][0], it)
                # Unknown code: the stale flag goes, no new one.
                self.assertEqual(steps["unknown"]["optionFlagSrcs"][0], [])
                self.assertEqual(steps["unknown"]["optionFlagSrcs"][1], it)
                self.assertEqual(steps["unknown"]["reloads"], 0)

    def assert_decorated(self, gradio, step):
        self.assertEqual(step["optionFlags"], ["flag", "flag", "flag", "-"] if gradio == "gradio3" else ["flag"] * 3)
        if gradio == "gradio3":
            self.assertEqual(step["optionLabels"], ["✓|Inglese", "✓|Italiano", "✓|Deutsch", "✓|xx_XX"])
        self.assertEqual(step["reloads"], 0)

    def test_list_reopened_from_the_keyboard_gets_names_and_flags(self):
        # Escape then ArrowDown: Svelte builds a new list with the raw
        # choices and fires no click, focus or input event.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "keyboard-reopen")
                self.assert_decorated(gradio, steps["opened"])
                self.assert_decorated(gradio, steps["reopened"])

    def test_list_rebuilt_without_any_event_is_decorated_once(self):
        # The decoration must not depend on any event, and repeating it on
        # an open list changes nothing.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "silent-rebuild")
                self.assert_decorated(gradio, steps["rebuilt"])
                self.assert_decorated(gradio, steps["idle"])
                self.assertEqual(steps["idle"]["images"], steps["rebuilt"]["images"])
                self.assertEqual(steps["idle"]["images"], 3)
                self.assertEqual(steps["idle-writes"]["writes"], 0)

    def test_picker_mounted_after_the_poll_gave_up_is_bound_on_ui_loaded(self):
        # AUTOMATIC1111 with a large dictionary can build the UI a minute
        # after load, long after the script's short poll stops.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "late-mount")
                self.assertIsNone(steps["mounted-late"]["indicator"])
                self.assert_decorated(gradio, steps["ui-loaded"])
                self.assertIsNotNone(steps["ui-loaded"]["indicator"])

    def test_host_update_after_a_touch_without_a_pick_does_not_reload(self):
        # Forge Neo fills the saved settings in a few seconds after the page
        # appears; a click on the picker before that is not a pick.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "host-swap")
                self.assertEqual(steps["host-update"]["reloads"], 0)
                self.assertEqual(steps["picked"]["reloads"], 1)

    def test_pick_of_the_shown_language_is_forgotten_once_the_list_closes(self):
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                self.assertEqual(self.simulate(gradio, "same-pick")["host-update"]["reloads"], 0)

    def test_enter_after_escape_still_reloads(self):
        # After Escape both Gradio versions pick the highlighted option on
        # Enter although the list is closed.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                self.assertEqual(self.simulate(gradio, "escape-enter")["picked"]["reloads"], 1)

    def test_lists_of_other_dropdowns_get_no_flags(self):
        # Gradio 4 gives every dropdown aria-controls="dropdown-options":
        # an element with that id elsewhere is not the picker's list.
        for gradio in ("gradio3", "gradio4"):
            with self.subTest(gradio=gradio):
                steps = self.simulate(gradio, "foreign-list")
                self.assert_decorated(gradio, steps["opened"])
                clean = [{"cls": False, "images": 0}] * 2
                self.assertEqual(steps["foreign-open"]["lists"], clean)
                self.assertEqual(steps["foreign-closed"]["lists"], clean)


# A top bar where the whole picker needs 1420 px and the flag alone 1080 px.
FIT_SIM = """
const cls = new Set(), log = [];
let width = 0, observed = 0, notify;
const bar = { classList: { add: (c) => cls.add(c), remove: (c) => cls.delete(c) }, get offsetWidth() { return width; } };
const item = { getBoundingClientRect: () => ({ top: 0, bottom: 64 }) };
const picker = {
    getBoundingClientRect: () => ({ top: width >= (cls.has("forge-flag-only") ? 1080 : 1420) ? 0 : 79 }),
    closest: () => bar,
};
const rows = [{ firstElementChild: item, children: [item] }, { contains: (el) => el === picker }];
bar.querySelectorAll = () => (ROWS === 2 ? rows : []);
const requestAnimationFrame = (f) => f();
class ResizeObserver { constructor(f) { notify = f; } observe() { observed++; } }
FUNCTION
fitTopBar(picker);
for (const w of [1900, 1300, 1000, 1300, 0, 1900]) {
    width = w;
    if (notify) notify();
    log.push(cls.has("forge-flag-only"));
}
console.log(JSON.stringify({ log, observed }));
"""


@unittest.skipUnless(NODE, "Node.js not found: top bar fit check skipped")
class TopBarFitTests(unittest.TestCase):
    def fit(self, rows):
        with open(FLAGS_JS, encoding="utf-8") as f:
            text = f.read().replace("\r\n", "\n")
        start = text.index("    function fitTopBar(")
        function = text[start:text.index("\n    }\n", start) + 7]
        script = FIT_SIM.replace("ROWS", str(rows)).replace("FUNCTION", function)
        out = subprocess.run([NODE, "-e", script], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_only_the_flag_when_the_name_does_not_fit(self):
        # Wide: whole. Narrow: flag. Too narrow for the flag: whole, below.
        # 0 is a closed accordion. The bar and the first row are watched.
        self.assertEqual(self.fit(2), {"log": [False, True, False, True, False, False], "observed": 2})

    def test_a_bar_with_one_row_is_left_alone(self):
        self.assertEqual(self.fit(1), {"log": [False] * 6, "observed": 0})


if __name__ == "__main__":
    unittest.main()
