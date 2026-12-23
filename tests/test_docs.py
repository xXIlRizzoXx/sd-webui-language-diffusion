"""The user documentation must match the shipped files and behaviour.

README.md is the only user guide: its figures (locales, keys per locale,
file sizes) are checked against localizations/*.json, and its how-to
steps against what the startup script and the picker script really do.
"""

import glob
import json
import os
import re
import shutil
import tempfile
import unittest
from unittest import mock

from test_locales import TOOLTIP_PAIRS

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(REPO, "README.md")
FLAGS_JS = os.path.join(REPO, "javascript", "forge_language_flags.js")
ISSUE_TEMPLATES = sorted(glob.glob(os.path.join(REPO, ".github", "ISSUE_TEMPLATE", "*.md")))
NEW_LANGUAGE_TEMPLATE = os.path.join(REPO, ".github", "ISSUE_TEMPLATE", "new-language.md")
TRANSLATION_FIX_TEMPLATE = os.path.join(REPO, ".github", "ISSUE_TEMPLATE", "translation-fix.md")
LOCALE_FILES = sorted(glob.glob(os.path.join(REPO, "localizations", "*.json")))
# The Languages column of a fully translated extension: "**N / N**".
ALL_LOCALES = re.escape("**%d / %d**" % (len(LOCALE_FILES), len(LOCALE_FILES)))

# The labels the GitHub repository has: the default ones. GitHub does not add
# a label that does not exist, so create a new one there before listing it.
GITHUB_LABELS = {
    "bug", "documentation", "duplicate", "enhancement", "good first issue",
    "help wanted", "invalid", "question", "wontfix",
}

# The day each release was published on GitHub (a tag can be older).
PUBLISHED = {
    "v2.3.0": "2026-12-02", "v2.2.1": "2026-11-30", "v2.2.0": "2026-11-30",
    "v2.2.0-beta.1": "2026-11-26", "v2.1.1": "2026-11-25", "v2.1.0": "2026-11-09",
    "v2.1.0-beta.1": "2026-10-24", "v2.0.0": "2026-10-21", "v1.1.2": "2026-07-13",
    "v1.1.2-beta.2": "2026-07-10", "v1.1.2-beta.1": "2026-07-09", "v1.1.1": "2026-07-03",
    "v1.1.0": "2026-06-27", "v1.0.0": "2026-05-22",
}

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
}

# A sentence that states how many languages there are: "all 10 languages".
LOCALE_COUNT = re.compile(
    r"\b(\w+)\s+(?:complete\s+)?(?:JSON files|languages|locales|locale dictionaries"
    r"|files live)\b", re.IGNORECASE)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read().replace("\r\n", "\n")


def _flat(text):
    # Markdown wraps sentences over several lines: compare on one line.
    return re.sub(r"\s+", " ", text)


def _section(text, heading):
    start = text.index(heading)
    end = text.find("\n#", start + len(heading))
    return text[start:end if end != -1 else len(text)]


def _published_kib(path):
    # Size of the file as git stores and ships it (LF line endings).
    with open(path, "rb") as f:
        return len(f.read().replace(b"\r\n", b"\n")) / 1024


class ReadmeFiguresTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _read(README)
        cls.flat = _flat(cls.readme)
        cls.keys = set()
        for path in LOCALE_FILES:
            with open(path, encoding="utf-8") as f:
                cls.keys |= set(json.load(f))

    def test_locale_counts_match_the_locale_files(self):
        # The rows of the release table tell the past: their counts stay.
        current = _flat(re.sub(r"^\| v\d.*$", "", self.readme, flags=re.MULTILINE))
        found = []
        for match in LOCALE_COUNT.finditer(current):
            word = match.group(1).lower()
            number = int(word) if word.isdigit() else NUMBER_WORDS.get(word)
            if number is not None:
                found.append((match.group(0), number))
        self.assertTrue(found)
        for phrase, number in found:
            with self.subTest(phrase=phrase):
                self.assertEqual(number, len(LOCALE_FILES))

    def test_a_new_language_leaves_the_release_history_alone(self):
        # One more language changes the counts of today, not the row of a
        # release that shipped with the languages of its day.
        n = len(LOCALE_FILES)
        history = _section(self.readme, "## Releases")
        self.assertRegex(history, r"(?m)^\| v2\.3\.0 .* in all 10 languages")

        def failures(text):
            class NewLanguageReadme(ReadmeFiguresTests):
                readme = text
                flat = _flat(text)

            result = unittest.TestResult()
            with mock.patch(__name__ + ".LOCALE_FILES", LOCALE_FILES + ["xxx_XX.json"]):
                NewLanguageReadme("test_locale_counts_match_the_locale_files").run(result)
            self.assertEqual(result.errors, [])
            return len(result.failures)

        def counted(match):
            word = match.group(1).lower()
            if word not in (str(n), *(w for w, number in NUMBER_WORDS.items() if number == n)):
                return match.group(0)
            return match.group(0).replace(match.group(1), str(n + 1), 1)

        before, after = self.readme.split(history)
        parts = [LOCALE_COUNT.sub(counted, part) for part in (before, after)]
        self.assertEqual(failures(history.join(parts)), 0)
        # Every count of today left as it was is still reported.
        stale = sum(counted(m) != m.group(0) for part in (before, after) for m in LOCALE_COUNT.finditer(part))
        self.assertGreater(stale, 5)
        self.assertEqual(failures(self.readme), stale)

    def test_no_locale_count_escapes_the_check(self):
        # The test above reads a number only before the words it knows. These
        # sentences use other words, the last two for the languages plus
        # English: they state no number, which would go stale unnoticed.
        number = r"(?:\d+|%s)" % "|".join(NUMBER_WORDS)
        count = re.compile(r"\ball %s have the same keys\b|\bthe %s (?:options|supported labels)\b" % (number, number),
                           re.IGNORECASE)
        for stale in ("all ten have the same keys", "see the eleven options", "one of the 11 supported labels"):
            self.assertRegex(stale, count)
        self.assertEqual(count.findall(self.flat), [])

    def test_keys_per_locale_match_the_locale_files(self):
        stated = re.findall(r"translating (\d+) UI strings", self.flat)
        self.assertEqual([int(n) for n in stated], [len(self.keys)])
        self.assertNotIn("roughly", " ".join(re.findall(r"\S+ \S+ UI strings", self.flat)))
        parts = re.search(r"core UI \((\d+) keys\), ADetailer Ultimate \((\d+) keys\), "
                          r"Metadata Removal \+ Image Browser \((\d+) keys\) and six "
                          r"community extensions \((\d+) keys\)", self.flat)
        self.assertIsNotNone(parts)
        self.assertEqual(sum(int(n) for n in parts.groups()), len(self.keys))

    def test_community_rows_add_up_to_the_community_keys(self):
        # A text shared by several community extensions is counted once, under
        # the first of them in the table: the rows split the community keys.
        community = re.search(r"six community extensions \((\d+) keys\)", self.flat)
        self.assertIsNotNone(community)
        table = _section(self.readme, "### Translated extensions")
        rows = re.findall(r"^\| 🤝 .*? \| (\d+) \| %s" % ALL_LOCALES, table, re.M)
        self.assertEqual(len(rows), 6)
        self.assertEqual(sum(int(n) for n in rows), int(community.group(1)))

    def test_community_rows_count_each_text_under_the_extension_that_draws_it(self):
        # The split of the community keys, one row per extension. Agent
        # Scheduler only reads TIPO's labels (Custom Prompt Format, Natural
        # Language Prompt, custom) to find TIPO's fields: TIPO draws them, so
        # they count under TIPO. Update this split with the README rows.
        split = {"Agent Scheduler": 55, "Booru Tags Gacha": 155, "Anima Ref Adapter": 86,
                 "TIPO / DanTagGen": 52, "Civitai Helper": 123, "Tag Autocomplete": 145}
        table = _section(self.readme, "### Translated extensions")
        rows = dict(re.findall(r"^\| 🤝 \[\*\*(.+?)\*\*\].*? \| (\d+) \| %s" % ALL_LOCALES, table, re.M))
        self.assertEqual({name: int(n) for name, n in rows.items()}, split)

    def test_language_columns_match_the_locale_files(self):
        # The Languages column, its legend, "all N covered" and the badge
        # state the number of locales without a word after it: a language
        # added without updating them must fail here.
        n = len(LOCALE_FILES)
        table = _section(self.readme, "### Translated extensions")
        cells = [line.split("|")[3].strip() for line in table.splitlines()
                 if line.startswith("| ") and not line.startswith("| Extension ")]
        self.assertTrue(cells)
        for cell in cells:
            with self.subTest(column=cell):
                self.assertIn(cell, (str(n), "**%d / %d**" % (n, n)))
        legend = re.findall(r"^- \*\*(\d+) / (\d+)\*\* =", table, re.M)
        covered = re.findall(r"\(all (\d+) covered", table)
        badge = re.findall(r"badge/languages-(\d+)-", self.readme)
        for name, found in (("legend", legend), ("covered", covered), ("badge", badge)):
            with self.subTest(figure=name):
                self.assertTrue(found)
                for figure in found:
                    numbers = figure if isinstance(figure, tuple) else (figure,)
                    self.assertEqual({int(x) for x in numbers}, {n})

    def test_adetailer_key_figure_is_the_same_everywhere(self):
        figures = set(re.findall(r"Includes (\d+) keys covering the panel", self.flat))
        figures |= set(re.findall(r"ADetailer Ultimate \((\d+) keys\)", self.flat))
        figures |= set(re.findall(r"ADetailer Ultimate\*\*\]\([^)]*\) v\S+ \| (\d+) \|", self.flat))
        self.assertEqual(len(figures), 1, figures)

    def test_new_language_template_key_figure(self):
        stated = re.findall(r"~(\d+)-key", _read(NEW_LANGUAGE_TEMPLATE))
        self.assertEqual([int(n) for n in stated], [len(self.keys)])

    def test_file_sizes_match_the_locale_files(self):
        # Every figure is the published size rounded to the nearest KB.
        hint = "README must say %d KB (size with LF line endings; a CRLF file on disk is larger)"
        sizes = {os.path.basename(p): int(_published_kib(p) + 0.5) for p in LOCALE_FILES}
        span = re.search(r"approximately (\d+)\D(\d+) KB", self.flat)
        self.assertIsNotNone(span)
        low, high = int(span.group(1)), int(span.group(2))
        self.assertEqual(low, min(sizes.values()), hint % min(sizes.values()))
        self.assertEqual(high, max(sizes.values()), hint % max(sizes.values()))
        tree = dict(re.findall(r"\b([a-z]{2,3}_[A-Z]{2}\.json) .*?~(\d+) KB", self.readme))
        self.assertEqual(set(tree), set(sizes))
        for name, kib in sizes.items():
            with self.subTest(file=name):
                self.assertEqual(int(tree[name]), kib, hint % kib)

    def test_a_wrong_file_size_gets_the_number_to_write(self):
        # 3-4 KB more is what a CRLF checkout on Windows shows.
        sizes = {os.path.basename(p): int(_published_kib(p) + 0.5) for p in LOCALE_FILES}
        low, high = min(sizes.values()), max(sizes.values())

        def failures(text):
            class StaleReadme(ReadmeFiguresTests):
                readme = text
                flat = _flat(text)

            result = unittest.TestResult()
            StaleReadme("test_file_sizes_match_the_locale_files").run(result)
            self.assertEqual(result.errors, [])
            return [trace.strip().splitlines()[-1] for _, trace in result.failures]

        tree = failures(re.sub(r"~(\d+) KB", lambda m: "~%d KB" % (int(m.group(1)) + 4), self.readme))
        self.assertEqual(len(tree), len(sizes))
        for kib in sizes.values():
            self.assertTrue(any("README must say %d KB (size with LF line endings" % kib in line for line in tree), kib)
        span = re.search(r"approximately \d+\D\d+ KB", self.readme).group(0)
        for wrong, kib in (("approximately %d-%d KB" % (low + 4, high), low),
                           ("approximately %d-%d KB" % (low, high + 4), high)):
            with self.subTest(span=wrong):
                lines = failures(self.readme.replace(span, wrong))
                self.assertEqual(len(lines), 1)
                self.assertIn("README must say %d KB (size with LF line endings" % kib, lines[0])

    def test_file_sizes_accept_a_three_letter_language_code(self):
        # Like Filipino, fil_PH: its row must be read whole, not as il_PH.json.
        # xxx_XX is no real language, so it never meets a shipped one.
        row = re.search(r"^.*it_IT\.json .*~\d+ KB$", self.readme, re.MULTILINE).group(0)
        with tempfile.TemporaryDirectory() as tmp:
            added = os.path.join(tmp, "xxx_XX.json")
            shutil.copyfile(os.path.join(REPO, "localizations", "it_IT.json"), added)

            def failures(text):
                class NewLanguageReadme(ReadmeFiguresTests):
                    readme = text
                    flat = _flat(text)

                result = unittest.TestResult()
                with mock.patch(__name__ + ".LOCALE_FILES", LOCALE_FILES + [added]):
                    NewLanguageReadme("test_file_sizes_match_the_locale_files").run(result)
                self.assertEqual(result.errors, [])
                return [trace.strip().splitlines()[-1] for _, trace in result.failures]

            self.assertEqual(failures(self.readme.replace(row, row + "\n" + row.replace("it_IT", "xxx_XX"))), [])
            self.assertEqual(len(failures(self.readme)), 1)

    def test_size_instructions_say_how_to_count(self):
        # The figures count LF line endings. With git's usual settings on
        # Windows the file on disk is 3-4 KB larger, so the size it shows
        # there never is the one to write.
        section = _section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "### 2. Edit the JSON")
        paragraphs = [_flat(p) for p in section.split("\n\n") if "rounded to the KB" in _flat(p)]
        self.assertEqual(len(paragraphs), 1)
        for needle in ("LF line endings", "Windows", "bytes / 1024", "`git cat-file -s :localizations/it_IT.json`"):
            with self.subTest(needle=needle):
                self.assertIn(needle, paragraphs[0])
        # Before "git add" that command prints the size of the old file.
        self.assertRegex(paragraphs[0], r"[Aa]fter `git add`[^.]*`git cat-file")


class ReadmeBehaviourTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _read(README)
        cls.flat = _flat(cls.readme)

    def test_settings_page_is_not_described_as_showing_the_picker(self):
        # language_diffusion_setup.py sets section[0]=None: the host's
        # ui_settings.py never renders the setting on the Settings page.
        for claim in ("Settings → Language", "Settings -> Language", "remains available",
                      "Used both in the Settings tab"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in self.flat, claim)
        self.assertFalse("always present" in _read(FLAGS_JS))

    def test_removing_the_pin_explains_how_to_get_the_picker_back(self):
        section = _flat(_section(self.readme, "### How to remove the pin manually"))
        # Without the pin the setup script leaves the setting on the Settings page.
        self.assertIn("is back on the Settings", section)
        self.assertIn(".first-run-pinned", section)

    def test_no_manual_apply_settings_flow_for_the_language(self):
        # The picker reloads the page by itself ~700 ms after a pick.
        for claim in ("pick **None**", "Apply settings + Reload UI", "alone is not enough",
                      "clicked Apply Settings", "Apply-Settings-then-Reload-UI"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in self.flat, claim)
        self.assertTrue("reloads automatically" in _flat(_section(self.readme, "## Daily use")))

    def test_code_comments_describe_the_pinned_picker(self):
        # The setup script hides the setting from Settings and pins it; the
        # picker script reloads the page itself. Comments must say the same.
        sources = [FLAGS_JS, os.path.join(REPO, "style.css"), os.path.join(REPO, "install.py")]
        sources += glob.glob(os.path.join(REPO, "scripts", "*.py"))
        for path in sources:
            text = _flat(_read(path))
            for claim in ("Apply-Settings-then-Reload-UI", "both in Settings > User Interface",
                          "If the user adds `localization`",
                          # The pin is appended; the choices are re-read on page
                          # load / refresh; the setup script imports more than shared.
                          "prepending to `quicksettings_list`", "adds or removes a locale JSON at runtime",
                          "only touches `modules.shared`", "Extensions tab surfaces"):
                with self.subTest(file=os.path.basename(path), claim=claim):
                    self.assertFalse(claim in text, claim)

    def test_automatic1111_row_states_the_checked_version(self):
        rows = [line for line in self.readme.splitlines() if line.startswith("| AUTOMATIC1111")]
        self.assertEqual(len(rows), 1)
        self.assertNotIn("should work", rows[0])
        self.assertIn("1.10.1", rows[0])
        self.assertTrue("### AUTOMATIC1111 notes" in self.readme)
        self.assertFalse("`titles` as a top-level `const`" in self.flat)

    def test_new_language_recipe_matches_the_code(self):
        # forge_language_flags.js must not map raw codes in LABEL_TO_CODE
        # (mount transition code -> label = reload loop), and the label
        # itself comes from LOCALE_DISPLAY_NAMES in the setup script.
        section = _section(self.readme, "## Adding a brand-new language")
        self.assertIn("LOCALE_DISPLAY_NAMES", section)
        self.assertIn("RAW_CODE_TO_FLAG", section)
        label_step = section[section.index("`LABEL_TO_CODE`"):section.index("`RAW_CODE_TO_FLAG`")]
        self.assertEqual(re.findall(r'"[a-z]{2}_[A-Z]{2}"\s*:', label_step), [])
        shipped = {os.path.splitext(os.path.basename(p))[0] for p in LOCALE_FILES}
        targets = re.findall(r"cp localizations/\S+ localizations/([a-z]{2}_[A-Z]{2})\.json", section)
        self.assertTrue(targets)
        for code in targets:
            with self.subTest(code=code):
                self.assertNotIn(code, shipped,
                                 "the recipe's example language is now shipped: use another example")
                self.assertIn('"%s":' % code, section)
        reference = _flat(_section(self.readme, "### `javascript/forge_language_flags.js`"))
        self.assertFalse("raw locale codes like" in reference)

    def test_python_part_and_leftover_pin_are_documented(self):
        # The setup script adjusts the host's Localization setting at startup
        # and saves the quicksettings pin into config.json, which outlives
        # the extension folder.
        for claim in ("monkey-patch", "no Python", "fully uninstalls"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in self.flat, claim)
        uninstall = _flat(_section(self.readme, "## Uninstall"))
        self.assertIn("config.json", uninstall)
        self.assertIn("Quicksettings list", uninstall)

    def test_translated_extensions_state_their_version(self):
        section = _section(self.readme, "### Translated extensions")
        rows = [line for line in section.splitlines()
                if line.startswith("| ") and "core UI" not in line and "Extension" not in line]
        # ADetailer Ultimate, Metadata Removal, Image Browser and the six
        # community extensions (PR #1, Civitai Helper, Tag Autocomplete).
        self.assertEqual(len(rows), 9)
        for row in rows:
            with self.subTest(row=row[:60]):
                self.assertRegex(row.split("|")[1], r"\bv\d+\.\d+\.\d+|\bcommit [0-9a-f]{7}\b")

    def test_releases_table_lists_the_published_versions(self):
        section = _section(self.readme, "## Releases")
        versions = re.findall(r"^\| \*{0,2}(v\d+\.\d+\.\d+(?:-beta\.\d+)?)", section, re.MULTILINE)
        for version in ("v1.0.0", "v1.1.0", "v1.1.1", "v1.1.2", "v2.2.0", "v2.2.1", "v2.3.0"):
            with self.subTest(version=version):
                self.assertIn(version, versions)
        self.assertTrue("[Releases](#releases)" in self.readme)

    def test_reload_delay_is_not_understated(self):
        # Poll 200 ms + 700 ms, then restart_reload() shows "Reloading..."
        # and pings only after 2000 ms: the page comes back after ~3 s.
        for claim in ("within a second", "about a second after the pick"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in self.flat, claim)
        trouble = _flat(_section(self.readme, "### I picked a language, but the UI did not change"))
        self.assertIn("Reloading...", trouble)
        self.assertIn("F5", trouble)

    def test_freeze_settings_flag_is_documented(self):
        # The setup script leaves a frozen section alone, so the setting
        # stays in its normal Settings section.
        for heading in ("## How it works internally", "### `scripts/language_diffusion_setup.py`"):
            with self.subTest(section=heading):
                self.assertIn("--freeze-settings-in-sections", _section(self.readme, heading))

    def test_uninstall_lists_both_leftover_settings(self):
        # The saved code (e.g. it_IT) is not reset: the dropdown keeps it.
        uninstall = _flat(_section(self.readme, "## Uninstall"))
        for claim in ("`None` in the Localization", "One setting stays behind"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in uninstall, claim)
        self.assertIn("`localization` value", uninstall)
        self.assertIn("before removing", uninstall)

    def test_new_language_recipe_updates_the_tests_and_counts(self):
        with open(os.path.join(REPO, "tests", "test_locales.py"), encoding="utf-8") as f:
            self.assertIn("EXPECTED_LOCALES = {", f.read())
        recipes = [
            _flat(_section(self.readme, "## Adding a brand-new language")),
            _flat(_section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "## Tier D")),
        ]
        for recipe in recipes:
            with self.subTest(recipe=recipe[:30]):
                self.assertIn("`EXPECTED_LOCALES` in `tests/test_locales.py`", recipe)
                self.assertIn("tests/test_docs.py", recipe)

    def test_new_language_recipes_name_every_test_locale_map(self):
        # A per-language map of tests/test_locales.py (one holding the
        # Italian entry) fails the tests of a new language until it gets
        # that language's entry: both new-language recipes must name it.
        source = _read(os.path.join(REPO, "tests", "test_locales.py"))
        maps = []
        for m in re.finditer(r"^([A-Z_]+) = \{(.*?)\}$", source, re.MULTILINE | re.DOTALL):
            if re.search(r'"it_IT"\s*:', m.group(2)):
                maps.append(m.group(1))
        self.assertIn("TRIGGER_WORDS", maps)
        recipes = {
            "README": _flat(_section(self.readme, "## Adding a brand-new language")),
            "CONTRIBUTING": _flat(_section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "## Tier D")),
        }
        for doc, recipe in recipes.items():
            for name in maps:
                with self.subTest(doc=doc, map=name):
                    self.assertIn("`%s`" % name, recipe)

    def test_new_language_recipes_name_the_same_as_english_list(self):
        # A word spelled like English in the new language fails the tests
        # until its key is in this list: both new-language recipes must say so,
        # and that a few choices have a list of their own.
        self.assertIn("\nSAME_AS_ENGLISH = {", _read(os.path.join(REPO, "tests", "test_host_strings.py")))
        recipes = {
            "README": _flat(_section(self.readme, "## Adding a brand-new language")),
            "CONTRIBUTING": _flat(_section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "## Tier D")),
        }
        for doc, recipe in recipes.items():
            with self.subTest(doc=doc):
                self.assertIn("`SAME_AS_ENGLISH` in `tests/test_host_strings.py`", recipe)
                self.assertIn("their own list of `(locale, key)` pairs", recipe)

    def test_translation_fix_template_offers_the_shipped_locales(self):
        # The closed list a reporter picks from. Only up to the "- Locale:"
        # line: the examples further down name it_IT as well. xx_XX is the
        # placeholder to replace.
        choices = _section(_read(TRANSLATION_FIX_TEMPLATE), "### Locale").split("\n- Locale:")[0]
        codes = [code for code in re.findall(r"`([a-z]{2,3}_[A-Z]{2})`", choices) if code != "xx_XX"]
        shipped = [os.path.splitext(os.path.basename(path))[0] for path in LOCALE_FILES]
        self.assertEqual(sorted(codes), sorted(shipped))
        recipes = {
            "README": _flat(_section(self.readme, "## Adding a brand-new language")),
            "CONTRIBUTING": _flat(_section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "## Tier D")),
        }
        for doc, recipe in recipes.items():
            with self.subTest(doc=doc):
                self.assertIn("`.github/ISSUE_TEMPLATE/translation-fix.md`", recipe)

    def test_issue_templates_and_contributing_state_no_locale_count(self):
        # A number written there goes stale with the next language: only the
        # README states how many there are.
        number = r"(?:\d+|%s)" % "|".join(word for word in NUMBER_WORDS if word != "one")
        count = re.compile(r"\b%s (?:[\w-]+ ){0,2}(?:locales?|languages?)\b|\blist of %s\b" % (number, number),
                           re.IGNORECASE)
        for stale in ("one of the ten locales", "ten shipped locales", "The ten locale dictionaries", "the list of ten"):
            self.assertRegex(stale, count)
        for path in ISSUE_TEMPLATES + [os.path.join(REPO, "CONTRIBUTING.md")]:
            with self.subTest(file=os.path.basename(path)):
                self.assertEqual(count.findall(_flat(_read(path))), [])

    def test_new_language_recipes_name_every_locale_map(self):
        # Every per-locale map in the picker script (the ones holding the
        # Italian entry) must be in both new-language recipes.
        js = _read(FLAGS_JS)
        maps = []
        for m in re.finditer(r"^([ \t]*)const ([A-Z_]+) = \{\n", js, re.MULTILINE):
            body = js[m.end():js.index("\n%s};" % m.group(1), m.end())]
            if re.search(r'"it_IT"\s*:|"Italiano"\s*:|^\s*it:', body, re.MULTILINE):
                maps.append(m.group(2))
        self.assertIn("RAW_CODE_TO_NAME", maps)
        recipes = {
            "README": _section(self.readme, "## Adding a brand-new language"),
            "CONTRIBUTING": _section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "## Tier D"),
        }
        for doc, recipe in recipes.items():
            for name in maps:
                with self.subTest(doc=doc, map=name):
                    self.assertIn("`%s`" % name, recipe)

    def test_in_page_links_resolve(self):
        for doc in (README, os.path.join(REPO, "CONTRIBUTING.md")):
            text = re.sub(r"```.*?```", "", _read(doc), flags=re.DOTALL)
            anchors, seen = set(), {}
            for heading in re.findall(r"^(?:> )?#{1,6} (.+)$", text, re.MULTILINE):
                slug = re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
                anchors.add(slug if slug not in seen else "%s-%d" % (slug, seen[slug]))
                seen[slug] = seen.get(slug, 0) + 1
            for target in re.findall(r"\]\(#([^)]+)\)", text):
                with self.subTest(doc=os.path.basename(doc), target=target):
                    self.assertIn(target, anchors)

    def test_stable_release_names_no_adetailer_beta_outside_the_releases_table(self):
        # A stable release of Language Diffusion covers a stable ADetailer
        # Ultimate (beta-only texts ship in a -beta pre-release): outside the
        # history of the Releases table no ADetailer beta may be named.
        head, tail = self.readme.split("\n## Releases", 1)
        body = head + "\n## ".join([""] + tail.split("\n## ")[1:])
        self.assertNotRegex(body, r"plus\.\d+\.beta")
        self.assertIn("v26.2.0+plus.10 |", body)

    def test_coverage_table_lists_every_translated_extension_with_a_percentage(self):
        # The README opens with the measured coverage: every extension of the
        # Translated extensions table needs its row there, grouped by author
        # with the first-party extensions first.
        top = _section(self.readme, "## 📊 Translation coverage")
        listed = re.findall(r"^\| [⭐📁🤝] \[\*\*(.+?)\*\*\]", _section(self.readme, "### Translated extensions"), re.M)
        self.assertGreaterEqual(len(listed), 9)
        rows = [line for line in top.splitlines() if line.startswith("| [")]
        for name in listed:
            with self.subTest(extension=name):
                row = [line for line in rows if "[" + name + "]" in line]
                self.assertEqual(len(row), 1)
                self.assertRegex(row[0], r"\*\*\d{1,3}(?:\.\d)? %\*\*")
        authors = [line.split("|")[1].strip() for line in rows]
        self.assertTrue(authors[0].startswith("[xXIlRizzoXx]"))
        self.assertEqual(authors, sorted(authors, key=lambda a: (not a.startswith("[xXIlRizzoXx]"), a.lower())))

    def test_coverage_includes_the_translated_extensions(self):
        trouble = _flat(_section(self.readme, "### Some parts of the UI are still in English"))
        limits = _flat(_section(self.readme, "### Known limitations"))
        self.assertIn("Translated extensions", trouble)
        self.assertIn("Translated extensions", limits)
        self.assertFalse("covers only Forge core" in limits)

    def test_ui_restart_is_enough_to_load_the_json_files(self):
        # Reload UI / Apply and restart UI re-run list_localizations();
        # only LOCALE_DISPLAY_NAMES needs a new process.
        for claim in ("loaded at process start", "runs at process start"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in self.flat, claim)
        recipe = _flat(_section(self.readme, "## Adding a brand-new language"))
        self.assertIn("once per process", recipe)

    def test_adetailer_parts_kept_english_are_documented(self):
        # The Guide tab is English by ADetailer's design; the tab-count pill and
        # the reset confirm() are built in ADetailer's own code.
        self.assertFalse("covering every UI string" in self.flat)
        for heading in ("### Translated extensions", "### Some parts of the UI are still in English"):
            section = _flat(_section(self.readme, heading))
            for part in ("ADetailer Guide", "tab-count pill", "confirmation dialog", "preset preview"):
                with self.subTest(section=heading, part=part):
                    self.assertIn(part, section)

    def test_notifications_outside_the_page_are_documented_where_users_look(self):
        # The troubleshooting entry sends users to Translated extensions for
        # the parts that stay English by design: pop-up notifications drawn
        # outside the Gradio page (Agent Scheduler's) must be listed there too.
        for heading in ("### Translated extensions", "### Some parts of the UI are still in English"):
            section = _flat(_section(self.readme, heading))
            with self.subTest(section=heading):
                self.assertRegex(section, r"Agent Scheduler's pop-up notifications[^.]*outside the Gradio page")

    def test_closed_dropdown_choice_in_english_is_documented(self):
        # Gradio writes the English choice back into a closed dropdown's input
        # after a pick or a blur, and the WebUI never translates input values:
        # the open list is translated, the closed box may not be.
        limits = _flat(_section(self.readme, "### Known limitations"))
        self.assertRegex(limits, r"closed dropdown\W+The open list[^.]*translated")
        self.assertRegex(limits, r"value sent to the WebUI is the same")
        # ADetailer Ultimate re-translates only Gradio 4 inputs (role="listbox"):
        # on AUTOMATIC1111 (Gradio 3) the closed boxes of the other extensions
        # stay English even with it, and Language Diffusion rewrites only the
        # ADetailer ones there (adetailer_ordinal_i18n.js).
        self.assertRegex(limits, r"On Forge Neo, ADetailer Ultimate[^.]*translates these boxes")
        self.assertRegex(limits, r"On AUTOMATIC1111 it does not[^.]*English from the start")
        self.assertRegex(limits, r"on AUTOMATIC1111 it rewrites only those of the ADetailer panels")
        self.assertNotIn("Language Diffusion does not rewrite these boxes", limits)
        translated = _flat(_section(self.readme, "### Translated"))
        self.assertIn("(#known-limitations)", translated)

    def test_closed_dropdown_choice_is_documented_where_users_look(self):
        # The troubleshooting entry tells users to open an issue for English
        # text, except for the parts listed in Translated extensions: both
        # must name the closed dropdown limit and link to Known limitations.
        for heading in ("### Translated extensions", "### Some parts of the UI are still in English"):
            section = _flat(_section(self.readme, heading))
            with self.subTest(section=heading):
                self.assertRegex(section, r"closed dropdown[^.]*English")
                self.assertIn("(#known-limitations)", section)

    def test_browser_dialogs_are_documented_where_users_look(self):
        # confirm() / prompt() windows are drawn by the browser, outside the
        # page: no dictionary reaches them (Civitai Helper's remove, rename and
        # new-version download; Agent Scheduler's clear queue / history and
        # task name), so both places users are sent to must name them.
        for heading in ("### Translated extensions", "### Some parts of the UI are still in English"):
            section = _flat(_section(self.readme, heading))
            with self.subTest(section=heading):
                self.assertRegex(section, r"browser's own confirmation and input dialogs of Civitai Helper"
                                          r"[^.]*Agent Scheduler[^.]*outside the page")

    def test_grid_paging_words_kept_english_are_documented(self):
        # Agent Scheduler's task grid shows "1 to 3 of 3" and "Page 1 of 1":
        # those one-word texts stay English, so both lists of the short words
        # kept English must name them.
        for heading in ("## 📊 Translation coverage", "### Translated extensions"):
            section = _flat(_section(self.readme, heading))
            with self.subTest(section=heading):
                self.assertRegex(section, r"\*Page\* / \*of\* / \*to\*[^.]*Agent Scheduler's task grid")

    def test_texts_read_back_by_other_code_are_documented_where_users_look(self):
        # Agent Scheduler reads its checkpoint choices back as text and Tag
        # Autocomplete finds TIPO's box by its English label: they stay English
        # by design, so both places users are sent to must name them.
        for heading in ("### Translated extensions", "### Some parts of the UI are still in English"):
            section = _flat(_section(self.readme, heading))
            for text in ("*Current Checkpoint*", "*Runtime Checkpoint*", "*Tag Prompt*"):
                with self.subTest(section=heading, text=text):
                    self.assertIn(text, section)

    def test_step_references_point_at_the_named_step(self):
        # Markdown numbers an ordered list by position: the source numbers
        # must be 1..n, and "step N" must be the step the sentence means.
        internals = _section(self.readme, "## How it works internally")
        steps = re.findall(r"^(\d+)\. \*\*(.+?)\*\*", internals, re.M)
        self.assertEqual([int(n) for n, _ in steps], list(range(1, len(steps) + 1)))
        ref = re.search(r"tooltips nested in inserted HTML \(step (\d+) of "
                        r"\[How it works internally\]", self.flat)
        self.assertIsNotNone(ref)
        self.assertTrue(steps[int(ref.group(1)) - 1][1].startswith("Nested tooltips"))

    def test_local_notes_and_tool_files_are_ignored(self):
        # The bug list, the notes and the local tool files never ship: the
        # repository's own .gitignore must exclude them, not only a clone's
        # .git/info/exclude or a global ignore file.
        lines = set(_read(os.path.join(REPO, ".gitignore")).splitlines())
        for entry in ("NOTES.md", "BUG.md", "ANALISI-*.md", "CLAUDE.md", ".claude/", "graphify-out/"):
            with self.subTest(entry=entry):
                self.assertIn(entry, lines)

    def test_review_banner_has_no_stale_coverage_figures(self):
        # Every locale has the same keys: the measured coverage is the table at
        # the top, not an estimate per locale in the review banner.
        self.assertEqual(re.findall(r"~\d+ ?%", self.readme), [])
        self.assertNotIn("fresh translation", self.readme)

    def test_coverage_intro_does_not_call_inline_markup_unreachable(self):
        # Blocks split by inline markup are translated whole (hints_i18n_patch.js):
        # they are left out of the count, but not because no dictionary reaches them.
        intro = _flat(_section(self.readme, "## 📊 Translation coverage"))
        self.assertNotRegex(intro, r"no dictionary can reach[^.;]*inline markup")
        self.assertRegex(intro, r"inline markup[^.;]*translated as whole blocks")

    def test_pull_request_credits_are_links(self):
        # GitHub links "@name" and "#1" only in issues and comments, not in a
        # README: credits must be Markdown links, and the contributors section
        # must name the contributors of merged pull requests.
        self.assertEqual(re.findall(r"(?<![\[\w])@\w+ \(PR #\d+\)", self.flat), [])
        self.assertEqual(re.findall(r"(?<!\[)PR #\d+(?!\]\()", self.flat), [])
        contributors = _flat(_section(self.readme, "### Translation contributors"))
        self.assertRegex(contributors, r"\[[^\]]+\]\(https://github\.com/[^)]+\)[^>]*?"
                                       r"\[PR #\d+\]\(https://github\.com/[^)]+/pull/\d+\)")

    def test_leftover_settings_are_described_the_same_everywhere(self):
        # Both the saved code and the pin outlive the extension; on Gradio 4
        # (Forge Neo) a value missing from the choices shows an empty box.
        self.assertFalse("The only thing it leaves behind" in self.flat)
        uninstall = _flat(_section(self.readme, "## Uninstall"))
        self.assertFalse("keeps showing that code" in uninstall)
        self.assertIn("empty box on Forge Neo", uninstall)
        self.assertIn("AUTOMATIC1111", uninstall)

    def test_reload_trigger_is_described_as_a_poller(self):
        # forge_language_flags.js polls input.value every 200 ms; no change
        # listener exists. Core javascript/ files load before any extension's.
        docs = {
            "README.md": self.flat,
            "forge_language_flags.js": _flat(_read(FLAGS_JS)),
            "hints_i18n_patch.js": _flat(_read(os.path.join(REPO, "javascript", "hints_i18n_patch.js"))),
        }
        for name, text in docs.items():
            for claim in ("change event", "no asynchronous hooks", "alphabetical",
                          "We only touch the DOM during page load", "The decorator is event-driven"):
                with self.subTest(file=name, claim=claim):
                    self.assertFalse(claim in text, claim)
        self.assertIn("every 200 ms", _flat(_section(self.readme, "## First-time setup")))
        self.assertIn("every 200 ms", _flat(_section(self.readme, "## How it works internally")))

    def test_setup_script_section_lists_every_startup_step(self):
        section = _flat(_section(self.readme, "### `scripts/language_diffusion_setup.py`"))
        self.assertFalse("three UI rearrangements:" in section)
        for part in ("list_localizations", "onchange", "reload_javascript", "[Language Diffusion] loaded",
                     "UI language changed"):
            with self.subTest(part=part):
                self.assertIn(part, section)
        self.assertFalse("sidebar section relocator" in self.readme)
        docstring = _flat(_read(os.path.join(REPO, "scripts", "language_diffusion_setup.py")).split('"""')[1])
        for claim in ("does three things", "All three actions"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in docstring, claim)
        self.assertIn("onchange", docstring)
        trouble = _flat(_section(self.readme, "### The new languages don't appear in the Language dropdown"))
        self.assertIn("[Language Diffusion] loaded", trouble)

    def test_setup_script_says_hidden_only_while_pinned(self):
        # hide_setting_when_pinned() hides the setting only while it is pinned,
        # and a pin saved in config.json keeps it in the top bar after the
        # extension is disabled (the host checks the pin before the section).
        script = _flat(_read(os.path.join(REPO, "scripts", "language_diffusion_setup.py")))
        for claim in ("no Settings entry", "lives exclusively in the top-bar",
                      "shows the setting on the Settings page again"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in script, claim)
        self.assertIn("plain 'Localization' dropdown", script)
        section = _flat(_section(self.readme, "### `scripts/language_diffusion_setup.py`"))
        self.assertFalse("disappears from Settings entirely" in section)
        self.assertIn("while pinned", section)

    def test_setup_script_says_label_choices_are_gradio_4_only(self):
        # On Gradio 3 (AUTOMATIC1111 1.10) relocate_localization_setting()
        # returns before wrapping component_args: the raw codes stay and the
        # picker script shows the names. The module header must say so too.
        script = _read(os.path.join(REPO, "scripts", "language_diffusion_setup.py"))
        header = script.split('"""')[1]
        item = _flat(header.split("2. **")[1].split("3. **")[0])
        self.assertIn("Gradio 4+ only", item)
        self.assertIn("Gradio 3 (AUTOMATIC1111 1.10)", item)

    def test_release_dates_are_the_published_dates(self):
        section = _section(self.readme, "## Releases")
        rows = dict(re.findall(r"^\| (v[\w.\-]+) \| (\d{4}-\d\d-\d\d) \|", section, re.MULTILINE))
        for version, date in PUBLISHED.items():
            with self.subTest(version=version):
                self.assertEqual(rows.get(version), date)

    def test_issue_templates_use_labels_the_repository_has(self):
        self.assertTrue(ISSUE_TEMPLATES)
        for path in ISSUE_TEMPLATES:
            with self.subTest(file=os.path.basename(path)):
                line = re.search(r"^labels: \[(.*)\]$", _read(path).split("\n---\n")[0], re.MULTILINE)
                self.assertIsNotNone(line)
                labels = {label.strip(" '\"") for label in line.group(1).split(",")}
                self.assertEqual(labels - GITHUB_LABELS, set())

    def test_license_is_named_and_linked(self):
        credits = _flat(_section(self.readme, "## Credits and license"))
        self.assertIn("MIT License", credits)
        self.assertIn("(LICENSE)", credits)
        self.assertFalse("released for community use" in credits)
        # MIT makes keeping the copyright and permission notice a condition.
        self.assertFalse("not as a license condition" in credits)
        self.assertIn("permission notice", credits)
        with open(os.path.join(REPO, "LICENSE"), encoding="utf-8") as f:
            self.assertTrue(f.readline().startswith("MIT License"))

    def test_open_list_and_tooltips_are_described_as_the_hosts_do_them(self):
        # Both Gradio versions render ul.options inside the dropdown's div.wrap
        # (findOpenList relies on dropdown.contains). hints.js sets the title
        # from a debounced observer and translates it via localization[titles[...]].
        css = _flat(_read(os.path.join(REPO, "style.css")))
        internals = _flat(_section(self.readme, "## How it works internally"))
        flags = _flat(_section(self.readme, "### `javascript/forge_language_flags.js`"))
        for name, text in (("README.md", flags), ("style.css", css)):
            with self.subTest(file=name):
                self.assertFalse("detached" in text)
                self.assertFalse("detached" in self.flat)
                self.assertIn("inside the dropdown", text)
        for claim in ("At hover time", "normal DOM-walk pass"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in internals, claim)
        self.assertIn("About 1 s after", internals)
        self.assertIn("`localization[titles[...]]`", internals)

    def test_kept_english_lists_leave_out_translated_terms(self):
        # Most locales translate Emphasis, and ja/zh translate Steps: the
        # lists must not claim them as English.
        def terms(path, heading):
            section = _section(_read(path), heading)
            quote = " ".join(line[1:] for line in section.splitlines() if line.startswith(">"))
            return {term.strip() for term in quote.split("·")}
        lists = {
            "README.md": terms(README, "### Not translated (kept in English on purpose)"),
            "CONTRIBUTING.md": terms(os.path.join(REPO, "CONTRIBUTING.md"),
                                     "### Keep technical SD vocabulary in English"),
        }
        for name, listed in lists.items():
            with self.subTest(file=name):
                self.assertIn("Seed", listed)
                # test_token_merging_stays_english wants it in every locale.
                self.assertIn("Token Merging", listed)
                # And test_attention_stays_english_when_it_is_the_mechanism this one.
                self.assertIn("Attention", listed)
                # And test_masked_content_choices_are_translated this one.
                self.assertIn("latent", listed)
                self.assertNotIn("emphasis", listed)
                self.assertNotIn("Steps", listed)
        with open(os.path.join(REPO, "localizations", "zh_CN.json"), encoding="utf-8") as f:
            zh = json.load(f)
        self.assertNotIn("Steps", zh["Steps"])
        self.assertNotIn("mphasis", zh["Emphasis"])
        # A listed term that is itself a key must keep the term in every locale.
        locales = {}
        for path in LOCALE_FILES:
            with open(path, encoding="utf-8") as f:
                locales[os.path.basename(path)] = json.load(f)
        for name, listed in lists.items():
            for term in listed:
                for locale, data in locales.items():
                    if term in data:
                        with self.subTest(file=name, term=term, locale=locale):
                            self.assertIn(term.lower(), data[term].lower())
        # "latent" is no key of its own: check the texts that contain it.
        for locale, data in locales.items():
            for key in data:
                if "latent" in key.lower():
                    with self.subTest(locale=locale, key=key[:60]):
                        self.assertIn("latent", data[key].lower())

    def test_kept_english_sections_name_the_tabs_a1111_reads_back(self):
        # The tab names of TAB_NAMES_READ_BACK in tests/test_host_strings.py
        # are no technical term ("Color sketch inpainting" is translated): the
        # guides must name them apart from the list, with the reason.
        for doc, heading in (("README.md", "### Not translated (kept in English on purpose)"),
                             ("CONTRIBUTING.md", "### Keep technical SD vocabulary in English")):
            section = _section(_read(os.path.join(REPO, doc)), heading)
            notes = [_flat(p) for p in section.split("\n\n") if "*Inpaint sketch*" in _flat(p)]
            with self.subTest(doc=doc):
                self.assertEqual(len(notes), 1)
                for needle in ("*Sketch*", "*Inpaint*", "*Inpaint sketch*", "*inpaint sketch*",
                               "exactly as in English", "AUTOMATIC1111 reads"):
                    self.assertIn(needle, notes[0])
                self.assertNotRegex(section, r"(?m)^>.*[Ss]ketch")

    def test_preset_preview_reason_is_the_plain_text_rule(self):
        # The bold labels are text nodes of their own: the summary stays English
        # because of the one-plain-text-node rule, not because it cannot match.
        section = _flat(_section(self.readme, "### Translated extensions"))
        self.assertNotIn("cannot be matched as plain text", section)
        self.assertIn("fragment keys", section)

    def test_translated_tab_names_are_translated(self):
        # Tabs kept in English must not be listed as translated. French
        # "Extensions" is the same word, so one locale differing is enough.
        section = _section(self.readme, "### Translated")
        bullet = _flat(section).split("**Tab names**:", 1)[1].split("sub-tabs", 1)[0]
        names = [n.strip() for n in bullet.split(",") if n.strip()]
        self.assertIn("Settings", names)
        locales = []
        for path in LOCALE_FILES:
            with open(path, encoding="utf-8") as f:
                locales.append(json.load(f))
        for name in names:
            with self.subTest(tab=name):
                self.assertTrue(any(data.get(name, name) != name for data in locales), name)

    def test_recipes_give_the_test_command(self):
        # A bare "python -m unittest" finds no tests, and without LD_HOST_ROOT
        # the host checks are skipped.
        recipe = _flat(_section(self.readme, "## Adding a brand-new language"))
        contributing = _flat(_section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "## Tier D"))
        for name, text in (("README.md", recipe), ("CONTRIBUTING.md", contributing)):
            for needle in ("-m unittest discover -s tests", "LD_HOST_ROOT", "skipped"):
                with self.subTest(file=name, needle=needle):
                    self.assertIn(needle, text)

    def test_recipes_give_a_windows_test_command(self):
        # The usual platform of both WebUIs: PowerShell syntax and the
        # venv\Scripts Python, with generic paths.
        recipe = _flat(_section(self.readme, "## Adding a brand-new language"))
        contributing = _flat(_section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "## Tier D"))
        for name, text in (("README.md", recipe), ("CONTRIBUTING.md", contributing)):
            for needle in ("$env:LD_HOST_ROOT", r"\venv\Scripts\python.exe -m unittest discover -s tests"):
                with self.subTest(file=name, needle=needle):
                    self.assertIn(needle, text)

    def test_recipes_say_the_tests_follow_the_checked_versions(self):
        # With another Forge Neo version the host checks fail on an untouched
        # copy as well: the contributor must not take those failures as theirs.
        coverage = _section(self.readme, "## 📊 Translation coverage")
        self.assertRegex(coverage, r"(?m)^\| WebUI \| Version checked \|")
        recipe = _flat(_section(self.readme, "## Adding a brand-new language"))
        contributing = _flat(_section(_read(os.path.join(REPO, "CONTRIBUTING.md")), "## Tier D"))
        for name, text, link in (
            ("README.md", recipe, "(#-translation-coverage)"),
            ("CONTRIBUTING.md", contributing, "(README.md#-translation-coverage)"),
        ):
            for needle in ('"Version checked"', link, "not found in host sources", "without your changes"):
                with self.subTest(file=name, needle=needle):
                    self.assertIn(needle, text)

    def test_preset_preview_note_is_plain(self):
        # No internal rule name and no claim of an upstream report.
        section = _flat(_section(self.readme, "### Translated extensions"))
        self.assertNotIn("one-plain-text-node", section)
        self.assertNotIn("reported upstream", section)

    def test_review_status_matches_the_banner(self):
        # No locale has had a native-speaker review yet (see the banner).
        if "not yet polished by native speakers" in self.flat:
            self.assertNotIn("native-reviewed", self.flat)

    def test_text_quicksettings_value_is_documented_as_converted(self):
        # The setup script normalises a text quicksettings_list in one place:
        # no stale "accept either form" comment, and the docs say so.
        setup = _read(os.path.join(REPO, "scripts", "language_diffusion_setup.py"))
        self.assertNotIn("accept either form", setup)
        docstring = _flat(setup.split('"""')[1])
        self.assertIn("is converted to a list on every launch", docstring)
        section = _flat(_section(self.readme, "### How the auto-pin works"))
        self.assertIn("is converted to a list on every launch", section)

    def test_pin_after_a_config_reset_is_documented(self):
        # The pin comes back by itself when config.json is reset; only a list
        # saved without it counts as removed by the user.
        section = _flat(_section(self.readme, "### How the auto-pin works"))
        self.assertIn("`config.json` is reset", section)
        # A removed pin is saved in the same file: the reset loses that choice
        # too, so neither "never" nor "you did not remove it" is true.
        for claim in ("never auto-pins again", "you did not remove it"):
            with self.subTest(claim=claim):
                self.assertNotIn(claim, section)
        self.assertRegex(section, r"does not auto-pin again[^.]*unless `config\.json` is reset")
        self.assertIn("even if you had removed it", section)
        removal = _flat(_section(self.readme, "### How to remove the pin manually"))
        self.assertFalse("after `config.json` was reset" in removal)
        setup = _flat(_read(os.path.join(REPO, "scripts", "language_diffusion_setup.py")))
        for claim in ("(first install only)", "On first install only", "config.json reset after the first run"):
            with self.subTest(claim=claim):
                self.assertFalse(claim in setup, claim)

    def test_apply_and_quit_button_is_documented(self):
        # Started without SD_WEBUI_RESTART (python launch.py, Forge Neo's
        # webui.sh), both hosts name the button "Apply and Quit" / "Apply and
        # quit": it closes the WebUI, which does not come back by itself.
        install = _flat(_section(self.readme, "### Method 1"))
        self.assertRegex(install, r"\*\*Apply and Quit\*\* \(on AUTOMATIC1111: \*\*Apply and quit\*\*\)"
                                  r"[^.]*closes[^.]*start the WebUI again yourself")
        for heading in ("### The new languages don't appear in the Language dropdown", "## Uninstall"):
            with self.subTest(section=heading):
                self.assertRegex(_flat(_section(self.readme, heading)),
                                 r"Apply and Restart UI\W+or \W*Apply and Quit\W+then start the WebUI again\)")

    def test_picker_rule_quoted_in_the_readme_is_the_one_in_the_css(self):
        section = _flat(_section(self.readme, "### The dropdown moved to the wrong place"))
        css = _flat(_read(os.path.join(REPO, "style.css")))
        for selector in ("#quicksettings>div#setting_localization",
                         "#quicksettings .quicksettings_row>div#setting_localization"):
            with self.subTest(selector=selector):
                self.assertIn(selector, css)
                self.assertIn("`%s`" % selector, section)

    def test_quicksettings_list_is_not_a_text_field(self):
        section = _flat(_section(self.readme, "### How to remove the pin manually"))
        self.assertFalse("comma-separated" in section)
        self.assertIn("chip", section)

    def test_a1111_picker_limit_matches_css(self):
        # Gradio 3 opens the list on focus and filters on the raw codes: the
        # README must describe that limit in terms of the CSS focus rules.
        start = self.readme.index("### AUTOMATIC1111 notes")
        end = self.readme.find("\n---", start)
        section = _flat(self.readme[start:end]).lower()
        css = _read(os.path.join(REPO, "style.css"))
        if ":focus-within .forge-flag-name" in css:
            self.assertIn("has the focus", section)
            self.assertNotIn("while you type", section)
        self.assertIn("filters the list by code", section)
        self.assertIn("`none` for english", section)
        comment = _flat(css[:css.index(".forge-flag-named")]).lower()
        comment = comment[comment.rfind("/*"):]
        self.assertNotIn("while typing", comment)


class DocsExampleKeysTests(unittest.TestCase):
    def test_example_entries_are_real_it_IT_keys(self):
        # Contributors grep for these examples: they must exist verbatim.
        with open(os.path.join(REPO, "localizations", "it_IT.json"), encoding="utf-8") as f:
            it_keys = set(json.load(f))
        for doc in (README, os.path.join(REPO, "CONTRIBUTING.md")):
            text = _read(doc)
            blocks = re.findall(r"```(?:json|diff)\n(.*?)```", text, re.DOTALL)
            examples = re.findall(r'^\s*[-+]?\s*"([^"]+)": "[^"]+",?$', "\n".join(blocks), re.MULTILINE)
            examples += re.findall(r'the key `"([^"]+)"`', _flat(text))
            self.assertTrue(examples)
            for key in examples:
                if key == "..." or "←" in key:
                    continue
                with self.subTest(doc=os.path.basename(doc), key=key):
                    self.assertTrue(key in it_keys, key)

    def test_markup_rules_name_the_translated_abbr_tooltips(self):
        # Tags stay as in the English source, except the tooltip of an <abbr>,
        # which the reader sees: a guide without the exception is wrong for it.
        with open(os.path.join(REPO, "localizations", "it_IT.json"), encoding="utf-8") as f:
            it_keys = set(json.load(f))
        tooltips = {t for k in it_keys for t in re.findall(r"<abbr title='([^']*)'", k)}
        if not tooltips:
            self.skipTest("no key has an <abbr>")
        readme = _read(README)
        start = readme.index("- **Preserve HTML markup.**")
        rules = {
            "README.md": readme[start:readme.index("\n- **", start)],
            "CONTRIBUTING.md": _section(_read(os.path.join(REPO, "CONTRIBUTING.md")),
                                        "### Preserve markup, format specifiers, and emoji"),
        }
        for name, text in rules.items():
            with self.subTest(doc=name):
                text = _flat(text)
                self.assertIn("`<abbr title='…'>`", text)
                self.assertIn("must be translated", text)
                # The words to reuse are those of the tooltip's own key.
                quoted = set(re.findall(r'`"([^"`]+)"`', text))
                self.assertTrue(quoted & tooltips)
                self.assertLessEqual(quoted, it_keys)
                # Only <abbr>: the <span> tooltips list model names.
                self.assertIn("title of a `<span>`", text)

    def test_placeholder_rules_name_the_messages_that_drop_them(self):
        # Placeholders stay as in the English source, except in the messages
        # whose braces A1111 never fills in: a guide without the exception
        # sends its reader against test_locales.py.
        dropped = set()
        for path in LOCALE_FILES:
            with open(path, encoding="utf-8") as f:
                for key, value in json.load(f).items():
                    if set(re.findall(r"\{\w+\}", key)) - set(re.findall(r"\{\w+\}", value)):
                        dropped.add(key)
        self.assertTrue(dropped)
        readme = _read(README)
        start = readme.index("- **Preserve format specifiers.**")
        guide = _read(os.path.join(REPO, "CONTRIBUTING.md"))
        placeholders = guide.index("- Format placeholders:")
        rules = {
            "README.md": readme[start:readme.index("\n- **", start)],
            "CONTRIBUTING.md": guide[placeholders:guide.index("\n- ", placeholders)],
        }
        for name, text in rules.items():
            text = _flat(text)
            named = re.findall(r"`([^`]+) …`", text)
            with self.subTest(doc=name):
                self.assertIn("Exception:", text)
                # Exactly those messages: the others must keep their placeholders.
                self.assertEqual({k for k in dropped if not any(n in k for n in named)}, set())
                self.assertEqual([n for n in named if not any(n in k for k in dropped)], [])

    def test_guides_say_to_keep_the_outer_spaces_of_a_value(self):
        # "Time taken: " and a few others start or end with a space their key
        # does not have: whoever drops it glues two words on the page.
        spaced = None
        for path in LOCALE_FILES:
            with open(path, encoding="utf-8") as f:
                found = {k for k, v in json.load(f).items() if k == k.strip() and v != v.strip()}
            spaced = found if spaced is None else spaced & found
        self.assertTrue(spaced)
        for doc, heading in (("README.md", "### Translation guidelines"),
                             ("CONTRIBUTING.md", "### Preserve markup, format specifiers, and emoji")):
            section = _section(_read(os.path.join(REPO, doc)), heading)
            rules = [_flat(p) for p in section.split("\n\n") if "start or end of a value" in _flat(p)]
            with self.subTest(doc=doc):
                self.assertEqual(len(rules), 1)
                self.assertIn("space", rules[0])
                examples = set(re.findall(r'`"([^"`]+)"`', rules[0]))
                self.assertTrue(examples)
                self.assertLessEqual(examples, spaced)

    def test_guides_say_to_keep_the_straight_quotes_of_the_quoted_names(self):
        # The tests read the quoted names between straight quotes: a new
        # language with quotes of its own fails, and the message shows an
        # empty list, not the quotes.
        for doc, heading in (("README.md", "### Translation guidelines"),
                             ("CONTRIBUTING.md", "### Preserve markup, format specifiers, and emoji")):
            section = _section(_read(os.path.join(REPO, doc)), heading)
            rules = [_flat(p) for p in re.split(r"\n\n|\n(?=- )", section) if "straight quotes" in _flat(p)]
            with self.subTest(doc=doc):
                self.assertEqual(len(rules), 1)
                # What to type, also inside the JSON, and around what.
                self.assertIn('"…" (`\\"` in the JSON)', rules[0])
                self.assertIn("name of a control", rules[0])
                self.assertIn("example", rules[0])
                # The quotes to avoid, and how the failure looks.
                for quotes in ("“…”", "«…»", "„…“"):
                    self.assertIn(quotes, rules[0])
                self.assertIn("`Lists differ: [] != [", rules[0])

    def test_guides_name_the_pairs_that_need_two_different_words(self):
        # test_locales.py refuses one word for both texts of a pair, which is
        # the natural choice for "Original" / "original" in Hindi or Arabic.
        for doc, heading in (("README.md", "### Translation guidelines"),
                             ("CONTRIBUTING.md", "### Be consistent with your locale's terminology")):
            section = _section(_read(os.path.join(REPO, doc)), heading)
            rules = [_flat(p) for p in section.split("\n\n") if "two different words" in _flat(p)]
            with self.subTest(doc=doc):
                self.assertEqual(len(rules), 1)
                self.assertEqual(set(re.findall(r"`([^`]+)` / `([^`]+)`", rules[0])), set(TOOLTIP_PAIRS))
                self.assertIn("no capital letters", rules[0])
                self.assertIn("`choose another word than for …`", rules[0])
                self.assertIn("tooltip", rules[0])

    def test_guides_name_the_three_choices_and_the_digit_the_tests_ask_for(self):
        # "Off" and "Closed" are one word in Turkish or Hindi, and an ordinal
        # is a word in Arabic: the tests refuse both.
        for doc, heading in (("README.md", "### Translation guidelines"),
                             ("CONTRIBUTING.md", "### Be consistent with your locale's terminology")):
            paragraphs = [_flat(p) for p in _section(_read(os.path.join(REPO, doc)), heading).split("\n\n")]
            with self.subTest(doc=doc, rule="Off / Closed / Opened"):
                rules = [p for p in paragraphs if "`Off`, `Closed` and `Opened`" in p]
                self.assertEqual(len(rules), 1)
                self.assertIn("three different words", rules[0])
            with self.subTest(doc=doc, rule="2nd"):
                rules = [p for p in paragraphs if "`2nd`" in p]
                self.assertEqual(len(rules), 1)
                self.assertIn("the digit 2", rules[0])
                self.assertIn("ADetailer", rules[0])
                # A digit of another script is not found either.
                self.assertIn("٢", rules[0])

    def test_edited_file_is_copied_where_the_webui_reads_it(self):
        # The WebUI reads the installed extension only: after an edit in a
        # clone kept elsewhere, "Reload UI" alone still shows the old text.
        for doc, heading in (("CONTRIBUTING.md", "### 3. Test locally"),
                             ("README.md", "#### B. Fix a single string yourself")):
            with self.subTest(doc=doc):
                section = _flat(_section(_read(os.path.join(REPO, doc)), heading))
                self.assertIn("**Reload UI**", section)
                before = section[:section.index("**Reload UI**")]
                self.assertRegex(before, "copy .*`extensions/sd-webui-language-diffusion/localizations/`")

    def test_edit_examples_cover_every_host_spelling(self):
        # Forge Neo says "Sampling Method", AUTOMATIC1111 "Sampling method":
        # an edit example must change every spelling, or one host shows no change.
        with open(os.path.join(REPO, "localizations", "it_IT.json"), encoding="utf-8") as f:
            it_keys = set(json.load(f))
        text = _read(os.path.join(REPO, "CONTRIBUTING.md"))
        diffs = "\n".join(re.findall(r"```diff\n(.*?)```", text, re.DOTALL))
        edited = set(re.findall(r'^\+\s*"([^"]+)":', diffs, re.MULTILINE))
        self.assertTrue(edited)
        for key in edited:
            spellings = {k for k in it_keys if k.lower() == key.lower()}
            with self.subTest(key=key):
                self.assertEqual(spellings, spellings & edited)
        # The hints.js example uses the Forge spelling, like hints_i18n_patch.js.
        readme = _read(README)
        patch = _read(os.path.join(REPO, "javascript", "hints_i18n_patch.js"))
        titles = re.findall(r'titles\["([^"]+)"\]\s+= "<english tooltip>"\s+\(original', readme)
        self.assertTrue(titles)
        for title in titles:
            with self.subTest(title=title):
                self.assertIn('titles["%s"]' % title, patch)

    def test_edit_example_leaves_no_text_with_the_old_name(self):
        # Help texts and notes quote the name of a control: an example that
        # renames only the control leaves them naming one that is gone.
        with open(os.path.join(REPO, "localizations", "it_IT.json"), encoding="utf-8") as f:
            it = json.load(f)
        text = _read(os.path.join(REPO, "CONTRIBUTING.md"))
        diffs = "\n".join(re.findall(r"```diff\n(.*?)```", text, re.DOTALL))
        old, new = (dict(re.findall(r'^%s\s*"([^"]+)": "([^"]+)",?$' % sign, diffs, re.MULTILINE))
                    for sign in (r"-", r"\+"))
        self.assertTrue(old)
        self.assertEqual(set(old), set(new))
        for key, value in old.items():
            with self.subTest(key=key):
                # Or the new value: whoever follows the example must pass too.
                self.assertIn(it.get(key), (value, new[key]))
        # Case-sensitive: "Hires sampling method" is another label.
        edited = dict(it, **new)
        for name in sorted(set(old.values())):
            with self.subTest(name=name):
                self.assertEqual([k for k, v in edited.items() if name in v], [])
        # Both guides tell to look for those texts.
        readme = _read(README)
        for doc, section in (("CONTRIBUTING.md", _section(text, "### 2. Edit the JSON")),
                             ("README.md", _section(readme, "#### B. Fix a single string yourself"))):
            with self.subTest(doc=doc):
                self.assertIn("quote the name of a control", _flat(section))
        # A longer value can move the rounded size listed in the README.
        self.assertIn("size of every locale file", _flat(_section(text, "### 2. Edit the JSON")))


if __name__ == "__main__":
    unittest.main()
