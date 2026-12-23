// Make hints.js tooltip lookup survive label translation.
//
// hints.js builds a `titles` dict keyed by the *English* UI label
// (e.g. titles["Sampling Method"] = "The algorithm used to refine
// each step of the image"). At runtime `updateTooltip(el)` reads
// `el.textContent` and indexes into `titles` to find the tooltip.
//
// localization.js, however, replaces `el.textContent` with the
// translated label *before* hints.js gets a chance to look it up —
// so the index miss leaves the element with no tooltip on every
// non-English locale.
//
// This script runs after hints.js (the WebUI loads its core javascript/
// files before any extension's scripts) and augments `titles` with the
// translated variant of every key, pointing at the same tooltip:
//
//     titles["Sampling Method"]    = "The algorithm used..."   (already there)
//     titles["Metodo di Sampling"] = "The algorithm used..."   (added by us)
//
// updateTooltip() then resolves the tooltip even when the visible
// text is translated. The Italian tooltip itself is still produced
// by the existing `localization[titles[text]]` chain inside hints.js,
// no further changes needed.
//
// Idempotent. Re-runs cheaply if window.localization is repopulated
// after a restart_reload — the new translated keys just overwrite
// the previous ones with the same value.
//
// Second part: tooltips nested in inserted HTML.
//
// localization.js translates the title attribute only of the node a
// mutation adds (and of gradioApp() itself at load), then walks only the
// TEXT nodes under it. HTML that the hosts insert as one block (the Forge
// canvas toolbar, the Extra Networks pane and card buttons, the image
// viewer, the VRAM usage line, the Extensions table) therefore kept its
// nested titles in English although they are dictionary keys.
//
// This part adds an onUiUpdate callback (the WebUI's own childList hook)
// that translates the title of every element BELOW each added node, when
// the title is exactly a key, using the WebUI's own window.localization.
// The placeholders of those elements too, for the same reason: Forge's JSON
// Builder page (Extra Networks) is inserted as one block of inputs.
// The added node itself stays localization.js's job. A pass over the
// document at DOMContentLoaded also covers the image viewer, which lives
// outside gradioApp(). The Extra Networks sort button changes its title
// later on the same node ("Sort ascending" / "Sort descending"), which a
// childList hook never sees: a MutationObserver on the title attribute
// only, under gradioApp(), translates such changes the same way.
//
// Never loops and never translates twice: a title or placeholder is written
// only when the current value is a key, its translation differs and is not
// itself another key, and the value is not the one this script last wrote
// on that node (el._ldTitle / el._ldPlaceholder), so the attribute change
// caused by the write is ignored. _ldPlaceholder is also the mark that
// adetailer_ordinal_i18n.js writes: keep the two names in step. aria-label is
// left alone, as localization.js does. No Gradio event listener; nothing
// happens when no language is selected (empty dictionary).

(function () {
    "use strict";

    const MAX_WAIT_MS = 10000;
    const POLL_MS = 100;
    let elapsed = 0;

    function attempt() {
        // hints.js declares `const titles` at top-level script scope, so it
        // is reachable from this sibling classic script.
        const dict = typeof titles !== "undefined" ? titles : null;
        const loc = window.localization;

        if (!dict || !loc || Object.keys(loc).length === 0) {
            elapsed += POLL_MS;
            if (elapsed >= MAX_WAIT_MS) return;
            setTimeout(attempt, POLL_MS);
            return;
        }

        let added = 0;
        // Snapshot the original English keys before we start mutating, so we
        // never feed a previously-added translated key back through the loop.
        const englishKeys = Object.keys(dict);
        for (const englishLabel of englishKeys) {
            const translatedLabel = loc[englishLabel];
            if (!translatedLabel) continue;
            if (translatedLabel === englishLabel) continue;
            if (dict[translatedLabel]) continue;
            dict[translatedLabel] = dict[englishLabel];
            added++;
        }

        if (added > 0) {
            console.info(
                "[forge i18n] augmented hints.js titles with " +
                    added +
                    " localized label aliases",
            );
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", attempt, { once: true });
    } else {
        attempt();
    }
})();

(function () {
    "use strict";

    var has = Object.prototype.hasOwnProperty;

    // window.localization, or null when no language is selected.
    function dict() {
        var d = window.localization;
        if (!d) return null;
        for (var k in d) {
            if (has.call(d, k)) return d;
        }
        return null;
    }

    // The last value this script wrote on a node, per attribute.
    var MARKS = { title: "_ldTitle", placeholder: "_ldPlaceholder" };

    // The title or placeholder attribute of el, when its text is a key.
    function translateAttr(el, loc, attr) {
        if (!el || el.nodeType !== 1 || typeof el.getAttribute !== "function") return;
        var value = el.getAttribute(attr);
        var mark = MARKS[attr];
        if (!mark) return;
        if (!value || value === el[mark]) return;
        // Keys never have outer whitespace; some host titles do.
        var key = value.trim();
        if (!key || !has.call(loc, key)) return;
        var tl = loc[key];
        if (typeof tl !== "string" || !tl || tl === key) return;
        // A translation that is itself another key would change again.
        if (has.call(loc, tl) && loc[tl] !== tl) return;
        el[mark] = tl;
        el.setAttribute(attr, tl);
    }

    function translateTitle(el, loc) {
        translateAttr(el, loc, "title");
    }

    // Titles and placeholders of the elements below root (root itself
    // excluded): the hosts translate only those of the node they add.
    function translateBelow(root, loc) {
        if (!root || typeof root.querySelectorAll !== "function") return;
        var els = root.querySelectorAll("[title]");
        for (var i = 0; i < els.length; i++) translateTitle(els[i], loc);
        var holders = root.querySelectorAll("[placeholder]");
        for (var j = 0; j < holders.length; j++) translateAttr(holders[j], loc, "placeholder");
    }

    if (typeof onUiUpdate === "function") {
        onUiUpdate(function (mutations) {
            var loc = dict();
            if (!loc || !mutations) return;
            for (var i = 0; i < mutations.length; i++) {
                var added = mutations[i].addedNodes || [];
                for (var j = 0; j < added.length; j++) {
                    if (added[j].nodeType === 1) translateBelow(added[j], loc);
                }
            }
        });
    }

    // A title changed later on a node already in the page.
    function onTitleChange(records) {
        var loc = dict();
        if (!loc) return;
        for (var i = 0; i < records.length; i++) {
            if (records[i].attributeName === "title") translateTitle(records[i].target, loc);
        }
    }

    function start() {
        var loc = dict();
        if (!loc || typeof gradioApp !== "function") return;
        try {
            var app = gradioApp();
            translateBelow(document, loc);
            if (app && app !== document) translateBelow(app, loc);
            if (app && typeof MutationObserver === "function") {
                new MutationObserver(onTitleChange).observe(app, {
                    attributes: true, attributeFilter: ["title"], subtree: true,
                });
            }
        } catch (e) {
            // Never break the page over a tooltip.
        }
    }

    if (typeof document !== "undefined" && document.addEventListener) {
        if (document.readyState === "loading") {
            document.addEventListener("DOMContentLoaded", start, { once: true });
        } else {
            start();
        }
    }
})();

// Third part: help lines split by inline markup.
//
// Forge draws a Settings help line as <span class="info">(text)</span>, and
// many have bold words or a link inside: "(pin to <b>Quicksettings</b> is
// recommended if changed often)". localization.js translates a text node
// only when its whole text is a key, so the markup splits the sentence and
// such a line never translated. The same goes for the SD upscale script's
// <p> block.
//
// Here a key whose markup is only inline formatting (b, strong, i, em, a,
// ins, code, u, abbr, span, br, p) is matched on its text without the tags,
// against the whole text of the element that holds the bold or link. When they
// are the same, the element gets the translation, markup included (the WebUI's
// merged dictionary, local files only). A key that is a whole <p> block
// fills the <p>. An element that holds anything else than inline formatting
// (a checkbox, an input) is never rewritten.
// localization.js may already have translated a bold word on its own: the
// text is matched in that form too.
//
// Runs on the nodes each mutation adds (registered at script load, so
// before localization.js's own callback) and once on the page at
// DOMContentLoaded. Writes only when the text matches a key and the result
// differs from what this script last wrote on that element (el._ldHtml);
// the written text is a translation, so a later pass finds no key and
// leaves it alone. Nothing happens when no language is selected.

(function () {
    "use strict";

    var has = Object.prototype.hasOwnProperty;
    var INLINE = { b: 1, strong: 1, i: 1, em: 1, a: 1, ins: 1, code: 1, u: 1, abbr: 1, span: 1, br: 1, p: 1 };
    var HOLDERS = "b, strong, i, em, a, ins, code, u, abbr";
    // Built once per dictionary: window.localization is set once per page.
    var cache = { loc: null, index: null };
    var pass = 0;

    function dict() {
        var d = window.localization;
        if (!d) return null;
        for (var k in d) {
            if (has.call(d, k)) return d;
        }
        return null;
    }

    function squash(text) {
        return String(text).replace(/\s+/g, " ").trim();
    }

    // The text of an HTML string, entities read, spaces squashed.
    function plain(html) {
        return squash(String(html).replace(/<[^>]*>/g, "")
            .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, "\"")
            .replace(/&#39;/g, "'").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&"));
    }

    // Keys made of inline markup only, with at least one element in them.
    function markupKey(key) {
        var tags = key.match(/<\/?([a-zA-Z][\w-]*)/g);
        if (!tags) return false;
        for (var i = 0; i < tags.length; i++) {
            if (!has.call(INLINE, tags[i].replace(/^<\/?/, "").toLowerCase())) return false;
        }
        return true;
    }

    // The same HTML once localization.js translated its whole text nodes.
    function localized(html, loc) {
        return String(html).split(/(<[^>]*>)/).map(function (part) {
            if (part.charAt(0) === "<") return part;
            var t = part.trim();
            if (t && has.call(loc, t) && typeof loc[t] === "string") return part.replace(t, loc[t]);
            return part;
        }).join("");
    }

    function index(loc) {
        if (cache.loc === loc) return cache.index;
        var idx = {};
        var count = 0;
        for (var k in loc) {
            if (!has.call(loc, k) || k.indexOf("<") < 0 || !markupKey(k)) continue;
            var tl = loc[k];
            if (typeof tl !== "string" || !tl || tl === k) continue;
            var p = plain(k);
            if (!p) continue;
            idx[p] = k;
            var l = plain(localized(k, loc));
            if (!has.call(idx, l)) idx[l] = k;
            count++;
        }
        cache = { loc: loc, index: count ? idx : null };
        return cache.index;
    }

    // "<p ...>inner</p>" -> ["p", "inner"] when one element wraps the whole key.
    function wrapper(html) {
        var m = /^\s*<([a-zA-Z]+)\b[^>]*>([\s\S]*)<\/\1>\s*$/.exec(html);
        if (!m || m[2].indexOf("<" + m[1]) >= 0) return null;
        return [m[1].toUpperCase(), m[2]];
    }

    // Only text and inline formatting below el.
    function onlyInline(el) {
        var kids = el.children || [];
        for (var i = 0; i < kids.length; i++) {
            if (!kids[i].tagName || !has.call(INLINE, kids[i].tagName.toLowerCase())) return false;
            if (!onlyInline(kids[i])) return false;
        }
        return true;
    }

    function translateBlock(el, loc, idx) {
        if (!el || el.nodeType !== 1) return;
        var text = squash(el.textContent || "");
        if (!text || !has.call(idx, text)) return;
        // The deepest element with that text: a child holding all of it goes first.
        var kids = el.children || [];
        for (var i = 0; i < kids.length; i++) {
            if (squash(kids[i].textContent || "") === text) return;
        }
        if (!onlyInline(el)) return;
        var key = idx[text];
        var tl = loc[key];
        var html = tl;
        var wk = wrapper(key);
        if (wk) {
            var wt = wrapper(tl);
            if (el.tagName === wk[0] && wt && wt[0] === wk[0]) {
                html = wt[1];
            } else {
                // The block's wrapper must be the element itself.
                return;
            }
        }
        if (has.call(idx, plain(html))) return; // a translation that is itself a key would loop
        if (el.innerHTML === el._ldHtml) return;
        // The tooltip of a <span> is data of the host (ImageStitch's list of
        // edit models, which changes with its version): the page's own stays.
        var before = el.querySelectorAll("span");
        el.innerHTML = html;
        var after = el.querySelectorAll("span");
        for (var j = 0; j < after.length && before.length === after.length; j++) {
            var title = before[j].getAttribute("title");
            if (title) after[j].setAttribute("title", title);
        }
        el._ldHtml = el.innerHTML;
    }

    function translateMarkup(root, loc, idx) {
        if (!idx || !root) return;
        pass++;
        var holders = [];
        // A span added on its own is no reason to read its whole parent: pages
        // add them by the thousand (code editors, result lists).
        if (root.nodeType === 1 && root.tagName && root.tagName !== "SPAN" &&
            has.call(INLINE, root.tagName.toLowerCase()) && root.parentElement) {
            holders.push(root);
        }
        if (typeof root.querySelectorAll === "function") {
            var found = root.querySelectorAll(HOLDERS);
            for (var i = 0; i < found.length; i++) holders.push(found[i]);
        }
        for (var j = 0; j < holders.length; j++) {
            var parent = holders[j].parentElement;
            if (!parent || parent._ldPass === pass) continue;
            parent._ldPass = pass;
            translateBlock(parent, loc, idx);
        }
    }

    if (typeof onUiUpdate === "function") {
        onUiUpdate(function (mutations) {
            var loc = dict();
            if (!loc || !mutations) return;
            try {
                var idx = index(loc);
                if (!idx) return;
                for (var i = 0; i < mutations.length; i++) {
                    var added = mutations[i].addedNodes || [];
                    for (var j = 0; j < added.length; j++) {
                        if (added[j].nodeType === 1) translateMarkup(added[j], loc, idx);
                    }
                }
            } catch (e) {
                // Never break the page over a help line.
            }
        });
    }

    function start() {
        var loc = dict();
        if (!loc || typeof gradioApp !== "function") return;
        try {
            var app = gradioApp();
            translateMarkup(app || document, loc, index(loc));
        } catch (e) {
            // Never break the page over a help line.
        }
    }

    if (typeof document !== "undefined" && document.addEventListener) {
        if (document.readyState === "loading") {
            document.addEventListener("DOMContentLoaded", start, { once: true });
        } else {
            start();
        }
    }
})();

// Fourth part: texts with an emoji in them.
//
// localization.js of both hosts skips every text node that holds an emoji
// (re_emoji in canBeTranslated), so a key such as Booru Tags Gacha's
// "🎲 Set [gacha]" button or the Settings label "What directory the [📂]
// button opens" never translated, unless another extension did it.
//
// Here a text node that holds an emoji (the host's own re_emoji) and whose
// trimmed text is exactly a key gets its translation, under the same other
// rules as the host: never in a script, style or textarea, nor in the menu
// entries the host leaves alone (ignore_ids_for_localization). Runs on the
// nodes each mutation adds and once on gradioApp() at DOMContentLoaded.
// Writes only when the translation differs and is not itself a key, so the
// written text is never matched again: a second pass, or ADetailer
// Ultimate's own emoji script doing the same, finds no key and leaves it
// alone. Nothing happens when no language is selected.
//
// The same part translates a text that Gradio rewrites in place: a button
// whose value the server changes (Booru Tags Gacha's "Check sites", then
// "Checking…") gets the new text on the text node already there (Svelte's
// set_data), which adds no node, so neither localization.js nor onUiUpdate
// sees it and the button went back to English. A MutationObserver on
// gradioApp(), limited to text changes, translates such a text when it is
// exactly a key, under the host's rules (no emoji, no number, never in a
// script, style or textarea, nor in the menus the host leaves alone). A text
// that is a translation is never translated again: the change caused by this
// script's own write, or by localization.js, is left alone.
//
// No text is ever translated in an editable area, neither here nor by
// localization.js: it is what the user types, not a label. AUTOMATIC1111's
// "Custom code" script (--allow-code) has a code editor that puts every word
// in its own span and reads the page back, so a translated "None" or "steps"
// changed the code sent to Python. localization.js has no such rule: its
// canBeTranslated is wrapped at script load, before it walks the page.

(function () {
    "use strict";

    var has = Object.prototype.hasOwnProperty;
    var re_emoji = /[\p{Extended_Pictographic}\u{1F3FB}-\u{1F3FF}\u{1F9B0}-\u{1F9B3}]/u;
    var re_num = /^[.\d]+$/;
    // Built once per dictionary: window.localization is set once per page.
    var cache = { loc: null, ok: false };
    var shown = { loc: null, set: null };

    function dict() {
        var d = window.localization;
        if (!d) return null;
        if (cache.loc !== d) {
            var ok = false;
            for (var k in d) {
                if (has.call(d, k)) {
                    ok = true;
                    break;
                }
            }
            cache = { loc: d, ok: ok };
        }
        return cache.ok ? d : null;
    }

    // In a code editor or an editable cell. The attribute, not
    // isContentEditable: it does not depend on the area being shown.
    function editable(node) {
        var area = node.parentElement && node.parentElement.closest("[contenteditable]");
        return !!area && area.getAttribute("contenteditable") !== "false";
    }

    if (typeof canBeTranslated === "function") {
        var hostRule = canBeTranslated;
        canBeTranslated = function (node, text) {
            return hostRule(node, text) && !editable(node);
        };
    }

    // The host's own rules, but for the emoji.
    function allowed(node) {
        var parent = node.parentElement;
        if (!parent || editable(node)) return false;
        var type = parent.nodeName;
        if (type === "SCRIPT" || type === "STYLE" || type === "TEXTAREA") return false;
        if ((type === "OPTION" || type === "SPAN") && typeof ignore_ids_for_localization !== "undefined") {
            var p = node;
            for (var level = 0; level < 4; level++) {
                p = p.parentElement;
                if (!p) break;
                if (ignore_ids_for_localization[p.id] === type) return false;
            }
        }
        return true;
    }

    function translateText(node, loc) {
        var raw = node.textContent;
        if (!raw || !re_emoji.test(raw)) return;
        var key = raw.trim();
        if (!has.call(loc, key)) return;
        var tl = loc[key];
        if (typeof tl !== "string" || !tl || tl === key) return;
        // A translation that is itself another key would change again.
        if (has.call(loc, tl)) return;
        if (!allowed(node)) return;
        node.textContent = tl;
    }

    // Every translation of the dictionary: texts that are already translated.
    function translations(loc) {
        if (shown.loc !== loc) {
            var set = Object.create(null);
            for (var k in loc) {
                if (has.call(loc, k) && typeof loc[k] === "string") set[loc[k]] = true;
            }
            shown = { loc: loc, set: set };
        }
        return shown.set;
    }

    // A text node whose text Gradio changed in place.
    function translateChanged(node, loc) {
        if (!node || node.nodeType !== 3) return;
        var key = (node.textContent || "").trim();
        if (!key || !has.call(loc, key) || translations(loc)[key]) return;
        if (re_num.test(key) || re_emoji.test(key)) return;
        var tl = loc[key];
        if (typeof tl !== "string" || !tl || tl === key || has.call(loc, tl)) return;
        if (!allowed(node)) return;
        // Already shown ("Model:" -> "Model: "): writing it again would
        // queue the same change forever.
        if (node.textContent === tl) return;
        node.textContent = tl;
    }

    function onTextChange(records) {
        var loc = dict();
        if (!loc) return;
        try {
            for (var i = 0; i < records.length; i++) {
                if (records[i].type === "characterData") translateChanged(records[i].target, loc);
            }
        } catch (e) {
            // Never break the page over a label.
        }
    }

    function translateEmoji(root, loc) {
        if (!root) return;
        if (root.nodeType === 3) {
            translateText(root, loc);
            return;
        }
        if (root.nodeType !== 1 && root.nodeType !== 9 && root.nodeType !== 11) return;
        var walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false);
        var n;
        while ((n = walk.nextNode())) translateText(n, loc);
    }

    if (typeof onUiUpdate === "function") {
        onUiUpdate(function (mutations) {
            var loc = dict();
            if (!loc || !mutations) return;
            try {
                for (var i = 0; i < mutations.length; i++) {
                    var added = mutations[i].addedNodes || [];
                    for (var j = 0; j < added.length; j++) translateEmoji(added[j], loc);
                }
            } catch (e) {
                // Never break the page over a label.
            }
        });
    }

    function start() {
        var loc = dict();
        if (!loc || typeof gradioApp !== "function") return;
        try {
            var app = gradioApp();
            translateEmoji(app, loc);
            if (app && typeof MutationObserver === "function") {
                new MutationObserver(onTextChange).observe(app, { characterData: true, subtree: true });
            }
        } catch (e) {
            // Never break the page over a label.
        }
    }

    if (typeof document !== "undefined" && document.addEventListener) {
        if (document.readyState === "loading") {
            document.addEventListener("DOMContentLoaded", start, { once: true });
        } else {
            start();
        }
    }
})();
