// Runs javascript/hints_i18n_patch.js on a tiny fake DOM that understands
// innerHTML, with a stand-in for the WebUI's localization.js (it translates
// a text node only when its whole trimmed text is a key), and prints the
// innerHTML of every test element after each step, one JSON object per step.
// usage: node markup_sim.js <patch.js> <locale.json>
//
// The page has: a Settings help line "(… <b>…</b> …)" as Forge draws it
// (span.info), the same line inserted after load, a help line whose bold
// word the WebUI already translated on its own, the SD upscale <p> block in
// its gr.HTML wrapper, the A1111 help line with a link (div.settings-comment
// > span.info), the Forge Settings note in bold (OptionHTML, a gr.HTML
// wrapper), and two lines that must stay as they are (bold text that is no
// key, and a plain text node that is a key).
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
    plain: new El("SPAN", {}, [new Text("Width")]),
    // A help line text inside a label that also holds a checkbox: never rewritten.
    boxed: new El("LABEL"),
};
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
const comment = new El("DIV", { class: "settings-comment" }, [els.gallery]);
Object.entries(els).forEach(([k, e]) => app.appendChild(k === "gallery" ? comment : e, true));
els.upscaleP = els.upscaleWrap.children[0];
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
// The WebUI's localization.js: whole text nodes only, never across tags.
function localizeTextNodes(root) {
    const w = document.createTreeWalker(root);
    for (let n; (n = w.nextNode()); ) {
        const t = n.textContent.trim();
        if (t && window.localization[t] !== undefined) n.textContent = n.textContent.replace(t, window.localization[t]);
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

// Step 2: a help line inserted after load (Settings drawn later).
els.late = info("(in megapixels; only affect <b>X/Y/Z Plot</b>)");
app.appendChild(els.late);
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
