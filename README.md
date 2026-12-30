<div align="center">
  <img src="docs/img/cover.jpg" alt="Language Diffusion: the whole Stable Diffusion WebUI in your language, for Forge Neo and AUTOMATIC1111, with a flag language picker in the top bar" width="100%" />

  <br /><br />

  [![Forge Neo](https://img.shields.io/badge/Forge-Neo-7c3aed.svg)](https://github.com/Haoming02/sd-webui-forge-classic)
  [![AUTOMATIC1111](https://img.shields.io/badge/AUTOMATIC1111-1.10-7c3aed.svg)](https://github.com/AUTOMATIC1111/stable-diffusion-webui)
  [![Languages](https://img.shields.io/badge/languages-10-a855f7.svg)](#what-you-get)
  [![License: MIT](https://img.shields.io/badge/license-MIT-a855f7.svg)](LICENSE)

  🇮🇹  🇪🇸  🇫🇷  🇩🇪  🇨🇳  🇯🇵  🇧🇷  🇷🇺  🇰🇷  🇵🇱

  <sub>by <a href="https://github.com/xXIlRizzoXx">xXIlRizzoXx</a> · multilingual UI extension for Stable Diffusion WebUI Forge — Neo and AUTOMATIC1111</sub>
</div>

---

## 📊 Translation coverage

Measured on the source code of each version: the share of the interface texts
the WebUI's localization can translate that Language Diffusion translates, in
all 10 languages. Texts no dictionary can reach (text built on the spot, the
browser's own dialogs) are not counted; blocks split by inline markup (bold
words, links) are translated as whole blocks but are not counted either. The
few left in English are kept on purpose: Stable Diffusion terms and short
labels such as Hires. fix, Prompt S/R, Full, Tab or Automatic (see
[Not translated](#not-translated-kept-in-english-on-purpose)).

| WebUI | Version checked | Translated |
|---|---|:---:|
| 🌐 [Forge — Neo](https://github.com/Haoming02/sd-webui-forge-classic) | 2026-12-29 (137a0bb8) | **98.6 %** |
| 🌐 [AUTOMATIC1111](https://github.com/AUTOMATIC1111/stable-diffusion-webui) | 1.10.1 | **99.1 %** |

**Translated extensions**, by author:

| Author | Extension | Version checked | Translated |
|---|---|---|:---:|
| [xXIlRizzoXx](https://github.com/xXIlRizzoXx) | ⭐ [ADetailer Ultimate](https://github.com/xXIlRizzoXx/adetailer-ultimate) | v26.2.0+plus.11.1 | **99.6 %** |
| [xXIlRizzoXx](https://github.com/xXIlRizzoXx) | ⭐ [Metadata Removal](https://github.com/xXIlRizzoXx/sd-forge-metadata-removal) | v1.1.0 | **100 %** |
| [AlUlkesh](https://github.com/AlUlkesh) | 📁 [Image Browser](https://github.com/AlUlkesh/stable-diffusion-webui-images-browser) | commit 4aff849 | **100 %** |
| [DominikDoom](https://github.com/DominikDoom) | 🤝 [Tag Autocomplete](https://github.com/DominikDoom/a1111-sd-webui-tagcomplete) | commit 42ad4a3 | **100 %** |
| [KohakuBlueleaf](https://github.com/KohakuBlueleaf) | 🤝 [TIPO / DanTagGen](https://github.com/KohakuBlueleaf/z-tipo-extension) | commit 549a433 | **97.9 %** |
| [LeonWGal](https://github.com/LeonWGal) | 🤝 [Agent Scheduler](https://github.com/LeonWGal/agent-scheduler-neo) | commit f14b0b8 | **97.4 %** |
| [LeonWGal](https://github.com/LeonWGal) | 🤝 [Anima Ref Adapter](https://github.com/LeonWGal/anima-ref-adapter-neo) | commit 4ae0bce | **96.7 %** |
| [LeonWGal](https://github.com/LeonWGal) | 🤝 [Booru Tags Gacha](https://github.com/LeonWGal/booru-tags-gacha) | commit f4414c0 | **100 %** |
| [zixaphir](https://github.com/zixaphir) | 🤝 [Civitai Helper](https://github.com/zixaphir/Stable-Diffusion-Webui-Civitai-Helper) | commit 93ca8af | **100 %** |

🤝 = community extension. What is left in English are the short words kept
English on purpose, because a key renames its text anywhere on the page:
*Key*, *Restart*, *Advanced*, *full* / *partial* and *Shuffle* (another
extension or the WebUI shows them with another meaning). The paging words
*Page* / *of* / *to* of Agent Scheduler's task grid stay English for the
same reason; they come from the grid library bundled in its script, whose
texts are not counted (its empty-list message and page size label are
translated). The choices of
Agent Scheduler's checkpoint menu (*Current Checkpoint*, *Runtime
Checkpoint*, hidden by default) also stay English and are not counted: the
extension reads them back as text when it queues a task. So does the label
of TIPO's *Tag Prompt* box: Tag Autocomplete finds that box by its English
label to offer tag completion there. Notifications that
an extension draws outside the Gradio page, such as Agent Scheduler's,
cannot be reached by any dictionary and are not counted.

---

## ✨ What it does

<img src="docs/img/01-picker.jpg" alt="The language picker: in the top bar, with native names and flags; pick a language and the page reloads in it" width="100%" />

<img src="docs/img/07-a1111.jpg" alt="AUTOMATIC1111: the same picker, flags and translations in AUTOMATIC1111 1.10, on Gradio 3" width="100%" />

<img src="docs/img/02-everything.jpg" alt="The whole interface: every label, hint, tooltip and button of txt2img, img2img, Extras, PNG Info and the built-in extensions" width="100%" />

<img src="docs/img/03-settings.jpg" alt="Settings: every section, label, choice and hint translated" width="100%" />

<img src="docs/img/04-adetailer.jpg" alt="Extensions: ADetailer Ultimate, Metadata Removal and Image Browser translated, every ADetailer tab included" width="100%" />

<img src="docs/img/08-plus9-panel.jpg" alt="ADetailer Ultimate plus.9: Copy, Paste, Swap with the copied tab and Paste into every tab, and the hover text of every option, translated" width="100%" />

<img src="docs/img/09-plus9-settings.jpg" alt="Settings &gt; ADetailer: the plus.9 settings and their help lines translated" width="100%" />

<img src="docs/img/10-plus10-guide.jpg" alt="ADetailer Ultimate plus.10: the Guide: several subjects, one LoRA each, translated with its choices, subject rows and warnings" width="100%" />

<img src="docs/img/11-plus10-settings.jpg" alt="ADetailer Ultimate plus.10: Masked content and the new settings with their help lines translated" width="100%" />

<img src="docs/img/12-forge-json-builder.jpg" alt="Forge Neo JSON Builder page of Extra Networks: sections, buttons, hover tips and placeholders translated" width="100%" />

<img src="docs/img/13-forge-extensions.jpg" alt="The rewritten Forge Neo Extensions tab translated: Installed, Available, Install from URL" width="100%" />

<img src="docs/img/14-forge-settings.jpg" alt="New Forge Neo settings translated: Moss-Image Skip Layer Guidance, reference image size, Alpha Threshold" width="100%" />

<img src="docs/img/15-settings-markup.jpg" alt="Settings help lines and notes with bold words or links translated in full, markup kept" width="100%" />

<img src="docs/img/16-community-extensions.jpg" alt="Six community extensions translated: the TIPO panel, the Anima Ref Adapter reference settings and the Tag Autocomplete settings, in Italian" width="100%" />

<img src="docs/img/17-coverage.jpg" alt="Translation coverage: Forge Neo 98.6 % and AUTOMATIC1111 99.1 %, ADetailer Ultimate 99.6 % and Metadata Removal 100 % first, then the community extensions by author, each in all 10 languages" width="100%" />

<img src="docs/img/05-languages.jpg" alt="Ten languages: the same screen in German, Japanese, Russian and Simplified Chinese" width="100%" />

<img src="docs/img/06-inpaint.jpg" alt="img2img and inpaint: modes, canvas, ControlNet units and Extra networks translated" width="100%" />

<sub>Screenshots taken on Forge Neo and AUTOMATIC1111 1.10. Technical Stable Diffusion terms (checkpoint, VAE, sampler, LoRA, CFG …) stay in English on purpose, as most users search for them that way.</sub>

---

> [!Important]
> ### 🙏 Native speakers — please help review!
>
> The ten locale dictionaries shipped here were **produced with
> machine-assisted translation** and lightly sanity-checked. They are
> functional but **not yet polished by native speakers**. If you read
> any of these languages natively (especially if you use Stable
> Diffusion in that language), it would be amazing if you could:
>
> - Skim through your locale's JSON file for awkward phrasings,
>   mistranslations, or wrong tone.
> - Suggest corrections — either via a Pull Request
>   ([guide below](#contributing-translations)) or by opening an
>   [Issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues)
>   listing the keys you'd change and your suggestions.
> - Flag entries that are **missing or wrong** — even single-line
>   reports are welcome.
> - Sign up to maintain your locale long-term if you'd like to —
>   open an issue saying "I want to maintain `xx_XX`".
>
> Files to review (all locales have the same keys; the measured coverage is
> in [Translation coverage](#-translation-coverage)):
>
> | Locale | File | What's needed |
> |---|---|---|
> | 🇮🇹 Italiano | [`it_IT.json`](localizations/it_IT.json) | review polish |
> | 🇪🇸 Español | [`es_ES.json`](localizations/es_ES.json) | review polish |
> | 🇫🇷 Français | [`fr_FR.json`](localizations/fr_FR.json) | review polish |
> | 🇩🇪 Deutsch | [`de_DE.json`](localizations/de_DE.json) | review polish |
> | 🇨🇳 简体中文 | [`zh_CN.json`](localizations/zh_CN.json) | review polish |
> | 🇯🇵 日本語 | [`ja_JP.json`](localizations/ja_JP.json) | review polish |
> | 🇧🇷 Português | [`pt_BR.json`](localizations/pt_BR.json) | review polish |
> | 🇷🇺 Русский | [`ru_RU.json`](localizations/ru_RU.json) | review polish |
> | 🇰🇷 한국어 | [`ko_KR.json`](localizations/ko_KR.json) | review polish |
> | 🇵🇱 Polski | [`pl_PL.json`](localizations/pl_PL.json) | review polish |
>
> **Don't know a listed language but want to add a new one?** See
> [Adding a brand-new language](#adding-a-brand-new-language).
> Suggestions for which locale to add next are also welcome via Issue.

---

## Table of contents

1. [What this is](#what-this-is)
2. [What you get](#what-you-get)
3. [Install](#install)
4. [First-time setup](#first-time-setup)
5. [Daily use](#daily-use)
6. [The language picker in the top bar](#the-language-picker-in-the-top-bar)
7. [What gets translated and what doesn't](#what-gets-translated-and-what-doesnt)
8. [How it works internally](#how-it-works-internally)
9. [File-by-file reference](#file-by-file-reference)
10. [Contributing translations](#contributing-translations)
11. [Adding a brand-new language](#adding-a-brand-new-language)
12. [Releases](#releases)
13. [Compatibility](#compatibility)
14. [Troubleshooting](#troubleshooting)
15. [Uninstall](#uninstall)
16. [Limitations and roadmap](#limitations-and-roadmap)
17. [Credits and license](#credits-and-license)

---

## What this is

**Language Diffusion** is an extension that adds full multilingual support
to **Stable Diffusion WebUI Forge — Neo**. It ships:

- **Ten complete locale dictionaries** (Italian, Spanish, French, German,
  Simplified Chinese, Japanese, Brazilian Portuguese, Russian, Korean,
  Polish), each translating 3700 UI strings end to end — labels,
  dropdown choices, settings descriptions, tooltips, error messages,
  sub-tab names, modal text, for both the Forge Neo and the
  AUTOMATIC1111 1.10 core UI. Includes 541 keys covering the panel and
  settings of the [ADetailer Ultimate](https://github.com/xXIlRizzoXx/adetailer-ultimate)
  extension (when installed) so the ADetailer panel translates in place
  with the rest of the UI (a few parts stay English by that extension's
  design, see [Translated extensions](#translated-extensions)).
- **Inline SVG national flags** decorating the localization dropdown so
  you can pick a language at a glance. The flags are vector graphics
  embedded in the JavaScript, so they render identically on Windows,
  macOS, and Linux without depending on the operating system's emoji
  font.
- **A tooltip fix** that keeps hover hints working after you switch
  language. Without this fix, hovering a translated control would show
  no tooltip at all (because Forge's stock tooltip system indexes by
  the English label and the visible text is no longer English).

The extension is **almost entirely frontend** — ten JSON files, four
JavaScript files, one CSS file — plus one small Python startup script
that adjusts the host's Localization setting in memory (hides it from
the Settings page while pinned, labels the choices, pins it to the top bar). It does
**not** modify Forge's source files. After removal two settings stay
behind in `config.json`: the saved language and the `localization`
entry in the Quicksettings list — see [Uninstall](#uninstall).

> [!Tip]
> The translations were produced with machine assistance against the
> live UI context, then sanity-checked by the author. **They are a
> starting point.** Native-speaker improvements via Pull Request are
> very welcome — see the [Contributing](#contributing-translations)
> section.

---

## What you get

| Locale | File | Flag | Status |
|---|---|:---:|---|
| English (source) | _no file — falls through to source strings_ | 🇬🇧 | always available |
| Italiano | `localizations/it_IT.json` | 🇮🇹 | full seed translation |
| Español | `localizations/es_ES.json` | 🇪🇸 | full seed translation |
| Français | `localizations/fr_FR.json` | 🇫🇷 | full seed translation |
| Deutsch | `localizations/de_DE.json` | 🇩🇪 | full seed translation |
| 简体中文 | `localizations/zh_CN.json` | 🇨🇳 | full seed translation |
| 日本語 | `localizations/ja_JP.json` | 🇯🇵 | full seed translation |
| Português (BR) | `localizations/pt_BR.json` | 🇧🇷 | full seed translation |
| Русский | `localizations/ru_RU.json` | 🇷🇺 | full seed translation |
| 한국어 | `localizations/ko_KR.json` | 🇰🇷 | full seed translation |
| Polski | `localizations/pl_PL.json` | 🇵🇱 | full seed translation |

Each non-English JSON is approximately 348–496 KB and contains every
English UI string that Forge's localization system can match against,
mapped to its translation in that locale — the Forge Neo and
AUTOMATIC1111 core UI (2368 keys), ADetailer Ultimate (541 keys),
Metadata Removal + Image Browser (173 keys) and six community
extensions (618 keys); extension keys are used only
if that extension is installed and are harmless otherwise. The core UI
keys cover both hosts end to end, Gradio's own texts and the built-in
extensions included, down to the hover tooltips that the hosts draw inside
larger HTML blocks (the Forge canvas toolbar, the buttons on Extra
Networks cards, the image viewer, the VRAM usage popup, the Extensions
table checkboxes), which the extension's own script translates.

---

## Install

### Method 1 — Extensions tab (recommended)

1. Launch Forge Neo normally.
2. In the top tab bar, click **Extensions**.
3. Open the **Install from URL** sub-tab.
4. In the **GitHub Repository URL** field (on AUTOMATIC1111: **URL for
   extension's git repository**), paste:
   ```
   https://github.com/xXIlRizzoXx/sd-webui-language-diffusion
   ```
5. Leave the other two fields empty.
6. Click **Install**.
7. Switch to the **Installed** sub-tab.
8. Click **Apply and Restart UI** (on AUTOMATIC1111: **Apply and restart UI**).
   If the button reads **Apply and Quit** (on AUTOMATIC1111: **Apply and
   quit**), it closes the WebUI instead: click it, then start the WebUI
   again yourself.

When the WebUI comes back, the extension is loaded. Continue with
[First-time setup](#first-time-setup).

### Method 2 — Manual git clone

If you prefer the command line:

```bash
cd "<your-forge-folder>"
git clone https://github.com/xXIlRizzoXx/sd-webui-language-diffusion extensions/sd-webui-language-diffusion
```

Then restart Forge.

### Method 3 — Download ZIP

For people without git:

1. Open the [repository](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion).
2. Click the green **Code** button → **Download ZIP**.
3. Extract the ZIP.
4. Rename the resulting `sd-webui-language-diffusion-main` folder to
   `sd-webui-language-diffusion`.
5. Drop it inside the `extensions/` folder of your Forge installation.
6. Restart Forge.

### AUTOMATIC1111 notes

Language Diffusion also runs on **AUTOMATIC1111 1.10.1** (Gradio 3.41).
Install it with any of the methods above, in the `extensions/` folder
of your AUTOMATIC1111 installation, then restart the WebUI. The picker
is pinned to the top bar and the page reloads by itself after a pick,
as on Forge Neo. Differences:

- Gradio 3 dropdowns cannot show a name different from the saved
  value, so the saved values stay the locale codes (`it_IT`, `es_ES`,
  ...; `None` for English). The picker script draws the native names
  and flags in the open list and in the closed picker. While the
  picker has the focus (as soon as you click it, because the list
  opens on focus) the box shows the saved code instead of the name.
  Typing filters the list by code only (`de`, `ja`; `ne` for
  English), not by language name, and the typed text is added to the
  code already in the box, so clear the box first. The simplest way
  to pick is to click an entry, or to use the arrow keys and Enter.
- English is the 🇬🇧 entry: its saved value is `None`, and it is shown
  as *English* in your current language (e.g. *Inglese* in Italian).
- The AUTOMATIC1111 core UI and ADetailer Ultimate are translated; the
  AUTOMATIC1111 spellings of shared labels (e.g. "Sampling method",
  "Batch count") have their own keys.

---

## First-time setup

After installing, the ten languages are now **registered** with Forge.
On first launch, the extension also auto-pins the language picker to
the **right side of the top bar of the WebUI**. To pick a language:

1. Look at the top bar of the WebUI. You will see a dropdown labelled
   **Language** on the far right, with a flag chip inside. In a
   narrow window recent Forge Neo versions show only the flag while it
   is closed; when there is no room for that either, it moves to the
   line below.
2. Click it. You will see all the options, each with its national
   flag and the language's name in its own language (autoglottonyms):
   - 🇬🇧 English  *(source, no JSON loaded — internal value: "None")*
   - 🇮🇹 Italiano
   - 🇪🇸 Español
   - 🇫🇷 Français
   - 🇩🇪 Deutsch
   - 🇨🇳 简体中文
   - 🇯🇵 日本語
   - 🇧🇷 Português
   - 🇷🇺 Русский
   - 🇰🇷 한국어
   - 🇵🇱 Polski

   *The dropdown's "Language" field label and the "English" option
   auto-translate to your active locale (Lingua / Idioma / Langue /
   Sprache / 语言 / 言語 / Idioma / Язык / 언어 / Język, and Inglese /
   Inglés / Anglais / Englisch / 英语 / 英語 / Inglês / Английский /
   영어 / Angielski). The other autoglottonyms keep their native form
   by convention.*
3. Pick the locale you want.

The UI **auto-reloads** — no need to click anything else. About a
second after the pick a "Reloading..." screen appears, and the page
comes back in the new language a few seconds later.

> [!Note]
> Forge's stock quicksettings handlers only save the new value to
> `config.json`; they do not trigger a page reload. For most settings
> that's fine, but `localization` needs a reload to swap the
> translation file. A small JS poller in this extension checks the
> dropdown value every 200 ms and, once a new language is picked and
> the box has lost focus, calls `restart_reload()` ~700 ms later — long
> enough for Forge to persist the change.

> [!Note]
> Language Diffusion deliberately keeps the Language picker out
> of the Settings page sidebar while it is pinned to the top bar —
> the top-bar dropdown is the single point of control for the entire
> extension. Less clutter, faster access.

The UI reloads. Once it comes back, every label, dropdown choice,
setting description, and tooltip is translated. There is no
**Apply settings** or **Reload UI** step: the pick is saved and the page
reloads by itself.

---

## Daily use

Once you have picked a language, that's it — every time you launch
Forge, the UI comes up in that language automatically.

To switch language later, repeat the [First-time setup](#first-time-setup)
steps and pick a different locale.

To **switch back to English**, pick **English** in the **Language**
picker (it is shown in your current language, e.g. *Inglese* in
Italian); the page reloads automatically, on AUTOMATIC1111 too (see
[AUTOMATIC1111 notes](#automatic1111-notes)).

---

## The language picker in the top bar

**Default behaviour** — on first install, the extension automatically
pins the Language dropdown to the **quicksettings** at the top
of the WebUI (with **UI Preset** / **Checkpoint** / **VAE**), so the
language is always one click away. No manual setup required.

### How the auto-pin works

The first time Forge launches with the extension installed,
`scripts/language_diffusion_setup.py` appends `localization` to your
`Settings → User Interface → Quicksettings list` and saves the
configuration. It then writes a `.first-run-pinned` marker file inside
the extension folder so it does not auto-pin again on later launches,
unless `config.json` is reset (see below).

This means:

- **First install** → pin appears in the top bar.
- **You remove the pin** later via *Settings → User Interface →
  Quicksettings list* → it stays removed. The extension does not
  fight you.
- **You uninstall and reinstall** → the marker is gone with the folder,
  so the pin is added again on next launch.
- **The extension folder is read-only** → the marker cannot be written,
  and `"language_diffusion_pinned": true` is saved in `config.json`
  instead. It survives a reinstall. Wherever this page says to delete
  `.first-run-pinned`, change that `true` to `false` instead, with the
  WebUI closed.
- **`config.json` is reset** (some Forge Neo updates ask you to delete
  it) → the pin is added again on next launch, even if you had removed
  it: that choice was saved in the same file, so remove the pin again if
  you do not want it. The saved language is lost too: pick it again.
  v2.3.0 and older did not add the pin again; if you have saved the
  settings without it since then, add it back by hand as explained below.

If you want to **force the auto-pin to run again** without uninstalling,
delete `.first-run-pinned` inside the extension folder and restart Forge.

A quicksettings value stored as text in a hand-edited `config.json`
(for example `sd_model_checkpoint, sd_vae`) is converted to a list on
every launch, because the WebUI only shows a list in the top bar. Your
entries are kept.

### How to remove the pin manually

1. Go to **Settings → User Interface**.
2. Find the **Quicksettings list** field.
3. Remove the `localization` entry (click the × on its chip).
4. **Apply settings** → **Reload UI**.

> [!Warning]
> While pinned, the top-bar dropdown is the **only language picker**.
> Once the pin is gone, the **Language** setting is back on the Settings
> page (*Settings → User Interface*): there a pick is saved with
> **Apply settings** and shown after **Reload UI**, with no automatic
> reload. The same happens when the pin cannot be added, for example
> with `--freeze-specific-settings quicksettings_list`. To get the top-bar
> picker back, add `localization` to the **Quicksettings list** again
> (same field, then **Apply settings** → **Reload UI**), or delete
> `.first-run-pinned` inside the extension folder and restart the WebUI
> so the extension pins it again.

> [!Tip]
> The extension decorates the Language dropdown in the quicksettings
> row with flags. The decoration is automatic and uses zero extra
> configuration.

---

## What gets translated and what doesn't

### Translated

- **Tab names**: Settings, Extensions, sub-tabs (Generation, Resize, ...).
  txt2img, img2img, Extras, PNG Info and Checkpoint Merger keep their
  English names in every locale.
- **All visible labels**: input fields, sliders, dropdowns, radio
  buttons, checkboxes, accordions.
- **Dropdown choice values**: e.g. "Just resize" / "Crop and resize" /
  "Resize and fill" / "Just resize (latent upscale)", in the open list
  and in the closed box (while you click or type in the box it shows the
  English choice, see [Known limitations](#known-limitations)).
- **Settings page**: section names, every setting label, every setting
  description and info text.
- **Buttons**: Generate, Interrupt, Skip, Save, Send to img2img / inpaint
  / extras, Refresh, etc.
- **Tooltips**: the small hover hints next to most controls. These are
  re-bound by the extension after Forge replaces the visible label, so
  hover still works in your chosen language, including the tooltips of
  the canvas toolbar, Extra Networks buttons and image viewer.
- **Error and status messages** rendered in the UI (where the source is
  a static string, not a Python format-string).

### Translated extensions

Beyond Forge's core UI, Language Diffusion ships **complete dictionaries
for specific extensions**. Install the extension *and* Language Diffusion
and its panel translates in place, in all 10 languages — no setup. The
extensions themselves are never modified: every translation lives here,
so installing or removing an extension can't affect it, and the
extension stays English if Language Diffusion isn't installed.

⭐ = first-party (same author as Language Diffusion). 🤝 = community extension.

| Extension | Strings | Languages | Status |
|-----------|:-------:|:---------:|--------|
| 🌐 [Forge — Neo](https://github.com/Haoming02/sd-webui-forge-classic) + AUTOMATIC1111 1.10 **(core UI)** | 2368 | 10 | base coverage |
| ⭐ [**ADetailer Ultimate**](https://github.com/xXIlRizzoXx/adetailer-ultimate) v26.2.0+plus.11.1 | 541 | **10 / 10** | ✅ verified |
| ⭐ [**Metadata Removal**](https://github.com/xXIlRizzoXx/sd-forge-metadata-removal) v1.1.0 | 50 | **10 / 10** | ✅ verified |
| 📁 [**Image Browser**](https://github.com/AlUlkesh/stable-diffusion-webui-images-browser) commit 4aff849 (no tagged releases) | 127 | **10 / 10** | ✅ verified |
| 🤝 [**Agent Scheduler**](https://github.com/LeonWGal/agent-scheduler-neo) (Forge Neo fork) commit f14b0b8 | 55 | **10 / 10** | ✅ verified |
| 🤝 [**Booru Tags Gacha**](https://github.com/LeonWGal/booru-tags-gacha) commit f4414c0 | 155 | **10 / 10** | ✅ verified |
| 🤝 [**Anima Ref Adapter**](https://github.com/LeonWGal/anima-ref-adapter-neo) commit 4ae0bce | 86 | **10 / 10** | ✅ verified |
| 🤝 [**TIPO / DanTagGen**](https://github.com/KohakuBlueleaf/z-tipo-extension) commit 549a433 | 52 | **10 / 10** | ✅ verified |
| 🤝 [**Civitai Helper**](https://github.com/zixaphir/Stable-Diffusion-Webui-Civitai-Helper) commit 93ca8af | 125 | **10 / 10** | ✅ verified |
| 🤝 [**Tag Autocomplete**](https://github.com/DominikDoom/a1111-sd-webui-tagcomplete) commit 42ad4a3 (settings and suggestion popup; also the copy bundled in Lobe Theme Neo) | 145 | **10 / 10** | ✅ verified |

**Languages** (all 10 covered for every extension above):
🇮🇹 Italiano · 🇪🇸 Español · 🇫🇷 Français · 🇩🇪 Deutsch · 🇨🇳 简体中文 ·
🇯🇵 日本語 · 🇧🇷 Português · 🇷🇺 Русский · 🇰🇷 한국어 · 🇵🇱 Polski

- The version next to each extension is the one its strings were
  checked against. Only stable releases are covered: strings that exist
  only in a beta of an extension ship in a separate beta pre-release of
  Language Diffusion. See [Releases](#releases) for what each published
  release covers.
- 🤝 = community extension. The dictionaries of the first five were
  contributed by [LeonWGal](https://github.com/LeonWGal)
  ([PR #1](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/pull/1)),
  then checked against each extension's source and reviewed in all 10
  languages; Civitai Helper was then completed and Tag Autocomplete added
  the same way. In the *Strings* column a text is counted under the
  extension that shows it (Agent Scheduler only reads some of TIPO's
  labels, so they count under TIPO); a text shared by several of these
  extensions is counted once, under the first of them in the table, so the
  six rows add up to the community keys. One-word texts that the WebUI or
  another extension also shows with another meaning stay English on
  purpose, since a key translates its text anywhere on the page: *full* /
  *partial*, *Key*, *Shuffle*, *Advanced*, *Auto* and *Restart*. The
  paging words *Page* / *of* / *to* of Agent Scheduler's task grid stay
  English too; its empty-list message and page size label are translated.
  Agent Scheduler's pop-up notifications are drawn outside the Gradio page,
  where no dictionary can reach them, and stay English too. The choices of
  Agent Scheduler's checkpoint menu (*Current Checkpoint*, *Runtime
  Checkpoint*, hidden by default) and the label of TIPO's *Tag Prompt* box
  stay English as well: Agent Scheduler reads the choices back as text
  when it queues a task, and Tag Autocomplete finds that box by its
  English label to offer tag completion there. The browser's own
  confirmation and input dialogs of Civitai Helper (remove or rename a
  model, download a new version) and Agent Scheduler (clear the queue or
  the history, queue with a task name) are drawn by the browser outside
  the page, where no dictionary can reach them, and stay English too.
- **10 / 10** = every translatable string of that extension is translated
  in all 10 languages (the exceptions are listed in these notes).
- **verified** = every string was checked against the extension's
  source and cross-checked for consistency across the locales. Like the
  rest of the dictionaries, the translations are machine-assisted and
  open to native-speaker refinement.
- A handful of transient, count-interpolated status messages (e.g.
  `✅ 3 cleaned, 0 errors`) and a few internal/technical tokens stay in
  English by design.
- Image Browser: the tab names inside the *List of active tabs* setting
  stay English in the translated text too, because the extension reads
  them back in English from that box. The messages it writes into text
  boxes (e.g. `Rebuild finished`) are values, which no dictionary reaches.
- ADetailer Ultimate: the opt-in **ADetailer Guide** tab is English-only
  reference documentation by that extension's design. The tab-count pill
  in the panel header (`1x Tab`, `2x Tabs` and its tooltip) and the
  confirmation dialog of *Reset ADetailer settings* are built in
  ADetailer's own code and stay English too, as does the preset preview
  summary shown under *Saved presets* (Preview, Detector, Classes,
  Prompt, Negative ...): ADetailer builds it as Markdown, with bold
  labels mixed with the preset's own values, so it is left in English
  rather than translated piece by piece (fragment keys).
- ADetailer Ultimate v26.2.0+plus.9: the hover text of every option and
  button (the 🔄 refresh button next to the detector menu included), the
  Paste swap and paste-into-every-tab controls and their statuses, the
  plus.9 settings (*Save inpaint masks*, *Show detection previews in the
  results gallery*, *Hide detection boxes from the live preview*, *More
  sort orders*, *Max inpaint size*, the upscaler of the inpaint area …),
  the *Show labels* switch of the detection preview, the *[ADetailer]
  Enable* X/Y/Z axis and the per-tab X/Y/Z axes up to the 15th tab are
  translated. The detection preview status line with its count (`✅ 3
  detection(s). Click the boxes ...`) and the warnings that name a pasted
  detector that is not installed stay in English, like the other
  interpolated status messages. The fixed status lines of the panel are
  translated (`⚠️ Pick a preset first.`, `🆕 Tab reset to defaults.`,
  `ℹ️ No detections.` ...); one with a note added at its end stays in
  English as a whole.
- ADetailer Ultimate v26.2.0+plus.10: the *Guide: several subjects, one
  LoRA each* panel with its subject rows, choices, hints and fixed
  warnings, the *Masked content* option of each tab with its hint and
  *[ADetailer] Masked content 1st* X/Y/Z axis, the classes box for
  YOLO-World and YOLOE, the *1 megapixel* inpaint size and the three new
  settings about the prompt saved in the image, the transparency of the
  picture and the hires checkpoint are translated, on top of every
  v26.2.0+plus.9 string; the plus.9 spellings of the texts plus.10
  rewrote stay for whoever still runs plus.9. The warnings about a LoRA
  the WebUI did not apply name the tab and the LoRA and stay in English,
  like the other status lines built on the spot. The guide's *Auto*
  choice, the example words of its subject rows (typed into the prompt) and
  the guide status lines built on the spot stay in English. The *None* of
  its LoRA menus is only drawn translated: the value stays `None`, so the
  translation cannot end up as a LoRA name.
- ADetailer Ultimate v26.2.0+plus.11, fixes only: the two new messages
  about a preset file that cannot be read are translated.
- ADetailer Ultimate v26.2.0+plus.11.1, fixes only: the messages about a
  preset file that cannot be read are translated for importing, saving,
  deleting and renaming too.

### Not translated (kept in English on purpose)

Stable Diffusion has a **shared international vocabulary** that the
community uses in English across every language. Translating these
terms creates friction with tutorials, model cards, civitai pages, and
forum discussion. Language Diffusion keeps them in English in every
locale:

> CFG · VAE · LoRA · LyCORIS · UNet · CLIP · SDXL · SD1 · SD2 ·
> ControlNet · IP-Adapter · Hires · txt2img · img2img · inpaint ·
> Sampler · Scheduler · Seed · sigma · eta · Karras ·
> Euler · DPM++ · DDIM · UniPC · LCM · Restart · infotext · latent ·
> MaHiRo · RescaleCFG · Spectrum · Token Merging · Attention ·
> Flux · Wan · Lumina · Klein · Qwen-Image · Ernie-Image ·
> Z-Image · Anima · Chroma · Mugen · Nunchaku · SVDQ ·
> fp4mixed · fp8mixed · mxfp8 · nvfp4 · fp16 · bf16 · fp32 ·
> ckpt · safetensors · ENSD · ONNX · Spandrel · COCO · TAESD ·
> SageAttention · FlashAttention · xformers · Triton

*Emphasis* (translated in most locales), *Epsilon Scaling* (translated
in every locale, around the word Epsilon) and *Steps* (translated in
Japanese and Chinese, partly in Korean, Polish and Russian) follow
each locale's own usage instead.

The names of the img2img tabs *Sketch*, *Inpaint* and *Inpaint sketch*
must stay exactly as in English: AUTOMATIC1111 reads them back from the
page, and a translated name breaks its preview of the new proportions.
The button *inpaint sketch* names that tab, so it stays the same too.

### Also untouched

- **Filenames, model names, paths.**
- **Prompt content** you type — the extension only translates the UI
  shell, never your prompts or generations.
- **Logs and console output.**
- **PNG infotext / metadata** — generation metadata stays in the same
  format regardless of selected language, so images stay compatible
  with civitai, A1111, ComfyUI, and other tools.
- **Third-party extensions _not_ in the *Translated extensions* table
  above**: each ships its own UI strings; Language Diffusion covers
  Forge core, Forge's built-in extensions, and the extensions listed in
  that table. Any other extension stays in its own language; its
  developers can ship translation JSONs that compose cleanly with these.

---

## How it works internally

Language Diffusion piggybacks on Forge's existing localization stack —
it does not invent a new system. The flow is:

1. **At extension import**: Forge loads
   `scripts/language_diffusion_setup.py`, which immediately:
   - Reassigns the `section` of the existing `localization` setting
     in `shared.opts.data_labels` to `(None, "Language Diffusion")`.
     Forge's `modules/ui_settings.py` skips any setting whose
     `section[0]` is `None` — so the entry never appears in the
     Settings page. Done only while `localization` is in the
     quicksettings list (checked after the first-run pin below);
     otherwise the setting keeps its normal Settings section, so the
     language can always be changed. Also skipped when the WebUI is started with
     `--freeze-settings-in-sections` naming the setting's section
     (`ui`): the freeze keeps applying, and the setting stays in its
     normal Settings section.
   - Patches `component_args` so the dropdown choices render
     `"None"` as the tuple `("English", "None")` — visible label
     "English" (auto-translated), persisted value still "None".
     Gradio 4+ only: Gradio 3 (AUTOMATIC1111 1.10) has no
     (label, value) choices, so there the raw codes are kept and the
     picker script shows the names over them.
   - On first launch, or after a `config.json` reset, appends
     `localization` to `shared.opts.quicksettings_list` so the
     dropdown is rendered on the right side of the top bar.

2. **At startup**: Forge calls `modules.localization.list_localizations()`,
   which scans these folders for `*.json` files:
   - `localizations/`
   - `extensions-builtin/*/localizations/`
   - `extensions/*/localizations/` *← where this extension's ten files live*

   Each JSON file is registered under its filename stem (`it_IT`,
   `es_ES`, ...) and added to the **Localization** dropdown options.

3. **When you pick a language and reload**: Forge serializes the
   selected JSON into a global JavaScript object,
   `window.localization = {english_string: translated_string, ...}`,
   and injects it into the page.

4. **DOM translation pass**: Forge's stock script
   `javascript/localization.js` walks the entire DOM tree and replaces
   any text node whose value matches a key in `window.localization`
   with the corresponding translated value. This happens once on page
   load, then again whenever the DOM changes (it uses a
   `MutationObserver`).

5. **Flag decoration**: this extension's
   `javascript/forge_language_flags.js` runs on page load. It finds
   the **Localization** dropdown (by its element id
   `setting_localization`), then:

   - When the dropdown is opened, it prepends an SVG `<img>` to each
     option `<li>` whose visible text matches one of the
     supported labels (`English` and the autoglottonyms `Italiano`,
     `Español`, ... `Polski`, plus the translated forms of `English`).
     On Gradio 3 (AUTOMATIC1111 1.10), where the options are the raw
     values, it matches each option's `data-value` against `None`,
     `it_IT`, `es_ES`, `fr_FR`, `de_DE`, `zh_CN`, `ja_JP`, `pt_BR`,
     `ru_RU`, `ko_KR` and `pl_PL` instead, and replaces the option
     text with the native name (`data-value` is left as it is).
   - It pins a static flag indicator inside the closed dropdown
     showing the flag of the currently-selected locale (on Gradio 3
     also its native name, drawn over the raw code).

   The option decoration is driven by click, focus, input, and keydown
   events on the dropdown, and a lightweight value poller (every 200 ms)
   also decorates any open list the events missed (for example a list
   reopened with Escape and then an arrow key), updates the indicator
   and triggers the reload after a pick — there
   is **no** document-wide observer, so tab switches in the UI stay
   smooth.

6. **Tooltip fix**: Forge's `javascript/hints.js` builds a `titles`
   dictionary at startup, keyed by the **English** label of each
   tooltip-bearing control. About 1 s after an element is added or
   changed (a debounced DOM observer), it looks up
   `titles[element.textContent]` and, on a hit, sets the element's
   `title` to the tooltip string.

   The problem: `localization.js` has already replaced
   `element.textContent` with the translated label by then, so
   `titles[element.textContent]` is a miss → no tooltip is set.

   This extension's `javascript/hints_i18n_patch.js` runs **after**
   `hints.js` (the WebUI loads its core `javascript/` files before any
   extension's scripts). It iterates the original
   English keys of `titles` and adds the translated label as an
   **alias** pointing at the same English tooltip text. So:

   ```
   titles["Sampling Method"]      = "<english tooltip>"   (original, kept)
   titles["Metodo di Sampling"]   = "<english tooltip>"   (added by us)
   ```

   `titles[element.textContent]` now resolves even on translated
   labels, and `hints.js` translates the tooltip text itself through
   `localization[titles[...]]`.

7. **Nested tooltips**: `localization.js` translates the `title` only of
   the node a DOM change adds, then walks the text nodes under it. HTML
   that the hosts insert as one block (the Forge canvas toolbar, the
   Extra Networks buttons, the image viewer, the VRAM usage line, the
   Extensions table) kept the tooltips of its inner elements in English.
   `hints_i18n_patch.js` adds an `onUiUpdate` callback (the WebUI's own
   hook) that translates the `title` of every element **below** each
   added node, when it is exactly a key of `window.localization`; the
   added node itself stays `localization.js`'s job. One pass at page load
   also covers the image viewer, which sits outside the Gradio app. The
   Extra Networks sort button swaps its tooltip later on the same element
   (`Sort ascending` / `Sort descending`): a `MutationObserver` on the
   `title` attribute only translates such changes the same way.
   Forge also draws a Settings help line as `<span class="info">(…)</span>`,
   and some have a bold word or a link inside (`(pin to <b>Quicksettings</b>
   is recommended if changed often)`): the markup splits the sentence into
   several text nodes, so `localization.js` cannot match it. The same file
   matches such a block on its whole text and writes the translation, bold
   and links included. Both hosts' `localization.js` also skip every text
   with an emoji in it (`🎲 Set [gacha]`, `What directory the [📂] button
   opens`): the same file translates those texts when they are exactly a
   key, so they do not depend on another extension. A text that Gradio
   rewrites on the node already there (a button whose value the server
   changes, such as Booru Tags Gacha's `Check sites` / `Checking…`) adds no
   node, so `localization.js` never sees it: the same file watches such
   text changes and translates the new text when it is exactly a key.
   Text in an editable area (the code editor of AUTOMATIC1111's `Custom
   code` script) is what the user types: the same file keeps
   `localization.js` from translating it.

That's the entire system: the dictionaries and scripts above, plus the
startup script described under
[`scripts/language_diffusion_setup.py`](#scriptslanguage_diffusion_setuppy),
which adjusts the Localization setting in memory at launch. No core
files are modified.

---

## File-by-file reference

```
sd-webui-language-diffusion/
├── README.md                              ← this file
├── install.py                             ← comment only (no deps)
├── .gitignore
├── style.css                              ← scoped flag/dropdown layout
├── scripts/
│   └── language_diffusion_setup.py        ← hides the setting, pins the top-bar picker
├── javascript/
│   ├── adetailer_ordinal_i18n.js          ← ADetailer tabs 2..N, A1111 dropdown values
│   ├── closed_dropdown_i18n.js            ← translated choice of a closed dropdown
│   ├── forge_language_flags.js            ← flag decorator for the dropdown
│   └── hints_i18n_patch.js                ← tooltip alias bridge, nested tooltips
└── localizations/
    ├── it_IT.json    ← Italiano                  ~383 KB
    ├── es_ES.json    ← Español                   ~388 KB
    ├── fr_FR.json    ← Français                  ~395 KB
    ├── de_DE.json    ← Deutsch                   ~384 KB
    ├── zh_CN.json    ← Simplified Chinese        ~348 KB
    ├── ja_JP.json    ← 日本語                     ~410 KB
    ├── pt_BR.json    ← Português (Brasil)        ~382 KB
    ├── ru_RU.json    ← Русский                   ~496 KB
    ├── ko_KR.json    ← 한국어                     ~387 KB
    └── pl_PL.json    ← Polski                    ~376 KB
```

### `install.py`

Comment-only, optional file. Forge and A1111 run an extension's
`install.py` at launch to install its dependencies, and list every
folder under `extensions/` in the Extensions tab with or without it.
This extension has no third-party Python dependencies — the only
runtime Python lives in `scripts/language_diffusion_setup.py`.

### `scripts/language_diffusion_setup.py`

Runs once at Forge startup and performs three UI rearrangements plus
some startup housekeeping (items 4 and 5):

1. **Hide from Settings page.** Reassigns the OptionInfo's `section`
   to `(None, "Language Diffusion")`. Forge's
   `modules/ui_settings.py` checks
   `item.section[0] is None` and skips both the sidebar entry and
   the right-pane component when that flag is True. So, while
   pinned, the dropdown is not on the Settings page and the top bar
   is the only place to control the language.
   Applied after step 3 and only while `localization` is in the
   quicksettings list: when the pin is missing (removed by the user or
   frozen) the setting keeps its normal Settings section.
   Also skipped when the WebUI is started with
   `--freeze-settings-in-sections` naming the setting's section
   (`ui`): the freeze keeps applying, and the setting stays in its
   normal Settings section.

2. **Rename 'None' to 'English'.** Wraps the OptionInfo's
   `component_args` callable so the choices list returns
   `("English", "None")` as a (label, value) tuple in place of the
   raw string `"None"`. The visible label "English" is
   auto-translated by the bundled locale JSONs (Inglese / Inglés /
   Anglais / Englisch / 英语 / 英語), while the persisted value
   remains "None" for backwards compatibility. Skipped on Gradio 3
   (AUTOMATIC1111 1.10), which has no (label, value) choices: the raw
   codes stay as they are.

3. **First-install quicksettings auto-pin.** Checks for a
   `.first-run-pinned` marker file in the extension folder; if absent,
   or if no `quicksettings_list` is saved in `config.json` (the file was
   reset), appends `localization` to `shared.opts.quicksettings_list` and
   immediately saves the config. Creates the marker file so subsequent
   launches do not re-add the pin — letting the user remove it via
   *Settings → User Interface → Quicksettings List* if they prefer.
   If the extension folder is read-only, the same note is saved in
   `config.json` as `language_diffusion_pinned`.

4. **Locale rescan and head rebuild on language change.** Re-runs
   the host's `list_localizations()` so the choices list matches the
   JSON files on disk, and registers an `opts.onchange("localization")`
   callback that calls `ui_gradio_extensions.reload_javascript()`
   whenever the language changes. The host builds the page `<head>`
   (with `window.localization` inlined) once and caches it; without
   this callback the reload after a pick, or a manual refresh, would
   still serve the old language.

5. **Console log.** Prints a one-line banner to the WebUI console at
   startup, `[Language Diffusion] loaded — UI language: Italiano (it_IT)`
   (with the number of locales the host can see), and a
   `[Language Diffusion] UI language changed: old → new` line on every
   switch. The banner is the quickest way to check that the extension
   loaded.

Items 1-3 are pure UI reorganisation: the setting key, the saved
values, persistence and PNG infotext format are all unchanged.
Idempotent. No-op on forks where the localization setting isn't
registered.

### `style.css`

Targets:

- `#setting_localization` — Forge's stock localization dropdown
  element id. The dropdown is rendered in the quicksettings row, or on
  the Settings page when it is not pinned.
- `.forge-language-dropdown` — a marker class added by
  `forge_language_flags.js` to whatever dropdown it has bound to,
  for future-proofing if the elem_id ever changes upstream.
- `.secondary-wrap[data-ld-choice]` — the box of a closed dropdown whose
  choice has a translation; the attribute is set by
  `closed_dropdown_i18n.js`.
- The top bar that holds the picker (`#quicksettings`): on recent Forge
  Neo versions its two rows, the picker's refresh button, the other
  pinned settings and, in a narrow window, the *Checkpoint* menu.

Rules cover:

- Right-pinning the dropdown when it appears in the quicksettings row,
  and on recent Forge Neo versions laying out the two rows of the bar so
  that it stays in the first one.
- The flag indicator pinned inside the closed input.
- The floating `<ul.options>` panel layout when the dropdown is open
  (extra padding, flex-aligned items).
- Sizing of the inline SVG flag images (18×13 px, with a thin border
  for visibility on light backgrounds).
- Drawing the translated choice of a closed dropdown over the text of its
  input, which is transparent until the box gets the focus.

**Nothing in this file changes the size of any other Gradio dropdown**,
with one exception: on recent Forge Neo versions, while a narrow window
shows only the flag, the *Checkpoint* menu of the top bar gives up a few
pixels so that the picker stays in the first row.

### `javascript/forge_language_flags.js`

The flag decorator + auto-reload trigger. Self-contained IIFE
(no exports). Architecture:

1. `LABEL_TO_CODE` — maps every label the dropdown displays on
   Gradio 4 (autoglottonyms like `Italiano` plus the translated forms
   of `English`) to a short flag key (`it`, `es`, ...). Raw locale
   codes are deliberately left out: Gradio shows them briefly while
   mounting the dropdown, and the reload poller treats them as
   transient, so that transition never counts as a user pick.
   `RAW_CODE_TO_FLAG` maps the raw codes (`None`, `it_IT`, ...) and
   is used only on Gradio 3 (AUTOMATIC1111 1.10), whose dropdown
   input has no `role` attribute and shows the raw codes;
   `RAW_CODE_TO_NAME` gives the native names drawn over them there,
   also set as the entries' tooltip so AUTOMATIC1111's `hints.js`
   does not show its `None` hint ("Do not do anything special") on
   English.
2. `FLAG_SVG` — for each flag key, an inline SVG data URI of that
   national flag at roughly 3:2 aspect ratio.
3. `decorateOption(li)` — prepends a flag `<img>` to a single option
   `<li>` inside the open dropdown, and swaps it when Gradio reuses the
   `<li>` for another language while the list is filtered by typing.
4. `decorateOpenList(dropdown)` — finds the open `<ul.options>` panel,
   which Gradio renders inside the dropdown (in its `div.wrap`), and
   runs `decorateOption` on each `<li>`. The input's `aria-controls` is
   used only when it names an element inside the picker; Gradio 4's
   `dropdown-options` never does, so the `ul.options` lookup is the one
   actually used.
5. `updateInputIndicator(dropdown)` — pins a flag chip inside the
   `.wrap` row of the closed input, matching the currently-selected
   value.
6. `triggerReload()` — calls Forge's global `restart_reload()` when
   available, otherwise `location.reload()`.
7. `bindDropdown(dropdown)` — attaches click/focus/input/keydown
   listeners to the dropdown, so the option list gets decorated every
   time the user opens it; the 200 ms poller also decorates an open
   list of this dropdown that no event announced. Also polls the input value every 200 ms and fires
   `triggerReload()` 700 ms after the user picks another language: a
   new value that is still there once the input has lost the focus
   (text typed to filter the list does not count; Gradio blurs the
   input after a pick). When the saved language is not in the list
   (e.g. the locale of a language pack that was removed), Gradio 4
   shows an empty box; a click or Enter on an option still counts as a
   pick there. This is the
   missing link in Forge's quicksettings flow: `run_settings_single()`
   persists the new value to `config.json` but does not reload the
   page, so without this hook the user has to manually click "Reload
   UI" to actually see the new translation. No reload for the
   instance on the Settings page (setting not pinned), where the pick
   is saved only by **Apply settings**. Idempotent (the
   `data-forge-flag-bound` attribute guards re-binding).
8. `findDropdowns()` — locates all instances of the localization
   dropdown on the page by the exact element id `setting_localization`:
   a setting of another extension with "localization" in its name is not
   a language picker.
9. `arm()` — bootstrap. On page load, polls for the dropdown to mount
   (every 100 ms, up to 80 attempts = 8 seconds). Once found, binds
   and stops polling.

There is no `MutationObserver` on `document.body` or any global node.
Tab switches in Forge generate a lot of DOM churn — observing it
globally was tried in early prototypes and caused visible flicker.

### `javascript/adetailer_ordinal_i18n.js`

ADetailer builds the labels of its second and later tabs as
`<label> 2nd`, `<label> 3rd`, ... (and the prompt placeholders as
`ADetailer prompt 2nd` plus the usual second line), which are never exact
dictionary keys. Inside the ADetailer panels only, this script looks up
the text without the ordinal and, when that is a key, writes the
translation followed by the translated ordinal (from the `2nd`, `3rd`,
... keys; later tabs reuse the `2nd` translation with their own number).
It also translates placeholders that ADetailer sets later with
`gr.update()` (the YOLO-World classes box), which the WebUI never sees:
a DOM `MutationObserver` on the `placeholder` attribute, inside the
ADetailer panels, writes the translation when the new text is a key.
On AUTOMATIC1111 (Gradio 3) it also translates the value shown in a
closed ADetailer dropdown (`(none)`, `None`, `Use same checkpoint`, ...),
in the panels and in Settings > ADetailer, when it is exactly a key and the box is not being typed into: at load,
when a panel mounts, and one frame after Gradio's `change` or `blur` DOM
event. If you type in such a box and go back to the text it showed, the
script puts the English choice back before Gradio reads the box, so the
choice is kept. On Forge Neo ADetailer does this itself.
It uses the WebUI's `onUiUpdate`/`onUiLoaded` hooks and DOM listeners,
adds no Gradio event listener, and does nothing when no language is
selected.

### `javascript/closed_dropdown_i18n.js`

Shows the choice of a closed dropdown translated, on both Gradio
versions. The box is an `<input>` whose value is the English choice, and
that value is never changed. When it is exactly a key, the script writes
the translation in the `data-ld-choice` attribute of the box, and
`style.css` draws it with a pseudo-element while the box is not focused.
Gradio writes the value without firing any event, so each dropdown input
gets its own `value` property, which calls the browser's one and then
updates the attribute; `input`, `change` and `focusout` DOM events cover
what the user types. The language picker is left alone, and so are the
menus of names given by the user (checkpoints, styles, ...).
It adds no Gradio event listener and does nothing when no language is
selected.

### `javascript/hints_i18n_patch.js`

The tooltip alias bridge. Architecture:

1. Polls every 100 ms (up to 10 seconds) for two globals to be ready:
   - `titles` — the dict declared at top scope in `hints.js`.
   - `window.localization` — the global containing the parsed
     contents of the active locale JSON.
2. Once both are ready, snapshots the **original** English keys of
   `titles` so the loop never iterates over keys it has just added.
3. For each English key, looks up `window.localization[englishLabel]`.
   If the locale has a translation for that label, adds
   `titles[translatedLabel] = titles[englishLabel]`.
4. Logs to the console: `[forge i18n] augmented hints.js titles with N
   localized label aliases`.

The script is idempotent and re-entrant. If Forge ever repopulates
`window.localization` without a full page reload (e.g. via a future
hot-swap feature), running `attempt()` again just overwrites the
aliases with the same values — no double-injection, no leaks.

The same file also translates tooltips nested in inserted HTML (step 7
of [How it works internally](#how-it-works-internally)):

1. An `onUiUpdate` callback looks at every element **below** each node
   the WebUI reports as added (`querySelectorAll("[title]")`); a page
   load pass does the same for the whole document, image viewer included.
2. A `title` is replaced only when its current value is exactly a key of
   `window.localization`, the translation differs and is not itself
   another key, and the value is not the one the script last wrote on that
   element. A second pass, or the change caused by its own write, finds
   nothing to do: no double translation, no loop.
3. A `MutationObserver` on `gradioApp()`, limited to the `title`
   attribute, handles tooltips the page changes later on the same element
   (the Extra Networks sort direction button).

A third part translates help lines split by inline markup. A key whose
markup is only inline formatting (`b`, `strong`, `i`, `em`, `a`, `ins`,
`code`, `u`, `abbr`, `span`, `br`, or a whole `<p>` block) is matched on its text without
the tags against the whole text of the element that holds the bold word or
link; when they are the same, that element gets the translation, markup
included. A bold word that `localization.js` already translated on its own
is matched too. The tooltip of a `<span>` in the block stays the page's own
(ImageStitch lists the edit models of the installed Forge there). It writes
only when the text is such a key and the result differs from what it last
wrote on that element, so a second pass changes nothing. Settings help lines
are keyed as drawn: `(…)`, with the markup.

A fourth part translates texts with an emoji in them, which both hosts'
`localization.js` skip on purpose (its `re_emoji` test): Booru Tags Gacha's
buttons such as `🎲 Set [gacha]`, and Settings labels such as `What
directory the [📂] button opens`. A text node that holds an emoji and whose
trimmed text is exactly a key gets its translation, under the host's other
rules (never in a script, style or text box, nor in the menus the host leaves
alone). It writes only when the translation differs and is not itself a key,
so a second pass, or another extension that does the same (ADetailer
Ultimate), finds nothing left to do. The same part also watches, with a
`MutationObserver` on `gradioApp()` limited to text changes, the texts
Gradio rewrites in place (a button whose value the server changes, such
as Booru Tags Gacha's `Check sites` / `Checking…`): the new text gets its
translation under the same rules, and a text that is already a translation,
or already shows it (`Model:` translated as the same word plus a space), is
left alone, so its own writes and `localization.js`'s never loop.

No text is translated in an editable area (`contenteditable`), such as the
code editor of AUTOMATIC1111's `Custom code` script (`--allow-code`): that
editor reads the page back, so a translated `None` or `steps` would change
the code that runs. `localization.js` has no such rule, so the fourth part
wraps its `canBeTranslated` function at script load.

`aria-label` is left alone, as `localization.js` does. It adds no Gradio
event listener and does nothing when no language is selected.

### `localizations/<lang>.json`

Standard A1111 / Forge localization format. Object with English string
keys and translated string values:

```json
{
    "Generate": "Genera",
    "Sampling method": "Metodo di Sampling",
    "Batch count": "Numero di Batch",
    "...": "..."
}
```

**Keys are the literal English UI strings as they appear in the WebUI.**
There is no abstract key system — `"Generate"` translates to `"Genera"`
because the dictionary contains exactly that pair. This makes the JSONs
human-editable and makes diffs against upstream changes trivial.

Missing keys fall through silently to the English source — half-finished
translations still produce a working UI.

---

## Contributing translations

> 📘 The full contributor guide is in [**CONTRIBUTING.md**](CONTRIBUTING.md).
> The summary below is the short version.

The translations are a **first pass**. Every locale is welcome — and
genuinely needs — native-speaker refinement. If you're reading this
in your native language and something sounds off, **your help would
mean a lot.**

### Three ways to contribute, smallest to largest

#### A. Spot a typo, awkward phrasing, or wrong term

Open an [Issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues/new)
with the locale tag in the title (e.g. `[it_IT] fix Sampling
description`) and tell me what to change. Even a one-liner like
> "In `it_IT.json` the key `\"Generate\"` should be `\"Genera\"`, not
> `\"Generare\"`."
is hugely useful.

#### B. Fix a single string yourself

1. Open the locale file you want to edit (e.g. `localizations/it_IT.json`).
2. Find the key whose translation you want to change.
3. Change only the value, never the key:
   ```diff
   - "Generate": "Generate",
   + "Generate": "Genera",
   ```
   Some help texts quote the name of a control: search the file for the
   old translation and update them too.
4. Save the file.
5. If you edited a copy kept elsewhere, copy the file over the one in
   `extensions/sd-webui-language-diffusion/localizations/` of your WebUI,
   which reads only that one. Then click **Reload UI** (no need to
   restart the process).
6. Verify your change.
7. Open a Pull Request against this repository.

#### C. Adopt a locale

If you'd like to be the long-term native maintainer of one of the
ten locales, open an [Issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues/new)
titled `[locale_code] adoption` (e.g. `[de_DE] adoption`) and I'll
add you as a co-maintainer for that file. You then get review credit
on any future PR touching that locale.

### Translation guidelines

When you contribute, please follow these rules so the experience
stays consistent across locales:

- **Keep technical SD vocabulary in English.** See the
  [list above](#not-translated-kept-in-english-on-purpose). When in
  doubt: if you'd say it in English on a Discord server or civitai
  comment, keep it in English here.

- **Preserve HTML markup.** Tags like `<b>`, `<a href="…">`, `<ins>`,
  `<br>` and the text inside `class="…"` attributes must remain
  exactly as in the English source. A Settings help line is keyed as the WebUI draws it, in
  parentheses: `(pin to <b>Quicksettings</b> is recommended if changed often)`.
  Exception: the text inside `<abbr title='…'>` is a tooltip the user
  reads and must be translated, with the same words as its own key
  (`"Variational autoencoder"`, `"red/green/blue"`). The title of a
  `<span>` is not: it lists model names.

- **Preserve format specifiers.** `%s`, `%d`, `%.2f`, `{prompt}`,
  `{batch_count}`, etc. must remain unchanged and in the same position
  inside the string. Reordering them or removing them breaks the
  runtime string formatting.
  Exception: in the two AUTOMATIC1111 errors `Save {name} must be …` the
  WebUI never fills in `{name}` and shows the braces as they are. Leave
  `{name}` out of the translation and say what is saved instead (the
  interval for saving copies).

- **Preserve emoji and special characters.** Symbols like `↙️`, `📂`,
  `✨`, `⚠️`, `▶`, `⏸` must be kept where they appear.

- **Preserve the straight quotes around a quoted name.** Keep "…" (`\"`
  in the JSON) around the name of a control or an example, as in the
  English text, even if your language normally uses “…”, «…» or „…“. The
  tests look for the names between straight quotes: with others they fail
  with a message like `Lists differ: [] != ['…']` or `0 != 1`, which does
  not mention the quotes.

- **Preserve the space at the start or end of a value.** A few values
  have one that the English key does not show (`"Time taken:"`, `"and"`,
  `"- Reset zoom"`): the WebUI glues the text to its neighbour. If in
  doubt, compare with `it_IT.json`.

- **Match the upstream tone.** Forge's UI is concise and slightly
  informal — translations should be the same. Avoid verbose academic
  phrasing for plain controls.

- **Be consistent with terminology** within your locale. If
  `Settings` is translated as `Impostazioni`, do not also use
  `Configurazione` for the same concept elsewhere.

- **Use two different words for these pairs:** `Original` / `original`,
  `Keep` / `Save`, `No` / `None`, `Don't` / `None`. The WebUI finds a
  tooltip by the text on the page, so with the same word the first one
  would show the tooltip of the second. A capital letter is enough of a
  difference; if your script has no capital letters, add a word (for
  example "original image" for `original`). With the same word several
  tests fail: the message to read is `choose another word than for …`.

- **Use three different words for `Off`, `Closed` and `Opened`.** They
  are the choices of one Forge setting: with one word for "off" and
  "closed" two of them would look the same. Add a word if your language
  has only one (for example "shown closed" for `Closed`).

- **Write the ordinals `1st`, `2nd`, `3rd` and `4th` with the usual
  digits** (for example `2.`), not as words and not with other digits
  such as `٢`. In `2nd` the digit 2 is required: for the fifth ADetailer
  tab and the later ones the script changes it to the number of the tab,
  and without it their labels stay in English.

### Submitting a PR

1. Fork this repository on GitHub.
2. Clone your fork.
3. Make your changes on a feature branch.
4. Commit with a descriptive message (e.g. `it: improve sampler
   descriptions` or `fr: fix typo in Settings labels`).
5. Push to your fork.
6. Open a Pull Request against
   `xXIlRizzoXx/sd-webui-language-diffusion`'s `main` branch.

All PRs are reviewed — native speakers especially are very welcome to
push large refinements.

---

## Adding a brand-new language

Want to add Dutch, Turkish, Arabic? Here's the full path (the example
below uses Dutch, `nl_NL`):

1. **Create the JSON file.** Copy any existing locale file as a
   starting point — `it_IT.json` is a good base because it has the
   complete English-keys structure.
   ```bash
   cp localizations/it_IT.json localizations/nl_NL.json
   ```
   Replace the values with your translations. Keys must stay
   unchanged.

2. **Add the dropdown label to the Python setup script.**

   Open `scripts/language_diffusion_setup.py` and add the locale code
   with its autoglottonym (the language's name in that language) to
   `LOCALE_DISPLAY_NAMES`:
   ```python
   "nl_NL": "Nederlands",
   ```
   Without it the dropdown shows the raw code `nl_NL` as the label.

3. **Add the flag to the JS.**

   Open `javascript/forge_language_flags.js` and:

   - Add the autoglottonym to `LABEL_TO_CODE`, mapped to a flag key,
     plus your language's word for "English" mapped to `"uk"`. That
     word is required: it must equal the `"English"` value in your new
     `localizations/nl_NL.json`, or the English entry loses its flag
     when the UI is in your language. Do **not** add the raw code here: the
     dropdown shows it briefly while mounting, and the code-to-label
     transition would be read as a user pick (reload loop).
     ```javascript
     "Nederlands": "nl",
     "Engels": "uk",
     ```

   - Add the raw code to `RAW_CODE_TO_FLAG` (used on AUTOMATIC1111,
     whose Gradio 3 picker shows raw codes):
     ```javascript
     "nl_NL": "nl",
     ```

   - Add the raw code to `RAW_CODE_TO_NAME`, with the same name as in
     `LOCALE_DISPLAY_NAMES`. AUTOMATIC1111 (Gradio 3) draws this name
     over the raw code in the dropdown:
     ```javascript
     "nl_NL": "Nederlands",
     ```

   - Add the inline SVG to `FLAG_SVG`. Keep it compact — see the
     existing entries as a template. A 3:2 viewBox is the standard
     proportion for most national flags.
     ```javascript
     nl:
         "data:image/svg+xml;utf8," +
         encodeURIComponent(
             '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 6">' +
                 '<rect width="9" height="2" fill="#ae1c28"/>' +
                 '<rect y="2" width="9" height="2" fill="#fff"/>' +
                 '<rect y="4" width="9" height="2" fill="#21468b"/>' +
                 "</svg>",
         ),
     ```

4. **Restart Forge** (full restart, not just Reload UI — Reload UI
   picks up the new JSON, but the dropdown labels from
   `LOCALE_DISPLAY_NAMES` are applied once per process by the setup
   script).

5. Your locale appears in the dropdown, with its flag.

6. (Optional) Open a PR adding the new locale to this extension so
   other users benefit. Before opening it, add the new code to
   `EXPECTED_LOCALES` in `tests/test_locales.py` (and the language's
   name for "trigger words" to `TRIGGER_WORDS` in the same file),
   update the locale count and the locale lists in this README, and add
   the code to the list in `.github/ISSUE_TEMPLATE/translation-fix.md`
   (the figures and that list are checked by `tests/test_docs.py`).
   If your language really spells a word like English, keep it and
   add its key to `SAME_AS_ENGLISH` in `tests/test_host_strings.py`;
   a few choices have their own list of
   `(locale, key)` pairs, named by the message of the failing test.
   Then run the unit tests from the repository folder, once per WebUI,
   with that WebUI's own Python and `LD_HOST_ROOT` set to that WebUI's
   folder (Node.js on `PATH` for the JavaScript tests):

   ```bash
   LD_HOST_ROOT=/path/to/webui /path/to/webui/venv/bin/python -m unittest discover -s tests -v
   ```

   On Windows (PowerShell):

   ```powershell
   $env:LD_HOST_ROOT="C:\path\to\webui"; C:\path\to\webui\venv\Scripts\python.exe -m unittest discover -s tests -v
   ```

   A bare `python -m unittest` finds no tests. Read the reason of
   every skipped test: one skipped for a missing `LD_HOST_ROOT` or
   Node.js did not check anything.

   The tests compare the texts with the versions listed under
   "Version checked" in the [Translation coverage](#-translation-coverage)
   tables. With another version, Forge Neo above all, some of them fail
   even on an untouched copy ("not found in host sources", or a list of
   missing texts): run them on a copy without your changes too, and look
   only at the failures about texts that pass there.

---

## Releases

Published releases, newest first. Full notes are on the
[GitHub releases page](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/releases).

| Version | Date | Type | Contents |
|---|---|---|---|
| v2.5.0 | 2026-12-30 | stable | The choice shown in a closed dropdown is now translated, on Forge Neo and AUTOMATIC1111; ADetailer Ultimate plus.11.1 messages; settings of other extensions with "localization" in their name no longer taken for a language picker; picker at full width on AUTOMATIC1111's Settings page; first-run note kept with a read-only extension folder; 60 entries reworded in nine languages; 3700 keys |
| v2.4.0 | 2026-12-30 | stable | Forge Neo core UI updated to 2026-12-29 (Preset Editor, percentage-based live previews, Settings in UI, Sparse Attention, Spectrum's Forecast Cache, Batch Prompt Encoding); language picker back in the first row of its new top bar, flag only in a narrow window; ADetailer Ultimate plus.11 and Metadata Removal v1.1.0 messages; all 10 languages reread; AUTOMATIC1111's Custom code editor no longer translated; 3695 keys |
| v2.3.0 | 2026-12-02 | stable | Six community extensions translated in all 10 languages: Agent Scheduler, Booru Tags Gacha, Anima Ref Adapter (first dictionaries by LeonWGal, [PR #1](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/pull/1)), TIPO / DanTagGen, Civitai Helper and Tag Autocomplete; texts an extension changes while in use and emoji labels translated; Forge Neo 2026-12-01; 3488 keys |
| v2.2.1 | 2026-11-30 | stable | Settings help lines and notes with bold words, links or line breaks (Forge Neo and AUTOMATIC1111) and the SD upscale description now translated, their markup kept; 2856 keys |
| v2.2.0 | 2026-11-30 | stable | ADetailer Ultimate aligned to v26.2.0+plus.10 stable (subject guide, Masked content, YOLO-World / YOLOE classes, 1 megapixel, three new settings), until now only in v2.2.0-beta.1; the guide's LoRA menus keep None on AUTOMATIC1111 |
| v2.2.0-beta.1 | 2026-11-26 | beta | ADetailer Ultimate v26.2.0+plus.10.beta.3 (subject guide, Masked content, YOLOE classes, 1 megapixel, three new settings); the guide's LoRA menus keep None on AUTOMATIC1111 |
| v2.1.1 | 2026-11-25 | stable | Forge Neo core UI updated to 2026-11-22 (rewritten Extensions tab, JSON Builder page of Extra Networks, Moss-Image Skip Layer Guidance and other new settings); nested placeholders translated |
| v2.1.0 | 2026-11-09 | stable | ADetailer Ultimate aligned to v26.2.0+plus.9 (option and button tooltips, tab swap and paste-into-every-tab, new settings, X/Y/Z axes up to the 15th tab); Forge Neo core UI updated to 2026-11-06 |
| v2.1.0-beta.1 | 2026-10-24 | beta | ADetailer Ultimate v26.2.0+plus.9.beta.2 |
| v2.0.0 | 2026-10-21 | stable | AUTOMATIC1111 1.10 support; complete Forge Neo and AUTOMATIC1111 core UI; ADetailer Ultimate aligned to v26.2.0+plus.8; nested tooltips translated |
| v1.1.2 | 2026-07-13 | stable | ADetailer Ultimate aligned to v26.3.0+plus.6 (detection-preview split, run-on-image tool, preview help paragraphs) |
| v1.1.2-beta.2 | 2026-07-10 | beta | ADetailer Ultimate preview help paragraphs |
| v1.1.2-beta.1 | 2026-07-09 | beta | ADetailer Ultimate detection-preview split and run-on-image tool |
| v1.1.1 | 2026-07-03 | stable | ADetailer Ultimate per-pass text encoder |
| v1.1.0 | 2026-06-27 | stable | Metadata Removal and Image Browser translated |
| v1.0.0 | 2026-05-22 | stable | First public release |

The figures and extension versions elsewhere in this README describe
the files in this copy of the repository, which may be newer than the
latest release.

---

## Compatibility

| Target | Status |
|---|---|
| **Forge Neo** (`Haoming02/sd-webui-forge-classic`, branch `neo`) | primary target — tested |
| Forge Classic (same repo, branch `classic`) | should work, same localization stack |
| Forge (`lllyasviel/stable-diffusion-webui-forge`) | should work |
| AUTOMATIC1111 (`stable-diffusion-webui`) 1.10.1, Gradio 3.41 | supported — checked against the 1.10.1 sources by the automated tests; see [AUTOMATIC1111 notes](#automatic1111-notes) |
| Vladmandic SD.Next | not tested; may have different elem_id |

The extension only relies on:

- `extensions/<name>/localizations/*.json` being auto-loaded — true
  in A1111, Forge, Forge Neo, Forge Classic.
- The localization dropdown having `elem_id="setting_localization"` —
  true in every upstream variant the author is aware of.
- `hints.js` declaring `titles` at top level (`var` in AUTOMATIC1111,
  `const` in Forge Neo) — true since the original A1111 hints
  implementation, preserved through every fork.

If you're running a variant where the extension does not work,
[open an issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues)
with the WebUI fork name and version.

---

## Troubleshooting

### The new languages don't appear in the Language dropdown

- Confirm the extension folder is exactly at
  `<forge-folder>/extensions/sd-webui-language-diffusion/` (NOT nested
  one level deeper, e.g. `.../extensions/sd-webui-language-diffusion-main/`
  — common ZIP download mistake).
- Confirm `localizations/it_IT.json` (etc.) exist inside that folder.
- Look in the WebUI console for the startup line
  `[Language Diffusion] loaded — UI language: ...`. If it is missing,
  the extension did not load; if it is there, it also shows the active
  language and how many locales the WebUI can see.
- Confirm you restarted the UI after installation: **Reload UI** or
  **Apply and Restart UI** (or **Apply and Quit**, then start the WebUI
  again) is enough to pick up the JSONs. If the languages still do not
  appear, do a full restart of the WebUI.

### I picked a language, but the UI did not change

- About a second after the pick a "Reloading..." screen appears and
  the page reloads by itself a few seconds later; no
  **Apply settings** click is needed. If it does not reload, refresh
  the page (`F5`): the pick is already saved.
- If the UI is still in English after the refresh, open the browser
  console (`F12`) and look for JS errors, then check the points of the
  previous entry (folder location, JSON files, restart).

### Some parts of the UI are still in English

- The extension covers Forge **core**, the **built-in extensions** and
  the extensions listed under
  [Translated extensions](#translated-extensions). English text left in
  one of those listed extensions is a missing translation here:
  [open an issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues),
  except for the parts that stay English by design (listed under that
  heading). Other third-party extensions ship their own labels which
  Forge cannot translate without their own localization JSON. Ask that extension's
  author to add localization support.
- Some f-string-formatted runtime messages (e.g. dynamic error reports)
  cannot be statically translated.
- ADetailer Ultimate: the **ADetailer Guide** tab (an opt-in English-only
  reference by that extension's design), the tab-count pill in the panel
  header (`1x Tab`, `2x Tabs`), the confirmation dialog of
  *Reset ADetailer settings* and the preset preview summary under
  *Saved presets* (Markdown built around the preset's values) stay
  English: they are not missing translations.
- Agent Scheduler's pop-up notifications are drawn outside the Gradio page,
  where no dictionary can reach them: they stay English and are not
  missing translations.
- The choices *Current Checkpoint* / *Runtime Checkpoint* of Agent
  Scheduler's checkpoint menu and the label of TIPO's *Tag Prompt* box
  stay English by design: Agent Scheduler reads the choices back as text,
  and Tag Autocomplete finds that box by its English label.
- The browser's own confirmation and input dialogs of Civitai Helper
  (remove or rename a model, download a new version) and Agent Scheduler
  (clear the queue or the history, queue with a task name) are drawn by
  the browser outside the page, where no dictionary can reach them: they
  stay English and are not missing translations.
- While you click or type in a dropdown, its box shows the choice in
  English; the open list is translated, and so is the box once you leave
  it. This is a known limit, not a missing translation: see
  [Known limitations](#known-limitations).
- Some labels are constructed at runtime from translated fragments —
  let me know which ones,
  [open an issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues).

### Tooltips don't show after switching language

- This is the bug `hints_i18n_patch.js` fixes. If you see it happen,
  the patch script may have failed to load. Open the browser console
  (`F12`) and look for the line `[forge i18n] augmented hints.js
  titles with N localized label aliases`. If it's missing, reload the
  page with a hard refresh (`Ctrl+F5`).

### The flag is missing or wrong

- Open the browser console (`F12`). The decorator binds via
  `console`-free logic, so you won't see explicit success messages, but
  any JS errors will be visible in the console.
- If you see no errors but no flags, hard-refresh the page (`Ctrl+F5`)
  to bust any stale cached script.

### The dropdown moved to the wrong place

- One rule in `style.css` right-pins the dropdown when it appears in the
  quicksettings row: `#quicksettings>div#setting_localization` for
  AUTOMATIC1111 and older Forge Neo versions,
  `#quicksettings .quicksettings_row>div#setting_localization` for recent
  Forge Neo versions. Those have a second row for the pinned settings:
  a few more rules bring the picker back to the first one. In a narrow
  window it shows only the flag while it is closed, and it goes below only
  when that does not fit either (or the browser is too old for the CSS
  selector `:has()`). If it's in a strange position, you may
  have another extension or custom CSS interfering — try disabling other
  extensions one at a time to isolate the conflict.

---

## Uninstall

To remove the extension:

1. Either delete the `extensions/sd-webui-language-diffusion/` folder
   from your Forge installation,
2. **Or** disable it in Forge's **Extensions → Installed** tab
   (untick the checkbox, then Apply and Restart UI, or Apply and Quit,
   then start the WebUI again).

The UI text falls back to English the next time the UI is loaded if
no other localization extension is installed. Your models,
generations and prompts are untouched.

These settings stay behind in `config.json`:

- The saved `localization` value (e.g. `it_IT`): it is not reset.
  After removal the **Localization** dropdown shows an empty box on
  Forge Neo, or the code itself on AUTOMATIC1111, until you set it back
  to `None`.
- The `localization` entry in the **Quicksettings list**, added on the
  extension's first launch: the top bar still shows a plain
  **Localization** dropdown.
- Only if the extension folder was read-only: the
  `language_diffusion_pinned` line (see
  [How the auto-pin works](#how-the-auto-pin-works)).

Easiest: switch the picker to English before removing the extension.
Then, if you don't want the dropdown in the top bar, open
**Settings → User Interface → Quicksettings list**, remove
`localization`, then **Apply settings** and **Reload UI**.

---

## Limitations and roadmap

### Known limitations

- **F-string runtime messages.** A handful of UI strings are built at
  runtime in Python using `.format()` or f-string interpolation. The
  static extractor cannot resolve them, so they remain in English.
  These are typically dynamic error reports ("Loading {filename}
  failed: {reason}") and a handful of "Send to {tab}" buttons —
  most of which have been hand-translated nonetheless.

- **Third-party extensions.** This extension covers Forge core,
  Forge's built-in extensions and the extensions listed under
  [Translated extensions](#translated-extensions). Strings shipped by
  other extensions (third-party node packs, custom scripts) are
  unaffected and remain in their original language.

- **The box of a dropdown while you use it.** The open list of a
  dropdown is translated, and the closed box shows the translated choice,
  drawn over the English text of its input field
  (see `javascript/closed_dropdown_i18n.js`). The field itself stays in
  English, because Gradio compares it with the choices and some
  extensions read it back (Agent Scheduler, for example). So while you
  click or type in the box you see, and can edit, the English choice, and
  the text you type to filter the list is compared with the English
  names. The value sent to the WebUI is the same.
  Where ADetailer Ultimate (on Forge Neo) or
  `javascript/adetailer_ordinal_i18n.js` (on AUTOMATIC1111, in the
  ADetailer panels and Settings > ADetailer) already writes the
  translation in the field, nothing is drawn over it.

- **Translation quality.** The seed translations are machine-assisted
  with manual sanity passes. They are correct enough to ship but will
  benefit from native-speaker refinement — see
  [Contributing](#contributing-translations).

### Roadmap

- **Native-speaker review pass** on each existing locale — see the
  [Help Wanted banner](#-native-speakers--please-help-review) at
  the top of this README. **This is the single biggest thing the
  project needs.**
- More locales when contributors step forward (Dutch, Turkish,
  Vietnamese, Arabic, Hindi, ...). Open an Issue suggesting which
  language to add next.
- Optional: a tiny "Re-extract" script that updates the master
  English template from the latest upstream Forge, so locales can
  stay in sync as the UI evolves.

If you have ideas, suggestions, or want to take on a locale, open
an issue or send a PR — see
[Contributing translations](#contributing-translations).

---

## Credits and license

**Author**: [xXIlRizzoXx](https://github.com/xXIlRizzoXx)

This extension stands on the shoulders of:

- **[AUTOMATIC1111](https://github.com/AUTOMATIC1111/stable-diffusion-webui)**
  — original Stable Diffusion WebUI and its localization system.
- **[lllyasviel](https://github.com/lllyasviel/stable-diffusion-webui-forge)**
  — Stable Diffusion WebUI Forge, the WebUI variant this extension
  primarily targets.
- **[Haoming02](https://github.com/Haoming02/sd-webui-forge-classic)**
  — Forge Neo, the actively-maintained continuation of Forge that is
  this extension's main test target.

Released under the MIT License (see [LICENSE](LICENSE)): this covers
the code and the translation dictionaries. Feel free to study, fork,
learn from, and improve it. Copies and substantial portions must keep
the MIT copyright and permission notice; contributions back are
appreciated.

### Translation contributors

- [LeonWGal](https://github.com/LeonWGal): the Agent Scheduler, Booru Tags
  Gacha, Anima Ref Adapter, TIPO / DanTagGen and Civitai Helper
  dictionaries ([PR #1](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/pull/1)).

> _Native-speaker reviewers will be acknowledged here as they help
> improve the locale dictionaries. Open an
> [Issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues)
> or a PR — every fix counts!_

> Issues, PRs, and bug reports very welcome at
> [github.com/xXIlRizzoXx/sd-webui-language-diffusion](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion).

The extension is directed by its owner, xXIlRizzoXx. Its code and its
translations were written with **[Claude](https://www.anthropic.com/claude)**,
Anthropic's coding assistant, except for the dictionaries contributed by the
people named above. 🇮🇹
