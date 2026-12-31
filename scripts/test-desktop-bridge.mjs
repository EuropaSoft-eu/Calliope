import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const root = fileURLToPath(new URL("../", import.meta.url));
const html = readFileSync(join(root, "Calliope.html"), "utf8");
const scripts = [...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
let scriptCount = 0;
for (const match of scripts) {
  if (match[1].includes("text/markdown") || !match[2].trim()) continue;
  new vm.Script(match[2], { filename: "Calliope.html" });
  scriptCount += 1;
}
assert.equal(scriptCount, 5);

const spriteRule = html.match(/\.icon-sprite\s*\{([^}]*)\}/);
assert.ok(spriteRule, "Style absent pour le sprite d’icônes");
const spriteDeclarations = new Set(
  spriteRule[1].split(";").map(declaration => declaration.trim()).filter(Boolean)
);
for (const declaration of ["position: absolute", "width: 0", "height: 0", "overflow: hidden"]) {
  assert.ok(spriteDeclarations.has(declaration), `Déclaration absente du sprite : ${declaration}`);
}
assert.match(html, /<svg class="icon-sprite" aria-hidden="true">/);

function extractFunction(source, name) {
  const start = source.indexOf(`function ${name}(`);
  assert.notEqual(start, -1, `Fonction absente : ${name}`);
  const bodyStart = source.indexOf("{", start);
  let depth = 0;
  let quote = null;
  let escaped = false;
  let lineComment = false;
  let blockComment = false;
  for (let index = bodyStart; index < source.length; index += 1) {
    const char = source[index];
    const next = source[index + 1];
    if (lineComment) {
      if (char === "\n") lineComment = false;
      continue;
    }
    if (blockComment) {
      if (char === "*" && next === "/") {
        blockComment = false;
        index += 1;
      }
      continue;
    }
    if (quote) {
      if (escaped) escaped = false;
      else if (char === "\\") escaped = true;
      else if (char === quote) quote = null;
      continue;
    }
    if (char === "/" && next === "/") {
      lineComment = true;
      index += 1;
      continue;
    }
    if (char === "/" && next === "*") {
      blockComment = true;
      index += 1;
      continue;
    }
    if (char === "'" || char === '"' || char === "`") {
      quote = char;
      continue;
    }
    if (char === "{") depth += 1;
    if (char === "}") {
      depth -= 1;
      if (depth === 0) return source.slice(start, index + 1);
    }
  }
  throw new Error(`Fonction incomplète : ${name}`);
}

const functionSource = [
  "desktopError",
  "desktopInvoke",
  "openDesktopFile",
  "refreshDesktopFiles",
  "saveDesktopFile",
  "initDesktop"
].map(name => extractFunction(html, name)).join("\n");

const context = {
  window: {},
  state: { dirty: false, name: "Sans titre.md" },
  handle: null,
  desktopPath: null,
  desktopActive: false,
  desktopRefreshing: false,
  desktopRefreshAgain: false,
  ta: { value: "" },
  loaded: null,
  messages: [],
  saves: 0,
  confirm: () => true,
  Promise,
  String
};
context.loadText = (content, name) => {
  context.desktopPath = null;
  context.loaded = { content, name };
  context.state.name = name;
  context.state.dirty = false;
};
context.setDirty = dirty => {
  context.state.dirty = dirty;
};
context.saveDoc = () => {
  context.saves += 1;
};
context.toast = message => {
  context.messages.push(message);
};
vm.createContext(context);
vm.runInContext(functionSource, context);

const flush = async () => {
  for (let index = 0; index < 5; index += 1) {
    await new Promise(resolve => setImmediate(resolve));
  }
};

async function main() {
  context.initDesktop();
  assert.equal(context.desktopActive, false);

  const calls = [];
  let listener = null;
  let pending = {
    files: [{ path: "/tmp/a.md", name: "a.md", content: "# A" }],
    errors: []
  };
  context.window.__TAURI__ = {
    core: {
      invoke: (command, args) => {
        calls.push({ command, args });
        if (command === "take_pending_files") {
          const result = pending;
          pending = { files: [], errors: [] };
          return Promise.resolve(result);
        }
        if (command === "open_desktop_file") return Promise.resolve();
        if (command === "save_desktop_file") {
          return Promise.resolve({ path: args.path, name: args.path.split("/").pop() });
        }
        if (command === "save_desktop_file_as") {
          return Promise.resolve({ path: "/tmp/c.md", name: "c.md" });
        }
        return Promise.reject(new Error(`Commande inconnue : ${command}`));
      }
    },
    event: {
      listen: (name, callback) => {
        assert.equal(name, "calliope://files-pending");
        listener = callback;
        return Promise.resolve(() => {});
      }
    }
  };

  context.initDesktop();
  await flush();
  assert.equal(context.desktopActive, true);
  assert.equal(context.loaded.name, "a.md");
  assert.equal(context.desktopPath, "/tmp/a.md");
  assert.equal(typeof listener, "function");

  const fileB = { path: "/tmp/b.md", name: "b.md", content: "# B" };
  context.state.dirty = true;
  context.confirm = () => false;
  context.openDesktopFile(fileB, false);
  assert.equal(context.loaded.name, "a.md");
  assert.equal(context.desktopPath, "/tmp/a.md");

  context.confirm = () => true;
  context.openDesktopFile(fileB, false);
  assert.equal(context.loaded.name, "b.md");
  assert.equal(context.desktopPath, "/tmp/b.md");

  context.ta.value = "# Nouveau";
  context.state.dirty = true;
  context.saveDesktopFile("b.md");
  await flush();
  const saveCall = calls.findLast(call => call.command === "save_desktop_file");
  assert.equal(saveCall.args.path, "/tmp/b.md");
  assert.equal(saveCall.args.content, "# Nouveau");
  assert.equal(context.state.dirty, false);
  assert.equal(context.desktopPath, "/tmp/b.md");

  context.desktopPath = null;
  context.saveDesktopFile("b.md");
  await flush();
  const saveAsCall = calls.findLast(call => call.command === "save_desktop_file_as");
  assert.equal(saveAsCall.args.defaultName, "b.md");
  assert.equal(saveAsCall.args.content, "# Nouveau");
  assert.equal(context.desktopPath, "/tmp/c.md");
  assert.equal(context.state.name, "c.md");

  pending = {
    files: [
      { path: "/tmp/a.md", name: "a.md", content: "# A" },
      fileB
    ],
    errors: []
  };
  context.state.dirty = false;
  let confirmations = 0;
  context.confirm = () => {
    confirmations += 1;
    return true;
  };
  listener();
  await flush();
  assert.equal(confirmations, 1);
  assert.equal(context.loaded.name, "b.md");

  console.log("Test desktop : OK — syntaxe, sprite d’icônes, mode navigateur, ouverture, confirmations et sauvegardes.");
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
