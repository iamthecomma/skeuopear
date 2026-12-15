/*
    Launchpad's arrangement (fedora-mac-desktop, launchpad/): pages of apps and folders.

    In memory a page is an array of entries:
        { kind: "app", id: "org.kde.dolphin.desktop" }
        { kind: "folder", key: "f3", name: "Utilities", items: ["org.kde.konsole.desktop", ...] }
    Saved (Plasmoid.configuration.layout) as JSON: apps as their id, folders as {folder, items}.
    App ids are kicker's favoriteId (the desktop file's storage id).

    SPDX-License-Identifier: GPL-2.0-or-later
*/
.pragma library

var folderSerial = 0;

function newFolder(name, items) {
    return { kind: "folder", key: "f" + (++folderSerial), name: name, items: items };
}

function parse(json) {
    let raw;
    try {
        raw = JSON.parse(json);
    } catch (e) {
        return null;
    }
    if (!raw || !Array.isArray(raw.pages)) {
        return null;
    }
    return raw.pages.map(page => page.map(e => typeof e === "string"
        ? { kind: "app", id: e }
        : newFolder(String(e.folder || ""), (e.items || []).map(String))));
}

// A rebuild (parse) gives every folder a new key, and a new key is a new tile, which fades in from nothing: the folders
// dimmed every time KDE's app list changed (it does, more than once, after a drop). The folders of `pages` take back the
// keys of the same folders in `before`: first the one with the same name and apps, then whichever folder held the same place.
function keepFolderKeys(pages, before) {
    if (!before) {
        return pages;
    }
    const old = [];
    before.forEach((page, p) => page.forEach((e, i) => {
        if (e.kind === "folder") {
            old.push({ e: e, p: p, i: i, sig: e.name + "\n" + e.items.join("\n"), used: false });
        }
    }));
    const fresh = [];
    pages.forEach((page, p) => page.forEach((e, i) => {
        if (e.kind === "folder") {
            fresh.push({ e: e, p: p, i: i, sig: e.name + "\n" + e.items.join("\n") });
        }
    }));
    const left = [];
    for (const f of fresh) {
        const o = old.find(o => !o.used && o.sig === f.sig);
        if (o) {
            o.used = true;
            f.e.key = o.e.key;
        } else {
            left.push(f);
        }
    }
    for (const f of left) {
        const o = old.find(o => !o.used && o.p === f.p && o.i === f.i);
        if (o) {
            o.used = true;
            f.e.key = o.e.key;
        }
    }
    return pages;
}

function serialize(pages) {
    return JSON.stringify({ v: 1, pages: pages.map(page => page.map(e => e.kind === "app"
        ? e.id : { folder: e.name, items: e.items })) });
}

function clone(pages) {
    return pages.map(page => page.map(e => e.kind === "app"
        ? { kind: "app", id: e.id } : { kind: "folder", key: e.key, name: e.name, items: e.items.slice() }));
}

// Every id placed anywhere, top level or in a folder.
function placedIds(pages) {
    const ids = new Set();
    for (const page of pages) {
        for (const e of page) {
            if (e.kind === "app") {
                ids.add(e.id);
            } else {
                e.items.forEach(id => ids.add(id));
            }
        }
    }
    return ids;
}

// No page over perPage (the overflow moves on, as on the Mac), no empty page but one, no
// folder left with a single app (it dissolves into that app), no empty folder.
function normalize(pages, perPage) {
    const out = [];
    let carry = [];
    for (const page of pages) {
        let p = carry.concat(page).map(e => {
            if (e.kind === "folder" && e.items.length === 1) {
                return { kind: "app", id: e.items[0] };
            }
            return e;
        }).filter(e => e.kind === "app" || e.items.length > 0);
        carry = p.length > perPage ? p.splice(perPage) : [];
        if (p.length) {
            out.push(p);
        }
    }
    while (carry.length) {
        out.push(carry.splice(0, perPage));
    }
    return out.length ? out : [[]];
}

// Fresh arrangement: everything by name, Utilities (KDE's System and Utilities categories)
// as a folder at the end of the first page, as Mountain Lion ships it.
function seed(apps, categoryOf, perPage) {
    const utilities = [], rest = [];
    for (const a of apps) {
        const c = categoryOf[a.id] || "";
        (c === "System" || c === "Utilities" ? utilities : rest).push(a.id);
    }
    const entries = rest.map(id => ({ kind: "app", id: id }));
    if (utilities.length > 1) {
        entries.splice(Math.min(perPage - 1, entries.length), 0, newFolder("Utilities", utilities));
    } else {
        utilities.forEach(id => entries.push({ kind: "app", id: id }));
    }
    const pages = [];
    for (let i = 0; i < entries.length; i += perPage) {
        pages.push(entries.slice(i, i + perPage));
    }
    return normalize(pages, perPage);
}

// Bring an arrangement up to date with what is installed: apps that went away are dropped,
// new ones go at the end of the last page (the Mac's habit), hidden ones are left out.
function reconcile(pages, apps, hidden, perPage) {
    const installed = new Set(apps.map(a => a.id));
    const hide = new Set(hidden);
    const keep = id => installed.has(id) && !hide.has(id);
    let out = pages.map(page => page.map(e => e.kind === "app"
        ? e : { kind: "folder", key: e.key, name: e.name, items: e.items.filter(keep) })
        .filter(e => e.kind === "folder" || keep(e.id)));
    const placed = placedIds(out);
    const added = apps.filter(a => !placed.has(a.id) && !hide.has(a.id)).map(a => ({ kind: "app", id: a.id }));
    if (added.length) {
        out[out.length - 1] = out[out.length - 1].concat(added);
    }
    return normalize(out, perPage);
}

// Where entry `key` sits: {page, index}, or null.
function find(pages, key) {
    for (let p = 0; p < pages.length; ++p) {
        const i = pages[p].findIndex(e => entryKey(e) === key);
        if (i >= 0) {
            return { page: p, index: i };
        }
    }
    return null;
}

function entryKey(e) {
    return e.kind === "app" ? "a:" + e.id : "f:" + e.key;
}

// Move entry `key` to page/index; a full page pushes its last entry onto the next page.
function move(pages, key, page, index, perPage) {
    const out = clone(pages);
    const at = find(out, key);
    if (!at) {
        return out;
    }
    const e = out[at.page].splice(at.index, 1)[0];
    while (out.length <= page) {
        out.push([]);
    }
    index = Math.max(0, Math.min(index, out[page].length));
    out[page].splice(index, 0, e);
    // overflow travels forward from the page dropped on, the pages before it stay as they are
    for (let p = page; p < out.length; ++p) {
        if (out[p].length > perPage) {
            if (p + 1 >= out.length) {
                out.push([]);
            }
            out[p + 1].unshift(out[p].pop());
        }
    }
    return out.filter((pg, i) => pg.length || i === 0 || i === page);
}

// Drop entry `key` (an app) onto `targetKey`: into that folder, or a new folder of the two.
function merge(pages, key, targetKey, folderName, perPage) {
    const out = clone(pages);
    const at = find(out, key), to = find(out, targetKey);
    if (!at || !to || key === targetKey) {
        return out;
    }
    const src = out[at.page][at.index];
    if (src.kind !== "app") {
        return out;
    }
    const dst = out[to.page][to.index];
    if (dst.kind === "folder") {
        dst.items.push(src.id);
    } else {
        out[to.page][to.index] = newFolder(folderName, [dst.id, src.id]);
    }
    out[at.page].splice(at.index, 1);
    return normalize(out, perPage);
}

// Take app `id` out of folder `folderKey`, onto `page` (at its end, or at `index`).
function takeOut(pages, folderKey, id, page, index, perPage) {
    const out = clone(pages);
    const at = find(out, "f:" + folderKey);
    if (!at) {
        return out;
    }
    const folder = out[at.page][at.index];
    folder.items = folder.items.filter(x => x !== id);
    while (out.length <= page) {
        out.push([]);
    }
    const i = index === undefined ? out[page].length : Math.min(index, out[page].length);
    out[page].splice(i, 0, { kind: "app", id: id });
    return normalize(out, perPage);
}

function reorderInFolder(pages, folderKey, id, index) {
    const out = clone(pages);
    const at = find(out, "f:" + folderKey);
    if (!at) {
        return out;
    }
    const items = out[at.page][at.index].items;
    const from = items.indexOf(id);
    if (from < 0) {
        return out;
    }
    items.splice(from, 1);
    items.splice(Math.max(0, Math.min(index, items.length)), 0, id);
    return out;
}

function renameFolder(pages, folderKey, name) {
    const out = clone(pages);
    const at = find(out, "f:" + folderKey);
    if (at) {
        out[at.page][at.index].name = name;
    }
    return out;
}

function remove(pages, id, perPage) {
    const out = clone(pages).map(page => page.map(e => e.kind === "app"
        ? e : { kind: "folder", key: e.key, name: e.name, items: e.items.filter(x => x !== id) })
        .filter(e => e.kind === "folder" || e.id !== id));
    return normalize(out, perPage);
}
