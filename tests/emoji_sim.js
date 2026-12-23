// Runs the WebUI's localization.js and javascript/hints_i18n_patch.js on a
// tiny fake DOM, with or without ADetailer Ultimate's emoji script, and prints
// the text of every test node after each step, one JSON object per step.
// usage: node emoji_sim.js <patch.js> <locale.json | "none"> <localization.js | "stub"> <emoji-script.js | "stub" | "none">
//
// Both hosts' localization.js skip every text node that holds an emoji
// (re_emoji in canBeTranslated). "stub" stands in for it when the host is not
// available: whole trimmed text nodes only, emoji, number, script, style and
// textarea text skipped. The emoji script of ADetailer Ultimate is the other
// translator of those nodes; "stub" stands in for it the same way.
"use strict";
const fs = require("fs");
const vm = require("vm");

const [patchPath, localePath, hostPath, emojiPath] = process.argv.slice(2);
const dict = localePath === "none" ? {} : JSON.parse(fs.readFileSync(localePath, "utf8"));

const HOST_STUB = `
var ignore_ids_for_localization = { txt2img_styles: "OPTION" };
var re_emoji = /[\\p{Extended_Pictographic}\\u{1F3FB}-\\u{1F3FF}\\u{1F9B0}-\\u{1F9B3}]/u;
function hasLocalization() { return window.localization && Object.keys(window.localization).length > 0; }
function canBeTranslated(node, text) {
    if (!text || !node.parentElement || /^(SCRIPT|STYLE|TEXTAREA)$/.test(node.parentElement.nodeName)) return false;
    return !/^[.\\d]+$/.test(text) && !re_emoji.test(text);
}
function processTextNode(node) {
    var text = node.textContent.trim();
    if (!canBeTranslated(node, text)) return;
    if (localization[text] !== undefined) node.textContent = localization[text];
}
function processNode(node) {
    if (node.nodeType == 3) return processTextNode(node);
    var walk = document.createTreeWalker(node, NodeFilter.SHOW_TEXT, null, false), n;
    while ((n = walk.nextNode())) processTextNode(n);
}
document.addEventListener("DOMContentLoaded", function () {
    if (!hasLocalization()) return;
    onUiUpdate(function (m) { m.forEach(function (r) { r.addedNodes.forEach(processNode); }); });
    processNode(gradioApp());
});
`;

const EMOJI_STUB = `
(function () {
    var re_emoji = /[\\p{Extended_Pictographic}\\u{1F3FB}-\\u{1F3FF}\\u{1F9B0}-\\u{1F9B3}]/u;
    function walk(root) {
        var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false), n;
        while ((n = w.nextNode())) {
            var t = n.textContent.trim();
            if (t && re_emoji.test(t) && window.localization[t] !== undefined && window.localization[t] !== t) {
                n.textContent = window.localization[t];
            }
        }
    }
    document.addEventListener("DOMContentLoaded", function () {
        if (!window.localization || Object.keys(window.localization).length === 0) return;
        walk(document.body);
        new MutationObserver(function (ms) {
            ms.forEach(function (m) { (m.addedNodes || []).forEach(function (a) { if (a.nodeType === 1) walk(a); }); });
        }).observe(document.body, { childList: true, subtree: true });
    });
})();
`;

// ── fake DOM ────────────────────────────────────────────────────────────
const pending = []; // mutation records not delivered yet
const writes = new Map(); // text node -> number of writes
let observedRoot = null; // script.js's childList observer starts at DOMContentLoaded

function inside(node, root) {
    for (let n = node; n; n = n.parentElement) if (n === root) return true;
    return false;
}

class Text {
    constructor(text) {
        this.nodeType = 3;
        this.nodeName = "#text";
        this._text = text;
        this.parentElement = null;
    }
    get textContent() {
        return this._text;
    }
    set textContent(v) {
        this._text = String(v);
        writes.set(this, (writes.get(this) || 0) + 1);
        pending.push({ type: "characterData", target: this, addedNodes: [] });
    }
    // Gradio's own update of a text already on the page (Svelte's set_data):
    // the same record, not counted as a translation.
    set data(v) {
        this._text = String(v);
        pending.push({ type: "characterData", target: this, addedNodes: [] });
    }
}

function matcher(sel) {
    const parts = sel.split(",").map((s) => s.trim());
    const tests = parts.map((p) => {
        const m = /^([a-zA-Z-]*)(?:\[([\w-]+)(?:(\*?=)"([^"]*)")?\])?$/.exec(p);
        if (!m) throw new Error("unsupported selector " + p);
        return (el) => {
            if (m[1] && el.nodeName !== m[1].toUpperCase()) return false;
            if (!m[2]) return true;
            const v = el.getAttribute(m[2]);
            if (v === null) return false;
            if (m[3] === "=") return v === m[4];
            if (m[3] === "*=") return v.indexOf(m[4]) >= 0;
            return true;
        };
    });
    return (el) => tests.some((t) => t(el));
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
    get id() {
        return this.attrs.id || "";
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
    // Inherited, as in the browser (a code editor's lines).
    get isContentEditable() {
        if ("contenteditable" in this.attrs) return this.attrs.contenteditable !== "false";
        return this.parentElement ? this.parentElement.isContentEditable : false;
    }
    get textContent() {
        return this.childNodes.map((c) => c.textContent).join("");
    }
    get innerHTML() {
        return this.childNodes.map((c) => (c.nodeType === 3 ? c.textContent : "<" + c.nodeName.toLowerCase() + ">" + c.innerHTML)).join("");
    }
    getAttribute(n) {
        return n in this.attrs ? this.attrs[n] : null;
    }
    setAttribute(n, v) {
        this.attrs[n] = String(v);
    }
    closest(sel) {
        const hit = matcher(sel);
        for (let e = this; e; e = e.parentElement) if (hit(e)) return e;
        return null;
    }
    appendChild(child, quiet) {
        child.parentElement = this;
        this.childNodes.push(child);
        if (!quiet) pending.push({ type: "childList", target: this, addedNodes: [child] });
        return child;
    }
    querySelectorAll(sel) {
        const hit = matcher(sel);
        const out = [];
        const walk = (e) =>
            e.children.forEach((c) => {
                if (hit(c)) out.push(c);
                walk(c);
            });
        walk(this);
        return out;
    }
    querySelector(sel) {
        return this.querySelectorAll(sel)[0] || null;
    }
}

const html = new El("HTML");
const body = html.appendChild(new El("BODY"), true);
const app = body.appendChild(new El("GRADIO-APP"), true);

const docListeners = [];
const document = {
    readyState: "loading",
    body,
    activeElement: null,
    addEventListener: (type, cb) => docListeners.push({ type, cb }),
    querySelectorAll: (sel) => html.querySelectorAll(sel),
    getElementById: (id) => html.querySelectorAll("[id]").find((e) => e.id === id) || null,
    createTreeWalker(root) {
        const nodes = [];
        const walk = (e) =>
            e.childNodes.forEach((c) => {
                if (c.nodeType === 3) nodes.push(c);
                else walk(c);
            });
        if (root.nodeType === 3) nodes.push(root);
        else walk(root);
        let i = 0;
        return { nextNode: () => (i < nodes.length ? nodes[i++] : null) };
    },
};

const observers = [];
class FakeMutationObserver {
    constructor(cb) {
        this.cb = cb;
        this.targets = [];
        observers.push(this);
    }
    observe(target, options) {
        this.targets.push({ target, options });
    }
}

const uiUpdateCallbacks = [];
const ctx = {
    document,
    NodeFilter: { SHOW_TEXT: 4 },
    MutationObserver: FakeMutationObserver,
    localization: dict,
    gradio_config: { components: [] },
    titles: {},
    setTimeout: () => 0,
    requestAnimationFrame: () => 0,
    gradioApp: () => app,
    onUiUpdate: (cb) => uiUpdateCallbacks.push(cb),
    console,
};
ctx.window = ctx;
vm.createContext(ctx);

// Delivers the queued records like the browser: script.js's childList
// observer (gradioApp subtree) calls the onUiUpdate callbacks, the other
// observers get what they asked for under their root. Returns the number of
// rounds until nothing is queued any more.
function flush() {
    let rounds = 0;
    while (pending.length) {
        if (++rounds > 20) throw new Error("mutation loop");
        const batch = pending.splice(0);
        const childList = batch.filter((r) => r.type === "childList" && observedRoot && inside(r.target, observedRoot));
        if (childList.length) uiUpdateCallbacks.forEach((cb) => cb(childList));
        for (const o of observers) {
            for (const t of o.targets) {
                const recs = batch.filter((r) => (r.type === "childList" ? t.options.childList : r.type === "characterData" && t.options.characterData) && inside(r.target, t.target));
                if (recs.length) o.cb(recs, o);
            }
        }
    }
    return rounds;
}

// Load order of the WebUI: script.js, the core javascript/ files
// (localization.js), then the extensions' scripts (adetailer before
// sd-webui-language-diffusion, by folder name).
docListeners.push({ type: "DOMContentLoaded", cb: () => (observedRoot = app) });
vm.runInContext(hostPath === "stub" ? HOST_STUB : fs.readFileSync(hostPath, "utf8"), ctx);
if (emojiPath !== "none") vm.runInContext(emojiPath === "stub" ? EMOJI_STUB : fs.readFileSync(emojiPath, "utf8"), ctx);
vm.runInContext(fs.readFileSync(patchPath, "utf8"), ctx);

// ── the page ────────────────────────────────────────────────────────────
const t = {};
const text = (name, value) => (t[name] = new Text(value));

// Present at load: Booru Tags Gacha's buttons and checkbox label, Settings
// labels with an emoji in them, a plain label, emoji text that is no key,
// a prompt box and a style menu entry (never translated by the host), a
// number, a text that is no key in the shipped files, a code editor line
// (contenteditable), and a code editor that puts every word in its own span
// (AUTOMATIC1111's "Custom code" script), with a widget the user cannot edit.
const booru = new El("DIV", {}, [
    new El("BUTTON", {}, [text("setGacha", "🎲 Set [gacha]")]),
    new El("BUTTON", {}, [text("replace", "🔄 Replace Prompt")]),
    new El("BUTTON", {}, [text("favorite", " ⭐ Favorite ")]),
    new El("LABEL", {}, [new El("INPUT", { type: "checkbox" }), new El("SPAN", {}, [text("autoGacha", "⚡ Auto-Gacha on Generate")])]),
    new El("BUTTON", {}, [text("checkSites", "Check sites")]),
]);
const settings = new El("DIV", {}, [
    new El("SPAN", {}, [text("folder", "What directory the [📂] button opens")]),
    new El("SPAN", {}, [text("upscale", "When using the [✨] button, insert the upscaled image to the gallery")]),
    new El("SPAN", {}, [text("pasteGuard", 'Block "Read generation parameters" (↙️) when the negative prompt is not empty')]),
    new El("SPAN", {}, [text("width", "Width")]),
    new El("SPAN", {}, [text("noKey", "🎲 my own button")]),
    new El("SPAN", {}, [text("loop", "🎲 Loop A")]),
    new El("SPAN", {}, [text("number", "7")]),
    new El("SPAN", {}, [text("chain", "Foo")]),
]);
const prompt = new El("TEXTAREA", {}, [text("prompt", "🎲 Set [gacha]")]);
const styles = new El("DIV", { id: "txt2img_styles" }, [new El("SELECT", {}, [new El("OPTION", {}, [text("style", "⭐ Favorite")])])]);
const editor = new El("DIV", { contenteditable: "true" }, [new El("DIV", {}, [text("editable", "my line")])]);
const codeEditor = (prefix) =>
    new El("DIV", { contenteditable: "true" }, [
        new El("DIV", {}, [
            new El("SPAN", {}, [text(prefix + "Word", "None")]),
            new El("SPAN", {}, [text(prefix + "Emoji", "🎲 Set [gacha]")]),
            new El("SPAN", { contenteditable: "false" }, [text(prefix + "Widget", "None")]),
        ]),
    ]);
const code = codeEditor("code");
const plain = new El("SPAN", {}, [text("plain", "None")]);
// A row of a LoRA's metadata table: a key whose translation may be the key
// itself plus a space.
const meta = new El("TABLE", {}, [new El("TR", {}, [new El("TH", {}, [text("model", "Model:")])])]);
[booru, settings, prompt, styles, editor, code, plain, meta].forEach((b) => app.appendChild(b, true));

function snapshot(step, extra) {
    const out = { step };
    for (const [name, node] of Object.entries(t)) out[name] = node.textContent;
    out.writes = Object.fromEntries(Object.entries(t).map(([k, n]) => [k, writes.get(n) || 0]));
    console.log(JSON.stringify(Object.assign(out, extra || {})));
}

// Step 1: page load (DOMContentLoaded callbacks in load order).
docListeners.filter((l) => l.type === "DOMContentLoaded").forEach((l) => l.cb());
document.readyState = "complete";
let rounds = flush();
snapshot("loaded", { rounds });

// Step 2: a block inserted later (a tab or accordion that Gradio mounts).
const late = new El("DIV", {}, [
    new El("BUTTON", {}, [text("lateAppend", "➕ Append Prompt")]),
    new El("SPAN", {}, [text("lateWidth", "Width")]),
]);
app.appendChild(late);
rounds = flush();
// The code editor of a script the user has just opened, then a line and a
// lone text node added while typing.
app.appendChild(codeEditor("lateCode"));
rounds = Math.max(rounds, flush());
code.appendChild(new El("DIV", {}, [new El("SPAN", {}, [text("typedWord", "None")])]));
code.children[0].children[0].appendChild(text("typedText", "None"));
// An editable table cell: the text sits in the editable element itself.
app.appendChild(new El("TD", { contenteditable: "" }, [text("cell", "None")]));
rounds = Math.max(rounds, flush());
// A text node added on its own (Gradio rewriting a label).
const lone = text("lone", "🔄 Replace Prompt");
booru.children[1].appendChild(lone);
rounds = Math.max(rounds, flush());
snapshot("late", { rounds });

// Step 3: everything reported again: nothing is written twice. The metadata
// row is left out: there the host itself writes "Model: " again (it trims to
// its key).
pending.push({ type: "childList", target: app, addedNodes: [booru, settings, prompt, styles, code, late] });
rounds = flush();
snapshot("again", { rounds });

// Step 4: Gradio rewrites texts already on the page (Svelte's set_data: the
// data of the text node changes, no node is added). Booru Tags Gacha's
// button says "Checking…" while it checks, then "Check sites" again.
t.checkSites.data = "Checking…";
rounds = flush();
snapshot("checking", { rounds });
t.checkSites.data = "Check sites";
// The same change in a text box, a style menu entry, a code editor line, as a
// number, and back to an emoji text.
t.prompt.data = "Check sites";
t.style.data = "Check sites";
t.editable.data = "Width";
t.number.data = "12";
t.setGacha.data = "🎲 Set [gacha]";
t.model.data = "Model:";
rounds = flush();
snapshot("inPlace", { rounds });
