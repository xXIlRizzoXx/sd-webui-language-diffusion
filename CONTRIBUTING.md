# Contributing to Language Diffusion

Thank you for your interest in helping. The locale dictionaries
shipped here are machine-assisted seeds — they all need fresh eyes
from native speakers, and even single-line fixes add up. **No
contribution is too small.**

This guide explains how to contribute. Pick the tier that matches
how much time you have.

---

## Tier A — "I spotted something wrong" (2 minutes)

The fastest way to help. Just tell me what's wrong.

1. Open the [Translation fix issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues/new?template=translation-fix.md).
2. Tell me the locale and the key(s) that need fixing — even a
   one-liner is fine.
3. Suggest the correct translation if you have one (helpful but
   optional).

Example:
> In `it_IT.json`, the key `"Sampling method"` should be `"Metodo di
> campionamento"`, not `"Metodo di Sampling"`. The English word
> `sampling` was kept untranslated.

That's enough — I'll handle the PR.

---

## Tier B — "I want to fix a few strings myself" (15-30 minutes)

If you want to land the change directly and get a commit in your
name:

### 1. Fork and clone

1. Click **Fork** at the top of the
   [repository page](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion).
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_GITHUB_USERNAME/sd-webui-language-diffusion
   cd sd-webui-language-diffusion
   ```
3. Create a feature branch:
   ```bash
   git checkout -b fix-it_IT-sampling
   ```

### 2. Edit the JSON

1. Open the locale file under `localizations/` (e.g.
   `localizations/it_IT.json`).
2. Find the key whose translation you want to change.
3. **Change only the value, never the key.** Keys are the English
   source strings — they must stay byte-identical.

Some labels are spelled differently on the two WebUIs and have one
key each: Forge Neo shows "Sampling Method", AUTOMATIC1111 "Sampling
method". Change both keys together, or one WebUI keeps the old text.

Some help texts and notes quote the name of a control. Search the file
for the old translation and update those texts too, or they name a
control that is no longer on the page.

Example diff:
```diff
- "Sampling Method": "Metodo di Sampling",
+ "Sampling Method": "Metodo di campionamento",
...
- "Sampling method": "Metodo di Sampling",
+ "Sampling method": "Metodo di campionamento",
...
- "Override `Sampling method` to Euler?(this method is built for it)": "Forzare `Metodo di Sampling` su Euler? (questo metodo è fatto per lui)",
+ "Override `Sampling method` to Euler?(this method is built for it)": "Forzare `Metodo di campionamento` su Euler? (questo metodo è fatto per lui)",
```

The README lists the size of every locale file, rounded to the KB. If
your edit changes that figure, update it and commit `README.md` too.
Count the size with LF line endings, as git stores the file (bytes / 1024):
on Windows, where git usually writes CRLF, the file on disk is 3-4 KB
larger. After `git add`, `git cat-file -s :localizations/it_IT.json`
prints the right number of bytes.

### 3. Test locally (optional but recommended)

If you have Forge with the extension installed, copy the edited file
over the one in `extensions/sd-webui-language-diffusion/localizations/`
of your WebUI (it does not read a clone kept elsewhere), then click
**Reload UI** — the new value is picked up immediately. No process
restart needed for JSON-only changes.

### 4. Commit and push

```bash
git add localizations/it_IT.json
git commit -m "it: improve sampling method translation"
git push origin fix-it_IT-sampling
```

### 5. Open a Pull Request

Go to your fork's page on GitHub and click **Compare & pull
request**. Target the `main` branch of
`xXIlRizzoXx/sd-webui-language-diffusion`.

---

## Tier C — "I want to maintain a whole locale long-term" (ongoing)

If you'd like to be the named native maintainer for one of the
shipped locales:

1. Open the [Locale adoption issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues/new?template=locale-adoption.md).
2. Specify which locale you'd like to adopt.
3. Mention if you're a native speaker, regular SD user, etc.

I'll add you as a recognised maintainer in the README's
[Translation contributors](README.md#translation-contributors)
section. From then on, you get review credit on any future PR
touching that locale.

There's no formal commitment — you contribute when and how you can.

---

## Tier D — "I want to add a new language entirely"

For locales we don't yet ship (Dutch, Turkish, Arabic, Hindi,
Korean dialects, etc.):

1. Open the [New language request issue](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion/issues/new?template=new-language.md)
   first, so we can discuss the locale code, scope, and review
   plan.
2. Once agreed, copy an existing JSON file as a base
   (`it_IT.json` is the reference) and translate the values to
   the new language.
3. Add an entry to the extension's plumbing so the new locale
   shows up properly in the dropdown:
   - `scripts/language_diffusion_setup.py` →
     `LOCALE_DISPLAY_NAMES` dict (add `"xx_XX": "Autoglottonym"`)
   - `javascript/forge_language_flags.js`:
     - `LABEL_TO_CODE` (add autoglottonym → flag-code mapping, and
       the new language's word for "English" → `"uk"`; that word must
       equal the `"English"` value in the new `localizations/xx_XX.json`)
     - `RAW_CODE_TO_FLAG` (add `"xx_XX"` → flag-code mapping, used
       on AUTOMATIC1111 / Gradio 3)
     - `RAW_CODE_TO_NAME` (add `"xx_XX": "Autoglottonym"`, the same
       name as in `LOCALE_DISPLAY_NAMES`; AUTOMATIC1111 / Gradio 3
       shows it over the raw code)
     - `FLAG_SVG` (add inline-SVG flag)
4. Add the row to the locale table in the README.
5. Add the new code to `EXPECTED_LOCALES` in `tests/test_locales.py`
   (and the language's name for "trigger words" to `TRIGGER_WORDS` in
   the same file), update the locale count and the locale lists in the README,
   and add the code to the list in `.github/ISSUE_TEMPLATE/translation-fix.md`
   (the figures and that list are checked by `tests/test_docs.py`).
   If the language really spells a word like English, keep it and add its key to
   `SAME_AS_ENGLISH` in `tests/test_host_strings.py`; a few choices have
   their own list of `(locale, key)` pairs, named by the message of the
   failing test. Then run the unit tests from the repository folder,
   once per WebUI (Forge Neo and AUTOMATIC1111), with that WebUI's own
   Python and `LD_HOST_ROOT` set to that WebUI's folder (Node.js on
   `PATH` for the JavaScript tests):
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
   "Version checked" in the README's
   [Translation coverage](README.md#-translation-coverage) tables. With
   another version, Forge Neo above all, some of them fail even on an
   untouched copy ("not found in host sources", or a list of missing
   texts): run them on a copy without your changes too, and look only at
   the failures about texts that pass there.
6. Open a PR.

---

## Translation guidelines (apply to all tiers)

When you edit a translation, follow these rules so the experience
stays consistent across the locales:

### Keep technical SD vocabulary in English

The Stable Diffusion community uses these terms in English across
every language. Translating them creates friction with tutorials,
model cards, civitai pages, and forum discussion. Keep them in
English even inside non-English values:

> CFG · VAE · LoRA · LyCORIS · UNet · CLIP · SDXL · SD1 · SD2 ·
> ControlNet · IP-Adapter · Hires · Hires.fix · txt2img · img2img ·
> inpaint · Sampler · Scheduler · Seed · sigma · eta ·
> Karras · Euler · DPM++ · DDIM · UniPC · LCM · Restart ·
> infotext · latent · MaHiRo · RescaleCFG · Spectrum · Token Merging ·
> Attention · Flux · Wan · Lumina · Klein · Qwen-Image ·
> Ernie-Image · Z-Image · Anima · Chroma · Mugen · Nunchaku ·
> SVDQ · fp4mixed · fp8mixed · mxfp8 · nvfp4 · fp16 · bf16 ·
> fp32 · ckpt · safetensors · ENSD · ONNX · Spandrel · COCO ·
> TAESD · SageAttention · FlashAttention · xformers · Triton

**Rule of thumb:** if you'd say it in English on a Discord server
or civitai comment, keep it in English here.

*Emphasis* (translated in most locales), *Epsilon Scaling* (translated
in every locale, around the word Epsilon) and *Steps* (translated in
Japanese and Chinese, partly in Korean, Polish and Russian) are not on
the list: follow how the existing keys of your locale handle them.

The names of the img2img tabs *Sketch*, *Inpaint* and *Inpaint sketch*
must stay exactly as in English: AUTOMATIC1111 reads them back from the
page, and a translated name breaks its preview of the new proportions.
The button *inpaint sketch* names that tab, so it stays the same too.

### Preserve markup, format specifiers, and emoji

These must remain **byte-identical** to the English source:

- HTML tags: `<b>`, `<a href="…">`, `<ins>`, `<br>`, `<span class="…">`.
  Exception: the text inside `<abbr title='…'>` is a tooltip the user
  reads and must be translated, with the same words as its own key
  (`"Variational autoencoder"`, `"red/green/blue"`). The title of a
  `<span>` is not: it lists model names.
- Format placeholders: `%s`, `%d`, `%.2f`, `{prompt}`, `{batch_count}`,
  `{seed}`, etc. — same names, same order.
  Exception: in the two AUTOMATIC1111 errors `Save {name} must be …` the
  WebUI never fills in `{name}` and shows the braces as they are. Leave
  `{name}` out of the translation and say what is saved instead (the
  interval for saving copies).
- Emoji: `↙️`, `📂`, `✨`, `⚠️`, `▶`, `⏸`, `🔄`, etc.
- The straight quotes "…" (`\"` in the JSON) around the name of a control
  or an example, even if your language normally uses “…”, «…» or „…“. The
  tests look for the names between straight quotes: with others they fail
  with a message like `Lists differ: [] != ['…']` or `0 != 1`, which does
  not mention the quotes.

Keep the space at the start or end of a value too, even though the
English key does not show it: a few values have one on purpose
(`"Time taken:"`, `"and"`, `"- Reset zoom"`), because the WebUI glues the
text to its neighbour. If in doubt, compare with `it_IT.json`.

### Match the upstream tone

Forge's UI is concise and slightly informal. Translations should
follow suit — avoid verbose academic phrasing for plain controls.

✅ Good (Italian): `"Generate"` → `"Genera"`
❌ Wrong (overly formal): `"Generate"` → `"Esegui la generazione"`

### Be consistent with your locale's terminology

Pick one translation for each recurring concept and stick with it.
If you translate `"Settings"` as `"Impostazioni"`, don't also use
`"Configurazione"` for the same concept elsewhere.

The opposite holds for four pairs, which need two different words:
`Original` / `original`, `Keep` / `Save`, `No` / `None`,
`Don't` / `None`. The WebUI finds a tooltip by the text on the page, so
with the same word the first one would show the tooltip of the second. A
capital letter is enough of a difference; if your script has no capital
letters, add a word (for example "original image" for `original`). With
the same word several tests fail: the message to read is
`choose another word than for …`.

`Off`, `Closed` and `Opened` need three different words too: they are
the choices of one Forge setting, and with one word for "off" and
"closed" two of them would look the same. Add a word if your language
has only one (for example "shown closed" for `Closed`).

Write the ordinals `1st`, `2nd`, `3rd` and `4th` with the usual digits
(for example `2.`), not as words and not with other digits such as `٢`.
In `2nd` the digit 2 is required: for the fifth ADetailer tab and the
later ones the script changes it to the number of the tab, and without
it their labels stay in English.

### Don't translate keys

The JSON **keys** are the English source strings. They must stay
byte-identical to what Forge ships. Only translate the **values**.

```json
{
    "English key  ← never change this": "Your translation ← change this"
}
```

### One change per PR — or one logical group

If you're fixing 50 strings across one locale, group them into a
single PR titled something like `it: review pass on Settings page
labels`. Don't open 50 separate PRs. But do split unrelated changes
across different PRs (e.g. one PR for `it_IT`, another for
`es_ES`).

---

## How translations are loaded

For context (you don't need to know this to contribute):

1. Each JSON in `localizations/` is auto-loaded by Forge's
   `modules.localization.list_localizations()` at startup.
2. When the user picks a language, the JSON contents are injected
   into `window.localization = {…}` on every page load.
3. `javascript/localization.js` walks the DOM and replaces any text
   node whose value matches a key with the corresponding translated
   value.

So translating a value in the JSON is enough — Forge handles
everything else. There's no compilation step, no build script.

---

## Questions?

Open an Issue or comment on an existing one. No question is too
basic.

Thank you for helping make Stable Diffusion accessible in more
languages 🙏
