/* Language Diffusion: show the choice of a closed dropdown translated.
 *
 * The open list of a Gradio dropdown is made of text nodes, which the WebUI's
 * localization.js translates. The closed box is an <input> whose VALUE is the
 * chosen text: nothing translates it, and it must stay in English, because
 * Gradio compares it with the choices and some extensions read it back (Agent
 * Scheduler, for example).
 *
 * So the value is never touched here. The box of a choice that is a key gets
 * the translation in an attribute (data-ld-choice) and style.css draws it over
 * the input with a pseudo-element, hiding the input's own text while the box
 * is not focused. No node is added and no text changes: whoever reads
 * input.value or textContent gets what Gradio wrote.
 *
 * Svelte writes the value with a plain property assignment, which fires no
 * event and changes no attribute. Each dropdown input therefore gets its own
 * `value` property that calls the browser's one and then updates the
 * attribute. What the user types does not go through it, but typing needs the
 * focus, and the DOM events below read the box again.
 *
 * Left alone: the language picker (its own names and flags) and the menus
 * whose choices are names of the user's files or styles: the ids listed in
 * localization.js, except those whose list starts with the host's own "None",
 * shown translated, and the name box of the styles editor.
 * No-op when no language is selected.
 */
(function () {
    "use strict";

    var has = Object.prototype.hasOwnProperty;
    var WITH_NONE = { extras_upscaler_1: 1, extras_upscaler_2: 1, setting_sd_hypernetwork: 1 };
    var ATTR = "data-ld-choice";
    // Gradio 4: role="listbox". Gradio 3: neither role nor type.
    var INPUTS = ".secondary-wrap > input[role='listbox'], .secondary-wrap > input.border-none:not([role]):not([type])";
    var native = typeof HTMLInputElement === "function"
        ? Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value") : null;
    if (!native || !native.get || !native.set) return;

    var seenDict = null;
    var seenFull = false;
    function dict() {
        var d = window.localization;
        if (!d) return null;
        if (d !== seenDict) {
            seenDict = d;
            seenFull = false;
            for (var k in d) {
                if (has.call(d, k)) {
                    seenFull = true;
                    break;
                }
            }
        }
        return seenFull ? d : null;
    }

    function skipped(input) {
        var ids = typeof ignore_ids_for_localization !== "undefined" ? ignore_ids_for_localization : {};
        for (var el = input.parentElement; el; el = el.parentElement) {
            if (!el.id) continue;
            if (el.id === "setting_localization" || /_styles_edit_select$/.test(el.id)) return true;
            if (has.call(ids, el.id) && !has.call(WITH_NONE, el.id)) return true;
        }
        return false;
    }

    function show(input) {
        var box = input.parentElement;
        if (!box) return;
        var loc = dict();
        var value = native.get.call(input);
        var key = value ? value.trim() : "";
        var tl = loc && key && has.call(loc, key) ? loc[key] : null;
        if (typeof tl !== "string" || !tl || tl === key) {
            if (box.hasAttribute(ATTR)) box.removeAttribute(ATTR);
        } else if (box.getAttribute(ATTR) !== tl) {
            box.setAttribute(ATTR, tl);
        }
    }

    function bind(input) {
        if (input._ldChoice || skipped(input)) return;
        input._ldChoice = true;
        try {
            Object.defineProperty(input, "value", {
                configurable: true,
                enumerable: true,
                get: function () {
                    return native.get.call(this);
                },
                set: function (v) {
                    native.set.call(this, v);
                    show(this);
                },
            });
        } catch (e) {
            // Another script owns the property: the events below still work.
        }
        show(input);
    }

    function bindBelow(root) {
        if (!root || typeof root.querySelectorAll !== "function") return;
        var inputs = root.querySelectorAll(INPUTS);
        for (var i = 0; i < inputs.length; i++) bind(inputs[i]);
        if (root.nodeType === 1 && root.matches(INPUTS)) bind(root);
    }

    if (typeof onUiUpdate === "function") {
        onUiUpdate(function (mutations) {
            if (!dict() || !mutations) return;
            for (var i = 0; i < mutations.length; i++) {
                var added = mutations[i].addedNodes || [];
                for (var j = 0; j < added.length; j++) {
                    if (added[j].nodeType === 1) bindBelow(added[j]);
                }
            }
        });
    }

    function start() {
        if (!dict() || typeof gradioApp !== "function") return;
        bindBelow(gradioApp());
    }

    ["input", "change", "focusout"].forEach(function (name) {
        document.addEventListener(name, function (e) {
            if (e.target && e.target._ldChoice) show(e.target);
        }, true);
    });

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", start, { once: true });
    } else {
        start();
    }
    if (typeof onUiLoaded === "function") onUiLoaded(start);
})();
