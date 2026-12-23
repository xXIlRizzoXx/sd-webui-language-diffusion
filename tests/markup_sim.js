// Runs javascript/hints_i18n_patch.js on a tiny fake DOM that understands
// innerHTML, with a stand-in for the WebUI's localization.js (it translates
// a text node only when its whole trimmed text is a key, and skips text with
// an emoji, as both hosts do), and prints the
// innerHTML of every test element after each step, one JSON object per step.
// usage: node markup_sim.js <patch.js> <locale.json>
//
// The page has: a Settings help line "(… <b>…</b> …)" as Forge draws it
// (span.info), the same line inserted after load with two Forge Settings
// lists (bold choice names, one <li> each), a help line whose bold
// word the WebUI already translated on its own, the SD upscale <p> block in
// its gr.HTML wrapper, the A1111 help line with a link (div.settings-comment
// > span.info), the Forge Settings note in bold (OptionHTML, a gr.HTML
// wrapper), the core notes with an <abbr>, a link or code, community
// extension blocks (Civitai Helper's Batch Download help as both hosts'
// Gradio draw it, Tag Autocomplete's help lines), and three lines that must
// stay as they are (bold text that is no key, an <abbr> of the Extensions
// table, and a plain text node that is a key).
"use strict";
const fs = require("fs");
const vm = require("vm");

const [patchPath, localePath] = process.argv.slice(2);
const dict = JSON.parse(fs.readFileSync(localePath, "utf8"));

const pending = [];
const writes = new Map();

class Text {
    constructor(t) {
        this.nodeType = 3;
        this.textContent = t;
        this.parentElement = null;
    }
}

const VOID = new Set(["br", "input", "img", "hr"]);
function parse(html) {
    // Enough HTML for the WebUI help lines: tags with attributes, text, entities.
    const root = new El("FRAG");
    const stack = [root];
    const re = /<\/?([a-zA-Z][\w-]*)([^>]*)>|([^<]+)/g;
    let m;
    while ((m = re.exec(html))) {
        const top = stack[stack.length - 1];
        if (m[3] !== undefined) {
            top.appendChild(new Text(m[3].replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&amp;/g, "&")), true);
        } else if (m[0][1] === "/") {
            if (stack.length > 1) stack.pop();
        } else {
            const el = new El(m[1].toUpperCase());
            const attrRe = /([\w-]+)(?:="([^"]*)"|='([^']*)')?/g;
            let a;
            while ((a = attrRe.exec(m[2]))) el.attrs[a[1]] = a[2] !== undefined ? a[2] : a[3] !== undefined ? a[3] : "";
            top.appendChild(el, true);
            if (!VOID.has(m[1].toLowerCase()) && !/\/\s*$/.test(m[2])) stack.push(el);
        }
    }
    return root.childNodes.slice();
}
function esc(t) {
    return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

class El {
    constructor(name, attrs, children) {
        this.nodeType = 1;
        this.nodeName = this.tagName = name;
        this.attrs = Object.assign({}, attrs || {});
        this.childNodes = [];
        this.parentElement = null;
        (children || []).forEach((c) => this.appendChild(c, true));
    }
    get children() {
        return this.childNodes.filter((c) => c.nodeType === 1);
    }
    get title() {
        return this.attrs.title || "";
    }
    get placeholder() {
        return this.attrs.placeholder || "";
    }
    getAttribute(n) {
        return n in this.attrs ? this.attrs[n] : null;
    }
    setAttribute(n, v) {
        this.attrs[n] = String(v);
    }
    get textContent() {
        return this.childNodes.map((c) => c.textContent).join("");
    }
    get innerHTML() {
        return this.childNodes
            .map((c) => {
                if (c.nodeType === 3) return esc(c.textContent);
                const a = Object.entries(c.attrs).map(([k, v]) => (v === "" ? " " + k : " " + k + '="' + v + '"')).join("");
                const tag = c.tagName.toLowerCase();
                return VOID.has(tag) ? "<" + tag + a + ">" : "<" + tag + a + ">" + c.innerHTML + "</" + tag + ">";
            })
            .join("");
    }
    set innerHTML(html) {
        this.childNodes.forEach((c) => (c.parentElement = null));
        this.childNodes = [];
        const nodes = parse(html);
        nodes.forEach((n) => this.appendChild(n, true));
        writes.set(this, (writes.get(this) || 0) + 1);
        pending.push({ type: "childList", target: this, addedNodes: nodes });
    }
    appendChild(child, quiet) {
        child.parentElement = this;
        this.childNodes.push(child);
        if (!quiet) pending.push({ type: "childList", target: this, addedNodes: [child] });
        return child;
    }
    querySelectorAll(sel) {
        const names = sel.split(",").map((s) => s.trim().toUpperCase());
        const any = sel.trim() === "*";
        const attr = { "[TITLE]": "title", "[PLACEHOLDER]": "placeholder" };
        const out = [];
        const walk = (e) =>
            e.children.forEach((c) => {
                const hit = any || names.some((n) => (attr[n] ? attr[n] in c.attrs : n === c.tagName));
                if (hit) out.push(c);
                walk(c);
            });
        walk(this);
        return out;
    }
}

function info(html) {
    const span = new El("SPAN", { class: "info" });
    span.innerHTML = html;
    writes.delete(span);
    return span;
}

const html = new El("HTML");
const body = html.appendChild(new El("BODY"), true);
const app = body.appendChild(new El("GRADIO-APP"), true);
pending.length = 0;

// Present at load.
const els = {
    quick: info("(pin to <b>Quicksettings</b> is recommended if changed often)"),
    cpu: info("(use <b>CPU</b> for the maximum recreatability across different systems)"),
    upscaleWrap: new El("DIV", { class: "prose" }),
    // Its bold words are keys the WebUI translates on its own at load.
    resize: info("(disable <b>Upscale by</b> / <b>Resize to</b>)"),
    other: info("(a <b>bold</b> line that is no key)"),
    // A1111 puts a help line in a div.settings-comment; this one holds a link.
    gallery: info("(you can also manually enter any of themes from the <a href='https://huggingface.co/spaces/gradio/theme-gallery'>gallery</a>.)"),
    // Forge's OptionHTML: the text right inside the gr.HTML wrapper.
    note: new El("DIV", { class: "prose" }),
    // A long Forge note: its first sentence is a key the WebUI translates at load.
    profiler: new El("DIV", { class: "prose" }),
    // The Settings > VAE note of each host (<abbr> with a tooltip), A1111's
    // Hypertile note, its Train tab line and its img2img alternative test item;
    // and a header of the Extensions table, an <abbr> that is no key.
    vaeA1111: new El("DIV", { class: "prose" }),
    vaeForge: new El("DIV", { class: "prose" }),
    hypertile: new El("DIV", { class: "prose" }),
    trainWiki: new El("P", { style: "margin-bottom: 0.7em" }),
    cfgItem: new El("LI"),
    abbrTh: new El("TH"),
    // Forge's prompt layout list item and its Settings in UI note; Soft
    // Inpainting's first sentence as each host draws it, whose "Mask blur" the
    // WebUI translates on its own at load, and an item of its Help.
    scrollable: new El("LI"),
    settingsInUi: new El("DIV", { class: "prose" }),
    softIntroA1111: new El("P"),
    softIntroForge: new El("P"),
    softItem: new El("LI"),
    // A rule of Forge's Refiner help and an item of its Torch Compile help
    // (gr.Markdown), and ImageStitch's note in each tab (gr.HTML), whose
    // <span> has a tooltip.
    refinerRule: new El("LI"),
    compileItem: new El("LI"),
    stitchT2i: new El("DIV", { class: "prose" }),
    stitchI2i: new El("DIV", { class: "prose" }),
    // The same note from an older and a newer Forge: another list of models.
    stitchOld: new El("DIV", { class: "prose" }),
    stitchNew: new El("DIV", { class: "prose" }),
    // Community extensions: a Booru Tags Gacha guide line (code + strong, written
    // in Russian) and the Civitai Helper browser tip, whose <code>Apply</code>
    // the WebUI translates on its own at load.
    gachaLi: new El("LI"),
    civitaiTip: new El("P"),
    // TIPO's timing line and Booru's final tip: markdown _..._ / *...*, an <em>
    // inside a <p>; and a Tag Autocomplete help line with a link.
    tipoP: new El("P"),
    gachaTipP: new El("P"),
    tacInfo: info('(See <a href="https://github.com/DominikDoom/a1111-sd-webui-tagcomplete#-features" target="_blank">' +
        "README</a> for supported extensions)"),
    // Civitai Helper's Batch Download help (gr.Markdown): its paragraph and
    // list as Gradio 4 (Forge Neo) draws them, line breaks kept in the text,
    // and as Gradio 3.41 (A1111) draws them, every line break a <br>.
    civParaG4: new El("P"),
    civParaG3: new El("P"),
    civList: new El("UL"),
    civSubfolderG3: new El("LI"),
    // Tag Autocomplete's Dropdown help lines, drawn by A1111 only: bold choice
    // names, and a link after a bare "&" (the HTML as the extension writes it).
    tacFrequency: info("(<b>Logarithmic (weak)</b>: Will respect the base order and slightly prefer often used tags; " +
        "<b>Logarithmic (strong)</b>: Same as Logarithmic (weak), but with a stronger bias; " +
        "<b>Usage first</b>: Will list used tags by frequency before all others)"),
    tacKeywords: info("(Will use & prefer the native activation keywords settable in the extra networks UI. Other " +
        'functionality requires the <a href="https://github.com/mix1009/model-keyword" target="_blank">model-keyword</a> ' +
        "extension to be installed, but will work with it disabled.)"),
    plain: new El("SPAN", {}, [new Text("Width")]),
    // A help line text inside a label that also holds a checkbox: never rewritten.
    boxed: new El("LABEL"),
    // The same with the checkbox and the text in a span.
    spanBoxed: new El("LABEL"),
};
els.spanBoxed.innerHTML = '<span><input type="checkbox">(pin to <b>Quicksettings</b> is recommended if changed often)</span>';
writes.delete(els.spanBoxed);
els.boxed.innerHTML = '<input type="checkbox">(pin to <b>Quicksettings</b> is recommended if changed often)';
writes.delete(els.boxed);
els.upscaleWrap.innerHTML =
    '<p align="center">Upscale the image by the selected <b>Scale Factor</b>;\n            use the <b>Width</b> and <b>Height</b> to set the tile size</p>';
writes.delete(els.upscaleWrap);
els.note.innerHTML = "<b>Note:</b> Remember to change the setting before txt2img to clear the references";
writes.delete(els.note);
els.profiler.innerHTML =
    "These settings allow you to enable PyTorch profiler during generation.<br>\n" +
    "Profiling allows you to see which code uses how much of the computer's resources.\n" +
    "Each generation writes its own profile to one file, overwriting previous ones.\n" +
    'The file can be viewed in <a href="chrome:tracing">Chrome</a> or on the <a href="https://ui.perfetto.dev/">Perfetto</a> website.\n' +
    "<br><b>Warning:</b> Writing profile can take up to 30 seconds, and the file itself can be around 500MB in size.";
writes.delete(els.profiler);
els.vaeA1111.innerHTML =
    "\n" +
    "<abbr title='Variational autoencoder'>VAE</abbr> is a neural network that transforms a standard <abbr title='red/green/blue'>RGB</abbr>\n" +
    "image into latent space representation and back. Latent space representation is what stable diffusion is working on during sampling\n" +
    "(i.e. when the progress bar is between empty and full). For txt2img, VAE is used to create a resulting image after the sampling is finished.\n" +
    "For img2img, VAE is used to process user's input image before the sampling, and to create an image after sampling.\n";
writes.delete(els.vaeA1111);
els.vaeForge.innerHTML =
    "\n" +
    "<abbr title='Variational AutoEncoder'>VAE</abbr> is a neural network that transforms a standard <abbr title='Red/Green/Blue'>RGB</abbr>\n" +
    "image to and from latent space representation. Latent space is what Stable Diffusion works on during generation. For txt2img, VAE is used\n" +
    "to create the resulting image after the sampling is finished. For img2img, VAE is additionally used to process user's input image before the sampling.\n" +
    "                ";
writes.delete(els.vaeForge);
els.hypertile.innerHTML =
    "\n" +
    "    <a href='https://github.com/tfernd/HyperTile'>Hypertile</a> optimizes the self-attention layer within U-Net and VAE models,\n" +
    "    resulting in a reduction in computation time ranging from 1 to 4 times. The larger the generated image is, the greater the\n" +
    "    benefit.\n" +
    "    ";
writes.delete(els.hypertile);
els.trainWiki.innerHTML =
    "See <b><a href=\"https://github.com/AUTOMATIC1111/stable-diffusion-webui/wiki/Textual-Inversion\">wiki</a></b> for detailed explanation.";
writes.delete(els.trainWiki);
els.cfgItem.innerHTML =
    "<code>CFG Scale</code> should be 2 or lower.";
writes.delete(els.cfgItem);
els.abbrTh.innerHTML =
    "<abbr title=\"Use checkbox to enable the extension; it will be enabled or disabled when you click apply button\">Extension</abbr>";
writes.delete(els.abbrTh);
els.scrollable.innerHTML = "<b>Scrollable:</b> give Prompts a vertical scrollbar and a handle to resize them";
writes.delete(els.scrollable);
els.settingsInUi.innerHTML =
    "This page allows you to duplicate settings into the txt2img and img2img tabs, which override the set value " +
    "<ins>during</ins> generation. The changes are reverted once the generation is finished.<br><b>e.g.</b> for quick A/B testing";
writes.delete(els.settingsInUi);
els.softIntroA1111.innerHTML =
    "Soft inpainting allows you to <strong>seamlessly blend original content with inpainted content</strong> " +
    "according to the mask opacity.<br><strong>High <em>Mask blur</em></strong> values are recommended!";
writes.delete(els.softIntroA1111);
els.softIntroForge.innerHTML =
    "Soft inpainting allows you to <strong>seamlessly blend original content with inpainted content</strong> " +
    "according to the mask opacity.\nHigh <strong>Mask blur</strong> values are recommended!";
writes.delete(els.softIntroForge);
els.softItem.innerHTML = "<strong>Below 1</strong>: Stronger preservation near the end (with low sigma)";
writes.delete(els.softItem);
els.refinerRule.innerHTML =
    "<code>DDD+EEE</code> : the LoRA named <code>DDD</code> would be added with strength <code>EEE</code> during the refiner pass";
writes.delete(els.refinerRule);
els.compileItem.innerHTML =
    "<strong>max-autotune-no-cudagraphs:</strong> Support any Resolution / Batch Size ; Faster than <strong>dynamic</strong> ; " +
    "Even Slower to Compile";
writes.delete(els.compileItem);
const stitchModels = "Flux.1-Kontext, Flux.2-Klein, Qwen-Image-Edit, Qwen-Image-2.1, Anima Edit, Krea2 Edit";
const stitch = (tab, effect, video, models = stitchModels + ", Moss Image Edit") =>
    "\n" +
    'For <span title="' + models + '">' +
    "<b><ins>Edit Models</ins></b></span>: Use in <b>" + tab + "</b> to achieve the effect of " + effect + "<br>\n" +
    "For <b>Wan 2.2 I2V</b>: Use in <b>" + tab + "</b> to set as the Last Frame to achieve " + video + "<br>\n" +
    '<b>Note:</b> This doesn\'t actually stitch the images ; <b>Tip:</b> Use the "Image to Upload" to paste images\n';
els.stitchT2i.innerHTML = stitch("txt2img", "empty latent with custom resolution", "LastFrameToVideo");
els.stitchI2i.innerHTML = stitch("img2img", "multiple input images", "FirstLastFrameToVideo");
els.stitchOld.innerHTML = stitch("txt2img", "empty latent with custom resolution", "LastFrameToVideo", stitchModels);
els.stitchNew.innerHTML = stitch("img2img", "multiple input images", "FirstLastFrameToVideo",
    stitchModels + ", Moss Image Edit, Future Edit");
[els.stitchT2i, els.stitchI2i, els.stitchOld, els.stitchNew].forEach((e) => writes.delete(e));
els.gachaLi.innerHTML =
    "<code>[gacha-oa]</code> — <strong>ТОЛЬКО имя автора/художника</strong> (Only Artist). " +
    "Остальной текст промпта остается общим для всех кадров.";
writes.delete(els.gachaLi);
els.civitaiTip.innerHTML =
    "Tip: You can save your choices as defaults by selecting the options you'd like and then going to " +
    "<code>Settings -&gt; Other -&gt; Defaults</code> and hitting <code>Apply</code>!";
writes.delete(els.civitaiTip);
els.tipoP.innerHTML =
    "<em>Prompt upsampling will be applied to <strong>all images in batch</strong>, <strong>after</strong> " +
    "sd-dynamic-promps and the webui's styles feature are applied</em>";
writes.delete(els.tipoP);
els.gachaTipP.innerHTML =
    "<em>Совет: Чтобы получить 4 совершенно разные картинки в батче, нажмите кнопку " +
    "<code>🎲 Set [gacha] (Full Roll per Image)</code> или напишите в окне промпта только <code>[gacha]</code>!</em>";
writes.delete(els.gachaTipP);
const civPara =
    'Add URLs to the textbox, one per line, or enter them individually to the helper form to download multiple models. ' +
    'You can also add additional parameters by adding "::" after the URL, followed by a parameter.\n' +
    "Currently supported parameters:";
const civSubfolder =
    "<code>Subfolder</code>: Downloads the model files to a specified subdirectory of the model type folder. " +
    "A lora with <code>Subfolder=style</code> will download to <code>models/Lora/style</code>. " +
    "This option will fail if the subfolder does not already exist.\n" +
    "e.g., <code>https://civitai.com/models/XXXXXX::AllFiles::AllModels</code> would download every file from every " +
    "version of a model with ID <code>XXXXXX</code>.\nParameters are not case-senstive.";
els.civParaG4.innerHTML = civPara;
writes.delete(els.civParaG4);
els.civParaG3.innerHTML = civPara.replace("\n", "<br>");
writes.delete(els.civParaG3);
els.civList.innerHTML =
    "\n<li><code>AllFiles</code>: Downloads all model files, including unsupported files, from a model.</li>\n" +
    "<li><code>AllVersions</code>: Downloads every version of a model.</li>\n" +
    "<li>" + civSubfolder + "</li>\n";
writes.delete(els.civList);
els.civSubfolderG3.innerHTML = civSubfolder.replace(/\n/g, "<br>");
writes.delete(els.civSubfolderG3);
const comment = new El("DIV", { class: "settings-comment" }, [els.gallery]);
Object.entries(els).forEach(([k, e]) => app.appendChild(k === "gallery" ? comment : e, true));
els.upscaleP = els.upscaleWrap.children[0];
els.tipoEm = els.tipoP.children[0];
els.gachaTip = els.gachaTipP.children[0];
[els.civAllFiles, els.civAllVersions, els.civSubfolder] = els.civList.children;
pending.length = 0;

const uiUpdate = [];
const docListeners = [];
const document = {
    readyState: "loading",
    body,
    addEventListener: (t, cb) => docListeners.push({ t, cb }),
    querySelectorAll: (sel) => html.querySelectorAll(sel),
    createTreeWalker(root) {
        const nodes = [];
        const walk = (e) => e.childNodes.forEach((c) => (c.nodeType === 3 ? nodes.push(c) : walk(c)));
        walk(root);
        let i = 0;
        return { nextNode: () => (i < nodes.length ? nodes[i++] : null) };
    },
};
// The WebUI's localization.js: whole text nodes only, never across tags,
// never a text with an emoji (re_emoji).
const reEmoji = /[\p{Extended_Pictographic}\u{1F3FB}-\u{1F3FF}\u{1F9B0}-\u{1F9B3}]/u;
function localizeTextNodes(root) {
    const w = document.createTreeWalker(root);
    for (let n; (n = w.nextNode()); ) {
        const t = n.textContent.trim();
        if (t && !reEmoji.test(t) && window.localization[t] !== undefined) n.textContent = n.textContent.replace(t, window.localization[t]);
    }
}
const window = {
    localization: dict,
    MutationObserver: class {
        observe() {}
    },
};
const ctx = {
    window,
    document,
    console,
    setTimeout: () => 0,
    MutationObserver: window.MutationObserver,
    NodeFilter: { SHOW_TEXT: 4 },
    gradioApp: () => app,
    onUiUpdate: (cb) => uiUpdate.push(cb),
    titles: {},
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(patchPath, "utf8"), ctx);

function flush() {
    for (let round = 0; round < 10 && pending.length; round++) {
        const batch = pending.splice(0);
        // The extension's callback was registered first (script load), the
        // WebUI's localization.js callback at DOMContentLoaded: in this order.
        uiUpdate.forEach((cb) => cb(batch));
        batch.forEach((r) => r.addedNodes.forEach((n) => (n.nodeType === 3 ? localizeTextNodes(r.target) : localizeTextNodes(n))));
    }
}
function report(step) {
    const out = { step };
    for (const [k, e] of Object.entries(els)) out[k] = { html: e.innerHTML, writes: writes.get(e) || 0 };
    console.log(JSON.stringify(out));
}

// Step 1: page load. The WebUI translates the whole page first (the bold
// "Upscale by" and "Resize to" of a help line too), then DOMContentLoaded callbacks run.
localizeTextNodes(app);
document.readyState = "interactive";
docListeners.filter((l) => l.t === "DOMContentLoaded").forEach((l) => l.cb());
flush();
report("load");

// Step 2: a help line inserted after load (Settings drawn later), and two
// Forge Settings lists (OptionInfo(...).html) as ui_settings_hints.js inserts
// them: a div.settings-comment filled before it is added, bold choice names.
els.late = info("(in megapixels; only affect <b>X/Y/Z Plot</b>)");
app.appendChild(els.late);
const forgeStyles = new El("DIV", { class: "settings-comment" });
forgeStyles.innerHTML =
    "\n<ul style='margin-left: 1.5em'>\n<li><b>Ignore:</b> keep prompt and styles dropdown as it is</li>\n" +
    "<li><b>Approx NN</b>: legacy preview method</li>\n</ul>\n                ";
const forgeEmphasis = new El("DIV", { class: "settings-comment" });
forgeEmphasis.innerHTML =
    "\n        <ul style='margin-left: 1.5em'><li>\n            " +
    "<b>None</b>: disable Emphasis and treat parentheses as literal characters</li><li>" +
    "<b>No norm</b>: implementation without normalization (for SD1/SDXL only)\n        </li></ul>\n            ";
[forgeStyles, forgeEmphasis].forEach((e) => writes.delete(e));
pending.splice(pending.length - 2);
[els.forgeStyles, els.forgePreview] = forgeStyles.children[0].children;
[els.forgeNone, els.forgeNoNorm] = forgeEmphasis.children[0].children;
// Metadata Removal's message after its Image Browser button, as Gradio writes
// it in the gr.HTML wrapper.
els.metadataDone = new El("DIV", { style: "padding:10px 12px" });
els.metadataDone.innerHTML = "<b>Done.</b> Metadata removed (original overwritten).";
writes.delete(els.metadataDone);
pending.pop();
app.appendChild(new El("DIV", { class: "prose" }, [els.metadataDone]));
app.appendChild(forgeStyles);
app.appendChild(forgeEmphasis);
flush();
report("late");

// Step 3: another full pass over everything: nothing may change twice.
uiUpdate.forEach((cb) => cb([{ type: "childList", target: app, addedNodes: [app] }]));
flush();
report("again");

// Step 4: many nodes added in one batch, as when Gradio mounts a tab: the
// time of the extension's callbacks only, in milliseconds.
const flood = [];
for (let i = 0; i < 5000; i++) {
    const d = new El("DIV");
    d.appendChild(new Text("row " + i), true);
    app.appendChild(d, true);
    flood.push({ type: "childList", target: app, addedNodes: [d] });
}
const t0 = process.hrtime.bigint();
uiUpdate.forEach((cb) => cb(flood));
console.log(JSON.stringify({ step: "flood", nodes: flood.length, ms: Number(process.hrtime.bigint() - t0) / 1e6 }));

// Step 5: many spans added one by one to the same element: how many times the
// extension reads the whole text of that element.
let reads = 0;
class Counted extends El {
    get textContent() {
        reads++;
        return super.textContent;
    }
}
const list = new Counted("DIV");
app.appendChild(list, true);
const spans = [];
for (let i = 0; i < 2000; i++) {
    const s = new El("SPAN", {}, [new Text("word " + i)]);
    list.appendChild(s, true);
    spans.push({ type: "childList", target: list, addedNodes: [s] });
}
uiUpdate.forEach((cb) => cb(spans));
console.log(JSON.stringify({ step: "spans", nodes: spans.length, reads }));
