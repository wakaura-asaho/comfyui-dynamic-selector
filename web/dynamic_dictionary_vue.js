import { app } from "/scripts/app.js";
import { DYNAMIC_INPUT_PREFIX, DYNAMIC_KEY_PREFIX } from "./ds_common.js";

const dictionary = '.lg-node[data-node-type="DynamicDictionary"]';

function alignKeys(root) {
    const node = app.canvas?.graph?.getNodeById(root.dataset.nodeId);
    const slots = new Map();
    if (node?.comfyClass === "DynamicDictionary" && !root.hasAttribute("data-collapsed")) {
        for (const slot of root.querySelectorAll(".lg-slot--input")) {
            const key = slot.querySelector("[data-slot-key]")?.dataset.slotKey;
            const index = key?.match(/-in-(\d+)$/)?.[1];
            const name = node.inputs[index]?.name;
            if (name?.startsWith(DYNAMIC_INPUT_PREFIX)) {
                slots.set(DYNAMIC_KEY_PREFIX + name.slice(DYNAMIC_INPUT_PREFIX.length), slot);
            }
        }
    }

    // Read layout before writing styles. Local offsets stay constant during zoom and pan.
    const positions = [];
    for (const row of root.querySelectorAll("[data-widget-name]")) {
        if (!row.dataset.widgetName.startsWith(DYNAMIC_KEY_PREFIX)) continue;
        const slot = slots.get(row.dataset.widgetName);
        const valid = slot?.offsetHeight >= 20 && slot.offsetParent === row.offsetParent
            && row.querySelector('[data-part="widget-text-input"]');
        positions.push([row, valid ? slot.offsetTop + slot.offsetHeight / 2 : null]);
    }
    for (const [row, center] of positions) {
        row.toggleAttribute("data-dict-inline", center !== null);
        if (center === null) row.style.removeProperty("--dict-center");
        else row.style.setProperty("--dict-center", center + "px");
    }
}

export function installDictionaryLayout() {
    const css = document.createElement("link");
    css.rel = "stylesheet";
    css.href = new URL("./dynamic_dictionary.css", import.meta.url).href;
    document.head.append(css);

    const resize = new ResizeObserver(entries => {
        for (const { target } of entries) alignKeys(target);
    });
    const canvas = document.getElementById("graph-canvas-container") ?? document.body;
    // Vue can replace the entire node when switching renderers or changing graphs.
    function track(root) {
        if (root.isConnected) {
            resize.observe(root);
            alignKeys(root);
        } else {
            resize.unobserve(root);
        }
    }
    const changes = new MutationObserver(records => {
        const dirty = new Set();
        for (const record of records) {
            const root = record.target.closest(dictionary);
            if (root) dirty.add(root);
            for (const el of [...record.addedNodes, ...record.removedNodes]) {
                if (el.nodeType !== Node.ELEMENT_NODE) continue;
                if (el.matches(dictionary)) dirty.add(el);
                else if (!root) el.querySelectorAll(dictionary).forEach(node => dirty.add(node));
            }
        }
        dirty.forEach(track);
    });
    changes.observe(canvas, {
        subtree: true, childList: true, attributeFilter: ["data-collapsed", "data-slot-key", "data-widget-name"],
    });
    canvas.querySelectorAll(dictionary).forEach(track);
}
