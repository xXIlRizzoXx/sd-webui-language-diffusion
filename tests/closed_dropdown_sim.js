// Runs javascript/closed_dropdown_i18n.js on a tiny fake page (see test_closed_dropdown_js.py).
// usage: node closed_dropdown_sim.js SCRIPT LOCALE.json|none
"use strict";
const fs = require("fs");
const vm = require("vm");
const [script, locale] = process.argv.slice(2);

class HTMLInputElement {
    constructor(value, gradio4) {
        this._value = value;
        this.gradio4 = gradio4;
        this.nodeType = 1;
    }
    get value() { return this._value; }
    set value(v) { this._value = String(v); }
    // Gradio 4 writes role="listbox", Gradio 3 neither role nor type.
    matches(selector) { return selector.includes(this.gradio4 ? "[role='listbox']" : ":not([role]):not([type])"); }
    querySelectorAll() { return []; }
}

class Box {
    constructor(id, value, gradio4) {
        this.nodeType = 1;
        this.attrs = {};
        this.parentElement = { id, parentElement: null };
        this.input = new HTMLInputElement(value, gradio4);
        this.input.parentElement = this;
    }
    hasAttribute(n) { return n in this.attrs; }
    getAttribute(n) { return n in this.attrs ? this.attrs[n] : null; }
    setAttribute(n, v) { this.attrs[n] = v; }
    removeAttribute(n) { delete this.attrs[n]; }
    matches() { return false; }
    querySelectorAll(selector) { return this.input.matches(selector) ? [this.input] : []; }
}

const boxes = {
    gradio4: new Box("a", "None", true),
    gradio3: new Box("b", "None", false),
    picker: new Box("setting_localization", "None", true),
    ignored: new Box("setting_sd_model_checkpoint", "None", true),
    upscaler: new Box("extras_upscaler_1", "None", true),
    styleName: new Box("txt2img_styles_edit_select", "None", true),
    other: new Box("setting_other_localization_file", "None", true),
    file: new Box("c", "my_file.safetensors", true),
};
const late = new Box("d", "None", true);
const listeners = {};
let onUpdate = null;
let onLoaded = null;
const sandbox = {
    HTMLInputElement,
    ignore_ids_for_localization: { setting_sd_model_checkpoint: "OPTION", extras_upscaler_1: "OPTION" },
    localization: locale === "none" ? {} : JSON.parse(fs.readFileSync(locale, "utf8")),
    document: {
        readyState: "loading",
        addEventListener: (name, cb) => { listeners[name] = cb; },
    },
    gradioApp: () => ({ querySelectorAll: (s) => Object.values(boxes).flatMap((b) => b.querySelectorAll(s)) }),
    onUiUpdate: (cb) => { onUpdate = cb; },
    onUiLoaded: (cb) => { onLoaded = cb; },
};
sandbox.window = sandbox;
vm.runInNewContext(fs.readFileSync(script, "utf8"), sandbox);

const state = (step, all) => {
    const out = { step };
    for (const [name, box] of Object.entries(all)) out[name] = [box.input.value, box.getAttribute("data-ld-choice")];
    console.log(JSON.stringify(out));
};
onLoaded();
state("loaded", boxes);
// Gradio assigns the property: no event.
boxes.gradio4.input.value = "Use same checkpoint";
boxes.gradio3.input.value = "Use same checkpoint";
state("picked", boxes);
// The user types: the browser changes the value without the property.
boxes.gradio4.input._value = "Use same checkpointx";
listeners.input({ target: boxes.gradio4.input });
boxes.gradio3.input.value = "my_file.safetensors";
state("typed", boxes);
onUpdate([{ addedNodes: [{ nodeType: 3 }, late] }]);
state("mounted", { late });
