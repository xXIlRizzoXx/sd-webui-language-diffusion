"""Startup script (scripts/language_diffusion_setup.py) against a host's real Options."""

import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from _host import FakeHost, host_available, installed_gradio_version

# Child-process probe: the host's real gr.Dropdown built from the patched args.
_GRADIO_PROBE = """
import json, sys
try:
    import gradio as gr
except Exception as e:
    print(repr(e)); sys.exit(3)
args = json.loads(sys.argv[1])
args["choices"] = [tuple(c) if isinstance(c, list) else c for c in args["choices"]]
dd = gr.Dropdown(value="it_IT", **args)
print(json.dumps({"version": gr.__version__, "choices": dd.choices, "picked": dd.preprocess("de_DE")}))
"""


@unittest.skipUnless(host_available(), "LD_HOST_ROOT not set: host-dependent tests skipped")
class SetupScriptTests(unittest.TestCase):
    def make_host(self, **kwargs):
        host = FakeHost(**kwargs)
        self.addCleanup(host.close)
        return host

    def run_setup(self, host):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            mod = host.import_setup()
        return mod, out.getvalue()

    def test_setting_hidden_from_settings_page_and_relabelled(self):
        host = self.make_host()
        self.run_setup(host)
        info = host.opts.data_labels["localization"]
        self.assertIsNone(info.section[0])
        self.assertEqual(info.label, "Language")

    def test_choices_use_native_names_and_keep_codes_as_values(self):
        host = self.make_host(gradio_version="4.40.0")
        self.run_setup(host)
        choices = host.opts.data_labels["localization"].component_args()["choices"]
        self.assertIn(("English", "None"), choices)
        self.assertIn(("Italiano", "it_IT"), choices)
        self.assertIn(("Deutsch", "de_DE"), choices)

    def test_second_import_does_not_wrap_choices_twice(self):
        host = self.make_host(gradio_version="4.40.0")
        self.run_setup(host)
        self.run_setup(host)
        choices = host.opts.data_labels["localization"].component_args()["choices"]
        self.assertIn(("Italiano", "it_IT"), choices)
        self.assertTrue(all(isinstance(c, tuple) and isinstance(c[1], str) for c in choices))

    def test_gradio_3_keeps_raw_locale_codes_as_choices(self):
        # Gradio 3 (A1111 1.10) has no (label, value) choices: it would show
        # and save the str() of each tuple, e.g. "('Italiano', 'it_IT')".
        for version in ("3.41.2", None):
            with self.subTest(gradio=version):
                host = self.make_host(gradio_version=version)
                self.run_setup(host)
                self.run_setup(host)
                info = host.opts.data_labels["localization"]
                self.assertEqual(info.component_args()["choices"], ["None", "it_IT", "de_DE"])
                self.assertIsNone(info.section[0])
                self.assertEqual(info.label, "Language")

    def test_host_gradio_dropdown_offers_and_returns_locale_codes(self):
        # Build the patched component args, then hand them to the host's REAL
        # gr.Dropdown in a child interpreter (importing gradio here would
        # replace the stubs the other tests rely on). SSLKEYLOGFILE is dropped:
        # when inherited it can make OpenSSL abort the child on Windows.
        host = self.make_host()
        self.run_setup(host)
        args = host.opts.data_labels["localization"].component_args()
        env = {k: v for k, v in os.environ.items() if k.upper() != "SSLKEYLOGFILE"}
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        proc = subprocess.run(
            [sys.executable, "-B", "-c", _GRADIO_PROBE, json.dumps(args)],
            cwd=host.tmp, env=env, capture_output=True, text=True, encoding="utf-8", timeout=600,
        )
        if proc.returncode == 3:
            self.skipTest("host gradio not importable: " + proc.stdout.strip())
        self.assertEqual(proc.returncode, 0, proc.stderr[-2000:])
        result = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual(result["version"], installed_gradio_version())
        choices = result["choices"]
        values = [c[1] if isinstance(c, list) else c for c in choices]
        labels = [c[0] if isinstance(c, list) else c for c in choices]
        self.assertEqual(sorted(values), ["None", "de_DE", "it_IT"])
        self.assertFalse([l for l in labels if l.startswith("(")], choices)
        self.assertEqual(result["picked"], "de_DE")

    def test_first_run_pins_language_to_quicksettings_once(self):
        host = self.make_host(quicksettings=["sd_model_checkpoint"])
        self.run_setup(host)
        self.assertEqual(host.opts.quicksettings_list, ["sd_model_checkpoint", "localization"])
        self.assertTrue(os.path.exists(host.marker))
        with open(host.config_file, encoding="utf8") as f:
            self.assertIn("localization", json.load(f)["quicksettings_list"])

    def test_user_removal_of_the_pin_is_respected(self):
        host = self.make_host(quicksettings=[])
        self.run_setup(host)
        host.opts.quicksettings_list = []
        self.run_setup(host)
        self.assertEqual(host.opts.quicksettings_list, [])

    def test_failed_save_is_not_taken_for_a_finished_first_run(self):
        # config.json cannot be written: the pin is only in memory, also when
        # Reload UI imports the script again, so the next launch must retry.
        host = self.make_host(quicksettings=["sd_model_checkpoint"])
        host.opts.save(host.config_file)
        real_save = host.opts.save

        def failing_save(*args, **kwargs):
            raise PermissionError("read-only")

        object.__setattr__(host.opts, "save", failing_save)
        self.run_setup(host)
        self.run_setup(host)
        self.assertIn("localization", host.opts.quicksettings_list)
        self.assertFalse(os.path.exists(host.marker))
        object.__setattr__(host.opts, "save", real_save)
        self.run_setup(host)  # writable again before another Reload UI
        self.assertIn("localization", self.saved_quicksettings(host))
        self.assertTrue(os.path.exists(host.marker))

    def test_removed_pin_stays_removed_in_a_read_only_extension_folder(self):
        host = self.make_host(quicksettings=["sd_model_checkpoint"])
        real_open = open

        def guarded_open(path, *args, **kwargs):
            if path == host.marker:
                raise PermissionError("read-only")
            return real_open(path, *args, **kwargs)

        with mock.patch("builtins.open", guarded_open):
            self.run_setup(host)
            self.assertFalse(os.path.exists(host.marker))
            self.assertIn("localization", self.saved_quicksettings(host))
            host.opts.quicksettings_list = ["sd_model_checkpoint"]
            host.opts.save(host.config_file)
            self.restart(host)
            self.assertEqual(host.opts.quicksettings_list, ["sd_model_checkpoint"])
            self.assert_language_reachable(host)

    def assert_language_reachable(self, host):
        # Mirror of the host's ui_settings.create_ui: a setting is rendered in
        # the top bar when pinned (and settings are not frozen), otherwise on
        # the Settings page unless its section[0] is None.
        # The host iterates the value as is ({x: i for i, x in enumerate(...)}),
        # so a string counts by characters and never pins "localization".
        info = host.opts.data_labels["localization"]
        names = {x: i for i, x in enumerate(host.opts.quicksettings_list)}
        pinned = "localization" in names and not host.options.cmd_opts.freeze_settings
        self.assertTrue(pinned or info.section[0] is not None, "no language picker anywhere")

    def restart(self, host, config=None):
        # A real restart: the host reloads config.json (replaced with `config`
        # when given) before the extension scripts run. load() drops the
        # defaults that Options() puts in opts.data.
        if config is not None:
            with open(host.config_file, "w", encoding="utf8") as f:
                json.dump(config, f)
        host.opts.load(host.config_file)
        self.run_setup(host)

    def test_config_reset_after_first_run_pins_again(self):
        # Forge Neo stops at launch after some updates until config.json is
        # deleted, then writes a new one with VERSION_UID only. The marker
        # stays in the extension folder, but the user never removed the pin.
        for deleted in (False, True):
            with self.subTest(deleted=deleted):
                host = self.make_host(quicksettings=["sd_model_checkpoint"])
                self.run_setup(host)
                self.assertTrue(os.path.exists(host.marker))
                if deleted:
                    os.remove(host.config_file)
                self.restart(host, None if deleted else {"VERSION_UID": "x"})
                self.assertIn("localization", host.opts.quicksettings_list)
                self.assertIn("localization", self.saved_quicksettings(host))
                self.assertIsNone(host.opts.data_labels["localization"].section[0])
                self.assertTrue(os.path.exists(host.marker))
                # The next launch changes nothing.
                before = list(host.opts.quicksettings_list)
                saves = self.count_saves(host)
                self.restart(host)
                self.assertEqual(host.opts.quicksettings_list, before)
                self.assertEqual(saves, [])
                # A pin removed by the user after that stays removed.
                host.opts.quicksettings_list = []
                host.opts.save(host.config_file)
                self.restart(host)
                self.assertEqual(host.opts.quicksettings_list, [])
                self.assertEqual(host.opts.data_labels["localization"].section[0], "ui")

    def test_config_reset_also_forgets_a_removed_pin(self):
        # The removal is only the saved list without the pin: once config.json
        # is reset nothing tells it apart, as the README says.
        host = self.make_host()
        self.run_setup(host)
        self.restart(host, {"quicksettings_list": []})
        self.assertEqual(host.opts.quicksettings_list, [])
        self.restart(host, {"VERSION_UID": "x"})
        self.assertEqual(host.opts.quicksettings_list, ["localization"])

    def test_saved_list_without_the_pin_is_respected_after_a_restart(self):
        for saved in ([], ["sd_model_checkpoint"]):
            with self.subTest(saved=saved):
                host = self.make_host()
                self.run_setup(host)
                self.restart(host, {"quicksettings_list": saved})
                self.assertEqual(host.opts.quicksettings_list, saved)
                self.assertEqual(self.saved_quicksettings(host), saved)
                self.assert_language_reachable(host)

    def test_config_reset_with_a_frozen_list_keeps_a_language_picker(self):
        host = self.make_host()
        self.run_setup(host)
        host.options.cmd_opts.freeze_specific_settings = "quicksettings_list"
        self.restart(host, {"VERSION_UID": "x"})
        self.assertEqual(host.opts.quicksettings_list, [])
        self.assertEqual(host.opts.data_labels["localization"].section[0], "ui")
        self.assert_language_reachable(host)

    def test_saved_list_without_the_pin_keeps_a_language_picker(self):
        # The list is saved without 'localization' while the marker stays: the
        # pin is not added again, so the setting must be back in Settings.
        host = self.make_host(quicksettings=["sd_model_checkpoint"])
        self.run_setup(host)
        self.assertIsNone(host.opts.data_labels["localization"].section[0])
        host.opts.data["quicksettings_list"] = ["sd_model_checkpoint"]
        self.run_setup(host)
        info = host.opts.data_labels["localization"]
        self.assertEqual(info.section, ("ui", "User interface"))
        self.assertEqual(info.label, "Language")
        self.assertEqual(host.opts.quicksettings_list, ["sd_model_checkpoint"])
        self.assert_language_reachable(host)

    def test_removed_pin_moves_the_setting_back_to_the_settings_page(self):
        host = self.make_host(quicksettings=[])
        self.run_setup(host)
        host.opts.quicksettings_list = []
        self.run_setup(host)  # Reload UI / restart after removing the pin
        self.assertEqual(host.opts.data_labels["localization"].section, ("ui", "User interface"))
        self.assert_language_reachable(host)
        host.opts.quicksettings_list = ["localization"]
        self.run_setup(host)  # pinned again by the user: hidden again
        self.assertIsNone(host.opts.data_labels["localization"].section[0])
        self.assert_language_reachable(host)

    def count_saves(self, host):
        # Wrap Options.save on this instance to count config writes.
        calls = []
        real_save = host.opts.save

        def save(*args, **kwargs):
            calls.append(args)
            return real_save(*args, **kwargs)

        object.__setattr__(host.opts, "save", save)
        return calls

    def saved_quicksettings(self, host):
        with open(host.config_file, encoding="utf8") as f:
            return json.load(f)["quicksettings_list"]

    def test_text_quicksettings_list_is_converted_to_a_list(self):
        # A hand-edited config.json can hold quicksettings_list as a string.
        # Neither host splits it (the top bar enumerates its characters), so
        # the script stores it as a list, keeping the user's entries, and adds
        # 'localization' only on the first run.
        cases = (
            # (stored text, marker before launch, expected list, pinned)
            ("sd_model_checkpoint, localization", False, ["sd_model_checkpoint", "localization"], True),
            ("sd_model_checkpoint", False, ["sd_model_checkpoint", "localization"], True),
            # Marker left by an older version that accepted the text as pinned.
            ("sd_model_checkpoint, localization", True, ["sd_model_checkpoint", "localization"], True),
            ("sd_model_checkpoint", True, ["sd_model_checkpoint"], False),
            ("", False, ["localization"], True),
            ("", True, [], False),
            ("a, ,localization ,", False, ["a", "localization"], True),
            ("a, ,localization ,", True, ["a", "localization"], True),
        )
        for text, marker, expected, pinned in cases:
            with self.subTest(text=text, marker=marker):
                host = self.make_host()
                if marker:
                    with open(host.marker, "w", encoding="utf-8") as f:
                        f.write("older version\n")
                host.opts.data["quicksettings_list"] = text
                self.run_setup(host)
                self.assertEqual(host.opts.quicksettings_list, expected)
                self.assertIsInstance(host.opts.quicksettings_list, list)
                self.assertEqual(self.saved_quicksettings(host), expected)
                self.assertEqual(os.path.exists(host.marker), marker or pinned)
                section = host.opts.data_labels["localization"].section[0]
                self.assertEqual(section, None if pinned else "ui")
                self.assert_language_reachable(host)

    def test_tuple_quicksettings_list(self):
        # Only in memory (json.load gives lists); the hosts enumerate it fine.
        host = self.make_host()
        saves = self.count_saves(host)
        host.opts.data["quicksettings_list"] = ("sd_model_checkpoint", "localization")
        self.run_setup(host)
        self.assertEqual(saves, [])
        self.assertEqual(host.opts.quicksettings_list, ("sd_model_checkpoint", "localization"))
        self.assertTrue(os.path.exists(host.marker))
        self.assertIsNone(host.opts.data_labels["localization"].section[0])
        self.assert_language_reachable(host)

        host = self.make_host()
        saves = self.count_saves(host)
        host.opts.data["quicksettings_list"] = ("sd_model_checkpoint",)
        self.run_setup(host)
        self.assertEqual(len(saves), 1)
        self.assertEqual(host.opts.quicksettings_list, ["sd_model_checkpoint", "localization"])
        self.assertEqual(self.saved_quicksettings(host), ["sd_model_checkpoint", "localization"])
        self.assertTrue(os.path.exists(host.marker))
        self.assertIsNone(host.opts.data_labels["localization"].section[0])

    def test_unknown_quicksettings_shapes_are_left_alone(self):
        for value in (None, 7):
            with self.subTest(value=value):
                host = self.make_host()
                saves = self.count_saves(host)
                host.opts.data["quicksettings_list"] = value
                self.run_setup(host)
                self.assertEqual(saves, [])
                self.assertIs(host.opts.data["quicksettings_list"], value)
                self.assertFalse(os.path.exists(host.marker))
                self.assertEqual(host.opts.data_labels["localization"].section[0], "ui")

    def test_frozen_quicksettings_list_does_not_abort_startup(self):
        # --freeze-specific-settings / --freeze-settings / --freeze-settings-in-sections
        # make Options.__setattr__ assert: the first-run pin must give up quietly
        # (no marker, list untouched) and the later startup steps must still run.
        frozen = (
            {"freeze_specific_settings": "quicksettings_list"},
            {"freeze_settings": True},
            {"freeze_settings_in_sections": "ui"},
        )
        for flags in frozen:
            with self.subTest(**flags):
                host = self.make_host(quicksettings=["sd_model_checkpoint"])
                cmd_opts = host.options.cmd_opts
                for name, value in flags.items():
                    setattr(cmd_opts, name, value)
                _, out = self.run_setup(host)
                self.assertEqual(host.opts.quicksettings_list, ["sd_model_checkpoint"])
                self.assertFalse(os.path.exists(host.marker))
                self.assertIn("[Language Diffusion] loaded", out)
                # Not pinned (or a frozen 'ui' section, see the test below):
                # the setting stays on the Settings page.
                self.assertEqual(host.opts.data_labels["localization"].section[0], "ui")
                self.assert_language_reachable(host)
                self.assertEqual(host.rescan_calls, 1)
                self.assertIsNotNone(host.opts.data_labels["localization"].onchange)
        # A text value needs a rewrite, which the freeze refuses: still no
        # marker, value unchanged, and the startup continues.
        for flags in frozen:
            with self.subTest(text=True, **flags):
                host = self.make_host()
                host.opts.data["quicksettings_list"] = "sd_model_checkpoint, localization"
                cmd_opts = host.options.cmd_opts
                for name, value in flags.items():
                    setattr(cmd_opts, name, value)
                _, out = self.run_setup(host)
                self.assertEqual(host.opts.quicksettings_list, "sd_model_checkpoint, localization")
                self.assertFalse(os.path.exists(host.marker))
                self.assertIn("[Language Diffusion] loaded", out)
                self.assertEqual(host.opts.data_labels["localization"].section[0], "ui")
                self.assert_language_reachable(host)
                self.assertEqual(host.rescan_calls, 1)
                self.assertIsNotNone(host.opts.data_labels["localization"].onchange)

    def test_section_freeze_still_freezes_localization(self):
        # --freeze-settings-in-sections ui must keep the language frozen:
        # Options.__setattr__ checks info.section[0], so moving the setting
        # out of 'ui' would silently make it writable again.
        for frozen in ("ui", " saving-images , ui "):
            with self.subTest(freeze_settings_in_sections=frozen):
                host = self.make_host()
                host.options.cmd_opts.freeze_settings_in_sections = frozen
                self.run_setup(host)
                info = host.opts.data_labels["localization"]
                self.assertEqual(info.section[0], "ui")
                self.assertEqual(info.label, "Language")
                with self.assertRaises(AssertionError):
                    host.opts.localization = "it_IT"
                self.assertEqual(host.opts.localization, "None")

    def test_other_frozen_sections_still_hide_the_setting(self):
        for frozen in (None, "saving-images", "uix"):
            with self.subTest(freeze_settings_in_sections=frozen):
                host = self.make_host()
                host.options.cmd_opts.freeze_settings_in_sections = frozen
                self.run_setup(host)
                self.assertIsNone(host.opts.data_labels["localization"].section[0])
                host.opts.localization = "it_IT"
                self.assertEqual(host.opts.localization, "it_IT")

    def test_language_change_rebuilds_cached_page_head(self):
        host = self.make_host()
        _, _ = self.run_setup(host)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            changed = host.opts.set("localization", "it_IT")
        self.assertTrue(changed)
        self.assertEqual(host.reload_calls, 1)
        self.assertIn("it_IT", out.getvalue())
        self.assertEqual(host.errors, [])

    def test_startup_banner_names_active_language(self):
        host = self.make_host()
        _, out = self.run_setup(host)
        self.assertIn("[Language Diffusion] loaded", out)
        self.assertIn("English", out)


if __name__ == "__main__":
    unittest.main()
