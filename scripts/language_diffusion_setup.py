"""
sd-webui-language-diffusion — UI setup: top-bar picker, hidden from Settings while pinned.

This script does three UI things at Forge startup, plus the
housekeeping in items 4 and 5:

1. **Hide the Localization setting from the Settings page.** Sets the
   first element of the OptionInfo's `section` tuple to `None`.
   Forge's `modules/ui_settings.py` interprets a `None` section_id
   as "skip this setting" — neither the sidebar entry nor the
   right-pane field are rendered. The setting still works in
   quicksettings because that loop ignores `section[0]`. Done only
   while `localization` is pinned to the quicksettings row (otherwise
   the setting stays on the Settings page, so the language can always
   be changed), and skipped when the host freezes the setting's
   section with --freeze-settings-in-sections, so the freeze keeps
   applying.

2. **Rename 'None' to 'English' in the dropdown.** Wraps the
   OptionInfo's `component_args` callable so the choices list now
   contains `("English", "None")` as a (label, value) tuple in place
   of the raw `"None"` string. The visible label "English" is
   auto-translated by the bundled locale JSONs (Inglese / Inglés /
   Anglais / Englisch / 英语 / 英語), while the underlying persisted
   value remains "None" for compatibility with Forge's existing
   "no JSON loaded → English source strings" semantics. Gradio 4+
   only: on Gradio 3 (AUTOMATIC1111 1.10) the raw codes are kept and
   the picker script shows the names.

3. **Auto-pin to quicksettings (first install or reset config).** Appends
   `localization` to `shared.opts.quicksettings_list` so the
   language dropdown appears in the quicksettings at the top of
   the WebUI (with UI Preset / Checkpoint / VAE). Tracked by a
   `.first-run-pinned` marker file inside the extension folder:
     - First install: pin added.
     - User removes the pin later via Settings → User Interface →
       Quicksettings List: stays removed (marker prevents re-pinning).
     - config.json is deleted or reset (some Forge Neo updates ask for
       it): no list is saved any more, so the pin is added again even
       though the marker is still there.
     - User uninstalls and reinstalls: marker is gone with the folder,
       so pin gets re-added on next launch.
   A quicksettings value stored as text in a hand-edited config.json
   is converted to a list on every launch (the hosts only render a
   list); the user's entries are kept.

4. **Locale rescan and head rebuild.** Re-runs list_localizations()
   and registers an opts.onchange("localization") callback that calls
   ui_gradio_extensions.reload_javascript(), so the cached <head> (and
   with it window.localization) is rebuilt when the language changes.

5. **Console log.** Prints the "[Language Diffusion] loaded" startup
   banner and a "UI language changed" line on every switch.

The three UI actions are pure reorganisation. The setting key,
dropdown options, persistence and PNG infotext format are unchanged
(the picker script reloads the page itself after a pick). If the
extension is disabled or removed, a pinned 'localization' stays in the
top bar as the plain 'Localization' dropdown, because the pin is saved
in config.json. The setting returns to the Settings page only after the
user removes it from the Quicksettings list.
"""

import os
from modules import shared


_EXT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FIRST_RUN_MARKER = os.path.join(_EXT_ROOT, ".first-run-pinned")
# Key of config.json used when that file cannot be written.
_FIRST_RUN_KEY = "language_diffusion_pinned"

# Display labels for the language dropdown — autoglottonyms (the name
# of each language in its own language) plus "English" for the
# source-language option. The bundled locale JSONs translate
# "English" itself (Inglese / Inglés / Anglais / Englisch / 英语 /
# 英語) so the dropdown's source-language entry follows the active
# UI language. The other entries are kept in their native form — the
# universal convention for language pickers.
LOCALE_DISPLAY_NAMES = {
    "None": "English",
    "it_IT": "Italiano",
    "es_ES": "Español",
    "fr_FR": "Français",
    "de_DE": "Deutsch",
    "zh_CN": "简体中文",
    "ja_JP": "日本語",
    "pt_BR": "Português",
    "ru_RU": "Русский",
    "ko_KR": "한국어",
    "pl_PL": "Polski",
}


def _gradio_supports_tuple_choices() -> bool:
    """True on Gradio 4+, whose Dropdown accepts (label, value) choices.
    False on Gradio 3 or when the version cannot be read."""
    try:
        import gradio

        return int(str(gradio.__version__).split(".")[0]) >= 4
    except Exception:
        return False


def _section_is_frozen(section_id) -> bool:
    """True when the host was started with --freeze-settings-in-sections
    naming `section_id` (same parsing as the host's Options.__setattr__).
    False when the flag is unset or cannot be read."""
    try:
        from modules.shared_cmd_options import cmd_opts

        frozen = getattr(cmd_opts, "freeze_settings_in_sections", None)
        if not frozen:
            return False
        return section_id in [s.strip() for s in frozen.split(",")]
    except Exception:
        return False


def relocate_localization_setting() -> None:
    """Remember the setting's original Settings section (hidden later
    by hide_setting_when_pinned() while pinned) and rename its 'None'
    option to 'English' for clarity.

    Two changes concern the existing `OptionInfo`:

    1. `section` → `(None, "Language Diffusion")`, set by
       hide_setting_when_pinned() only while 'localization' is pinned
       — Forge's `modules/ui_settings.py` checks `item.section[0]`:
         section_must_be_skipped = item.section[0] is None
       and skips both the sidebar entry and the right-pane rendering
       when that flag is True. The setting still works in the
       quicksettings row because `add_quicksettings()` iterates
       `opts.quicksettings_list` on a separate code path that doesn't
       care about `section[0]`.

    2. `component_args` wrapped so the choices list returns
       `("English", "None")` as a (label, value) tuple in place of
       the raw string `"None"`. The visible label is "English"
       (auto-translated to Inglese / Inglés / Anglais / Englisch /
       英语 / 英語 by the bundled locale JSONs), while the underlying
       value remains "None" — preserving Forge's existing semantics
       (no JSON loaded → English source strings). Gradio 4+ only: on
       Gradio 3 (AUTOMATIC1111 1.10) the raw codes are kept.

    Change 1 is applied by hide_setting_when_pinned(), after the
    first-run pin: here the original section is only remembered on the
    OptionInfo, so a later import (Reload UI) can put it back. No-op on
    forks where the setting isn't registered. Idempotent on every
    attribute that we touch.
    """
    info = shared.opts.data_labels.get("localization")
    if info is None:
        return

    # Remember the host's own section once, before anything changes it.
    if getattr(info, "_language_diffusion_original_section", None) is None:
        info._language_diffusion_original_section = (info.section, info.category_id)

    # ── rename visible field label "Localization" → "Language" ──
    # "Language" is a key in every bundled locale JSON
    # ("Lingua" / "Idioma" / "Langue" / "Sprache" / "语言" / "言語"),
    # so the dropdown label auto-translates with the rest of the UI.
    if info.label != "Language":
        info.label = "Language"

    # ── autoglottonym choice labels ───────────────────────────
    # Replace each raw choice ("None" / "it_IT" / "es_ES" / ...) with
    # a (display_label, value) tuple from LOCALE_DISPLAY_NAMES. The
    # persisted value column stays unchanged, so Forge's internal
    # logic — which keys on the raw locale code — keeps working.
    #
    # We wrap the `component_args` callable so this transformation
    # runs every time the host re-reads the dropdown's choices (on each
    # page load and when the refresh button next to the picker is used,
    # which is also when a locale JSON added at runtime shows up).
    original_args = info.component_args

    # Guard against re-wrapping if we have already patched this entry.
    if getattr(original_args, "_language_diffusion_patched", False):
        return

    # Gradio 3 (A1111 1.10) has no (label, value) choices: it would show
    # and save the str() of each tuple. Keep the raw codes there; the
    # picker script maps them to flags instead.
    if not _gradio_supports_tuple_choices():
        return

    def _to_autoglottonym_choices(choices):
        out = []
        for c in choices:
            if isinstance(c, tuple):
                # Already (label, value) — leave alone.
                out.append(c)
                continue
            label = LOCALE_DISPLAY_NAMES.get(c, c)
            out.append((label, c))
        return out

    if callable(original_args):

        def patched_args():
            d = dict(original_args())  # copy to avoid mutating cached state
            d["choices"] = _to_autoglottonym_choices(d.get("choices", []))
            return d

        patched_args._language_diffusion_patched = True
        info.component_args = patched_args

    elif isinstance(original_args, dict):
        new_args = dict(original_args)
        new_args["choices"] = _to_autoglottonym_choices(new_args.get("choices", []))

        def patched_args(_new=new_args):
            return _new

        patched_args._language_diffusion_patched = True
        info.component_args = patched_args


def _quicksettings_items(value):
    """quicksettings_list as the list the hosts can render, or None for
    an unknown shape. A comma string (hand-edited config.json) is split:
    both hosts enumerate the raw value, so a string renders nothing."""
    if isinstance(value, (list, tuple)):
        return list(value)
    if isinstance(value, str):
        return [s.strip() for s in value.split(",") if s.strip()]
    return None  # None, numbers, dicts: leave the config alone


def _has_pin(value) -> bool:
    """'localization' is in a value shape that the hosts actually render."""
    return isinstance(value, (list, tuple)) and "localization" in value


def pin_to_quicksettings_once() -> None:
    """On first install, or after a config.json reset, append
    'localization' to Forge's `quicksettings_list` so the language
    picker shows up in the top bar (rightmost, via the right-pin CSS
    rule in style.css).

    Forge stores the quicksettings list as a Python list (the
    OptionInfo default is `[]`, see modules/shared_options.py). The
    DropdownMulti component handles it as such. We append the
    'localization' identifier to that list, persist the config, and
    drop a marker file inside the extension folder so subsequent
    launches do not re-pin (letting the user remove the entry from
    the list later if they prefer). A removed pin leaves a saved list
    without the entry; after a reset no list is saved at all, and the
    pin is added again.

    A value stored as text (a hand-edited config.json) is converted to
    a list on every launch, keeping the user's entries: the hosts only
    render a list. Lists and tuples are left alone once the marker
    exists.

    When the marker cannot be written (read-only extension folder) the
    same note goes to config.json, under _FIRST_RUN_KEY: both hosts keep
    the keys they do not know.
    """
    try:
        current = shared.opts.quicksettings_list
    except Exception:
        # Setting not registered on this WebUI fork.
        return

    items = _quicksettings_items(current)
    if items is None:
        return  # Unknown shape; bail out rather than corrupt the config.

    # Options.load() keeps only the saved keys: without quicksettings_list
    # config.json was reset, the user did not remove the pin.
    done_before = os.path.exists(_FIRST_RUN_MARKER) or shared.opts.data.get(_FIRST_RUN_KEY) is True
    first_run = not done_before or "quicksettings_list" not in shared.opts.data
    if first_run and "localization" not in items:
        items.append("localization")

    # Reload UI imports this script again without reading config.json: a list
    # changed in memory whose save failed looks saved, so it is noted on the
    # OptionInfo, which outlives the reload.
    info = shared.opts.data_labels.get("quicksettings_list")
    if isinstance(current, str) or items != list(current) or getattr(info, "_language_diffusion_unsaved", False):
        # Persist immediately so the change survives the launch even
        # if the user never clicks "Apply settings" again.
        try:
            # Raises when the host freezes settings (--freeze-settings,
            # --freeze-settings-in-sections, --freeze-specific-settings).
            shared.opts.quicksettings_list = items
            shared.opts.save(shared.config_filename)
            if info is not None:
                info._language_diffusion_unsaved = False
        except Exception:
            if info is not None:
                info._language_diffusion_unsaved = True
            # Frozen or persistence failed — don't claim "first run done"
            # so we retry next launch.
            return

    # Mark first-run setup as complete only when the stored value is a
    # pin the hosts render (whether we just added it or it was there).
    if not (first_run and _has_pin(shared.opts.quicksettings_list)):
        return
    try:
        with open(_FIRST_RUN_MARKER, "w", encoding="utf-8") as f:
            f.write(
                "Created by sd-webui-language-diffusion on first install.\n"
                "This file prevents re-pinning 'localization' to the "
                "quicksettings row on subsequent launches, so removing "
                "the entry via Settings > User Interface > Quicksettings "
                "List stays removed.\n\n"
                "Delete this file to have the extension re-pin "
                "'localization' on next launch.\n"
            )
    except Exception:
        # Without a note the next launch would pin again what the user removed.
        try:
            shared.opts.data[_FIRST_RUN_KEY] = True
            shared.opts.save(shared.config_filename)
        except Exception:
            pass  # Neither can be written: we retry next launch.


def _localization_is_pinned() -> bool:
    """True when 'localization' is in quicksettings_list and the host
    renders the quicksettings row (not --freeze-settings, which moves
    every quicksetting back to the Settings page). Only a list or tuple
    counts: both hosts iterate the value as is."""
    try:
        current = shared.opts.quicksettings_list
    except Exception:
        return False
    if not _has_pin(current):
        return False
    try:
        from modules.shared_cmd_options import cmd_opts

        return not getattr(cmd_opts, "freeze_settings", False)
    except Exception:
        return True


def hide_setting_when_pinned() -> None:
    """Hide the localization setting from the Settings page only while
    the top-bar picker exists; otherwise restore its original section.

    The pin is best-effort and runs once (marker file), so it can be
    missing: frozen quicksettings_list, or the user removed it. Hiding
    the setting then would leave no language picker anywhere in the UI.
    """
    info = shared.opts.data_labels.get("localization")
    if info is None:
        return
    original = getattr(info, "_language_diffusion_original_section", None)
    if original is None:
        return
    section, category_id = original

    # ── hide from Settings page (None section_id ⇒ skipped by Forge) ──
    # Keep the label "Language Diffusion" in the tuple anyway so any
    # debug tooling that reads `info.section[1]` still has a sensible
    # name to display. category_id is irrelevant then (no section tab
    # is built), so it is normalised to None.
    # Skipped when the host freezes the setting's own section: the host's
    # Options.__setattr__ checks `info.section[0]` against
    # --freeze-settings-in-sections, so moving the setting out of it would
    # silently make the language writable again.
    if _localization_is_pinned() and not _section_is_frozen(section[0] if section else None):
        section, category_id = (None, "Language Diffusion"), None

    if info.section != section:
        info.section = section
    if info.category_id != category_id:
        info.category_id = category_id


def force_localization_rescan() -> None:
    """Force Forge to re-scan all localization JSON files (root +
    extensions) after our extension has loaded.

    Both hosts (Forge Neo and AUTOMATIC1111) call
    `extensions.list_extensions()` and then `list_localizations()` in
    `modules/initialize.py` before extension scripts are loaded, and
    that scan already includes every extension's `localizations/`
    folder (via `scripts.list_scripts`). So the first scan normally
    sees our bundled JSONs.

    This second call is only a safety net: it re-syncs the
    `localizations` dict with what is on disk (for example if locale
    files were added or changed after the first scan) before the UI
    is built.

    Best-effort: silently swallow failures. If the rescan can't run
    for any reason, we just fall back to whatever Forge already
    cached.
    """
    try:
        from modules import localization
        from modules.shared_cmd_options import cmd_opts

        localization.list_localizations(cmd_opts.localizations_dir)
    except Exception:
        pass


def register_reload_on_localization_change() -> None:
    """Re-build Forge's cached <head> HTML whenever `localization`
    changes, so the new JSON contents are injected into
    `window.localization` on the next browser request.

    Why this is needed:

    Forge generates the html `<head>` block once at startup via
    `modules.ui_gradio_extensions.reload_javascript()`. That function
    calls `localization_js(shared.opts.localization)`, captures the
    result in a local variable `js`, and binds a closure as Gradio's
    `TemplateResponse`. Every subsequent browser fetch of the WebUI
    page reuses that captured `js` — so even after the user changes
    the language via the quicksettings dropdown and config.json is
    updated to e.g. `localization="de_DE"`, the cached head still
    says `window.localization = {<italian contents>}`.

    `modules/ui_settings.py` calls `reload_javascript()` only from the
    "Reload custom script bodies" button (Forge Neo and AUTOMATIC1111
    alike); neither Settings-page Apply (`run_settings`) nor a
    quicksettings change (`run_settings_single`) rebuilds the head.
    We bridge that gap by registering an `onchange` callback on the
    `localization` option: `opts.set(key, value)` invokes
    `option.onchange()` automatically, so whenever the new locale is
    saved, our callback fires and rebuilds the cached head.

    The browser's subsequent `location.reload()` (triggered by our
    forge_language_flags.js polling) then fetches the fresh head
    with the correct JSON inlined.
    """
    try:
        from modules import shared as _shared

        def _on_localization_change():
            global _last_localization
            try:
                from modules.ui_gradio_extensions import reload_javascript
                reload_javascript()
            except Exception:
                pass
            # Announce the switch in the console: "old -> new" with the new
            # language highlighted (same colour as the startup banner).
            # Purely cosmetic and fully guarded — never breaks a language change.
            try:
                new_code = getattr(_shared.opts, "localization", None) or "None"
                if new_code != _last_localization:
                    old_label = _lang_label(_last_localization or "None")
                    new_label = _lang_label(new_code)
                    new_hl = f"{_BANNER_LANG_COLOR}{new_label}{_BANNER_COLOR_RESET}"
                    try:
                        print(f"[Language Diffusion] UI language changed: {old_label} → {new_hl}")
                    except UnicodeEncodeError:
                        # cp1252 console: drop native names / arrow to ASCII.
                        so = "English" if _last_localization in (None, "None") else _last_localization
                        sn = "English" if new_code == "None" else new_code
                        print(f"[Language Diffusion] UI language changed: {so} -> "
                              f"{_BANNER_LANG_COLOR}{sn}{_BANNER_COLOR_RESET}")
                    _last_localization = new_code
            except Exception:
                pass

        # opts.onchange(key, func, call=True) — call=True would run the
        # callback once immediately, which we want to avoid (the head
        # has already been built once correctly at boot).
        _shared.opts.onchange("localization", _on_localization_change, call=False)
    except Exception:
        pass


# ANSI colour applied to the active-language value in the startup banner.
# Forge's own console logging already uses ANSI, so this renders fine in the
# Stability Matrix console and modern terminals. Swap to "\033[94m" for blue.
_BANNER_LANG_COLOR = "\033[92m"  # bright green
_BANNER_COLOR_RESET = "\033[0m"

# Last-seen UI locale, so a language switch can be logged as "old -> new".
# Seeded by log_startup_state() at boot and updated by _on_localization_change().
_last_localization = None


def _lang_label(code: str) -> str:
    """Human label for a locale code: 'Italiano (it_IT)', or
    'English (source strings)' for the no-localization default."""
    if not code or code == "None":
        return "English (source strings)"
    return f"{LOCALE_DISPLAY_NAMES.get(code, code)} ({code})"


def log_startup_state() -> None:
    """Print a friendly one-line banner to the Forge startup console so it
    is obvious that the extension loaded and which UI language is active.
    The language value is highlighted in colour (green by default).

    Purely cosmetic — wrapped so it can never affect startup. Robust to the
    terminal encoding: native language names (日本語 / Русский / 简体中文 …)
    fall back to the bare locale code if the console can't encode them
    (e.g. a legacy cp1252 Windows terminal), so the line always prints.
    """
    global _last_localization
    try:
        code = getattr(shared.opts, "localization", None) or "None"
        lang = _lang_label(code)
        # Seed the change-tracker so the first switch logs the correct "old".
        _last_localization = code

        # How many locale JSONs Forge can actually see (root + extensions).
        try:
            from modules import localization

            n_locales = len(localization.localizations)
        except Exception:
            n_locales = 0
        tail = f"  ·  {n_locales} locales available" if n_locales else ""

        lang_hl = f"{_BANNER_LANG_COLOR}{lang}{_BANNER_COLOR_RESET}"
        try:
            print(f"[Language Diffusion] loaded — UI language: {lang_hl}{tail}")
        except UnicodeEncodeError:
            # Console can't encode the native name / fancy punctuation:
            # retry with an ASCII-only variant (bare code, plain dashes).
            # The colour codes are ASCII, so they stay on the fallback too.
            safe_lang = "English (source strings)" if code == "None" else code
            safe_hl = f"{_BANNER_LANG_COLOR}{safe_lang}{_BANNER_COLOR_RESET}"
            safe_tail = f" ({n_locales} locales available)" if n_locales else ""
            print(f"[Language Diffusion] loaded -- UI language: {safe_hl}{safe_tail}")
    except Exception:
        pass


# Run at module import. Forge loads extension scripts during startup,
# after the default settings have been registered (so `localization`
# exists in `data_labels`) but before the Settings UI is constructed
# (so reassigning `.section` and appending to `quicksettings_list`
# are both picked up at render time). The setting is hidden only after
# the pin, once it is known whether the top-bar picker exists.
relocate_localization_setting()
pin_to_quicksettings_once()
hide_setting_when_pinned()
force_localization_rescan()
register_reload_on_localization_change()
log_startup_state()
