#!/usr/bin/env node
// Keeps the two front pages of a repository equal: README.md (English) and docs/guide.de.md (German).
//
//   node readme-pair.mjs [--root <repo>] [--staged]
//
// Compares badges (same targets, same order), videos and their cards, links, pictures, sections and list lengths.
// --staged also refuses a commit that changes only one of the two, or a picture without its German twin. A change
// that truly concerns one language only: README_PAIR_ONE_LANGUAGE=1 git commit ... (the comparison still runs).
// Exit 0 = equal, 1 = problems, one per line. No dependencies.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join, posix } from "node:path";

const args = process.argv.slice(2);
const root = args.includes("--root") ? args[args.indexOf("--root") + 1] : process.cwd();
const EN = "README.md";
const DE = "docs/guide.de.md";
// English section -> its German name. A new README section needs its pair here and in the German page.
const SECTIONS = {
  Install: "Installieren",
  "Quick start": "Schnellstart",
  Guide: "Anleitung",
  "What the Bridge adds": "Was die Bridge dazugibt",
  "Without Home Assistant": "Ohne Home Assistant",
  "Good to know": "Gut zu wissen",
  Videos: "Videos",
  "Help and support": "Hilfe und Unterstützung",
  License: "Lizenz",
};

const problems = [];
for (const f of [EN, DE]) if (!existsSync(join(root, f))) problems.push(`${f} is missing`);
if (problems.length) finish();

const load = (f) => readFileSync(join(root, f), "utf8").replace(/```[\s\S]*?```/g, "");
const en = load(EN);
const de = load(DE);

/** A link as a path from the repository root, or as it is; an anchor inside the page becomes "#". */
function target(url, doc) {
  const path = url
    .replace(/^https:\/\/github\.com\/[^/]+\/[^/]+\/(?:blob|raw)\/(?:main|master)\//, "/")
    .replace(/^https:\/\/raw\.githubusercontent\.com\/[^/]+\/[^/]+\/(?:main|master)\//, "/");
  if (path.startsWith("#")) return "#";
  if (/^[a-z]+:/.test(path)) return path;
  return path.startsWith("/") ? path.slice(1) : posix.join(posix.dirname(doc), path);
}
const all = (text, re) => [...text.matchAll(re)];
const head = (text) => text.split(/^## /m)[0];
const links = (text, doc) => all(text, /(?<!!)\]\(([^)\s]+)\)|href="([^"]+)"/g).map((m) => target(m[1] ?? m[2], doc));
const pictures = (text, doc) => all(text, /<img[^>]*\ssrc="([^"]+)"/g).map((m) => target(m[1], doc)).filter((p) => !/^https?:/.test(p));
const videos = (text) => all(text, /href="(https:\/\/www\.youtube\.com\/watch\?v=[^"]+)"[^>]*><img[^>]*src="(?!https:\/\/img\.shields)/g).map((m) => m[1]);
const sections = (text) =>
  new Map(text.split(/^## /m).slice(1).map((s) => [s.slice(0, s.indexOf("\n")).trim(), s.slice(s.indexOf("\n"))]));
const items = (text) => all(text, /^(?:- |\d+\. )/gm).length;

/** Badges in order: where each one leads; one without a link counts by the version numbers it shows. */
function badges(text, doc) {
  return all(head(text), /(?:<a href="([^"]+)">\s*)?<img[^>]*src="(https:\/\/img\.shields\.io\/[^"]+)"/g).map((m) =>
    m[1] ? target(m[1], doc) : `no link, ${(decodeURIComponent(m[2]).match(/\d+(?:\.\d+)+/) ?? ["text"])[0]}`,
  );
}

const enBadges = badges(en, EN);
const deBadges = badges(de, DE);
if (!enBadges.length) problems.push(`${EN} has no badges`);
if (enBadges.join("\n") !== deBadges.join("\n")) problems.push(`badges differ:\n    ${EN}: ${enBadges.join(", ")}\n    ${DE}: ${deBadges.join(", ")}`);
if (videos(en).join() !== videos(de).join()) problems.push(`video cards differ: ${EN} ${videos(en).join(", ")} / ${DE} ${videos(de).join(", ")}`);
if (items(head(en)) !== items(head(de))) problems.push(`the lists before the first section differ in length: ${items(head(en))} / ${items(head(de))}`);

if (!links(head(en), EN).includes(DE)) problems.push(`${EN} does not link ${DE} before its first section`);
if (!links(head(de), DE).includes(EN)) problems.push(`${DE} does not link ${EN} before its first section`);
const german = new Set(links(de, DE));
for (const l of new Set(links(en, EN))) {
  // the English chapters have their counterpart in the sections of the German page
  if (l === "#" || l === DE || l.startsWith("docs/guide/")) continue;
  if (!german.has(l)) problems.push(`${DE} lacks the link ${l}`);
}
/** The German twin of a picture has the same name in a folder "de" beside it. */
const twinOf = (p) => posix.join(posix.dirname(p), "de", posix.basename(p));
const shown = new Set(pictures(de, DE));
for (const p of new Set(pictures(en, EN))) {
  const twin = twinOf(p);
  // a picture that lives in another repository cannot be looked up here: its twin or itself will do
  if (!existsSync(join(root, p)) && (shown.has(twin) || shown.has(p))) continue;
  const want = existsSync(join(root, twin)) ? twin : p;
  if (!shown.has(want)) problems.push(`${DE} lacks the picture ${want}`);
}
const deSections = sections(de);
for (const [name, body] of sections(en)) {
  const pair = SECTIONS[name];
  if (!pair) problems.push(`${EN} section "${name}" has no German name in SECTIONS`);
  else if (!deSections.has(pair)) problems.push(`${DE} lacks the section "${pair}" (${name})`);
  else if (items(deSections.get(pair)) < items(body)) problems.push(`${DE} "${pair}" has fewer list items than "${name}"`);
}

if (args.includes("--staged") && !process.env.README_PAIR_ONE_LANGUAGE) {
  const staged = new Set(execFileSync("git", ["-C", root, "diff", "--cached", "--name-only"], { encoding: "utf8" }).split("\n").filter(Boolean));
  if (staged.has(EN) !== staged.has(DE)) problems.push(`only ${staged.has(EN) ? EN : DE} is staged: change both in one commit`);
  for (const f of staged) {
    if (!/\.(png|webp|jpe?g|gif|svg)$/.test(f)) continue;
    const dir = posix.dirname(f);
    const twin = posix.basename(dir) === "de" ? posix.join(posix.dirname(dir), posix.basename(f)) : twinOf(f);
    if (existsSync(join(root, twin)) && !staged.has(twin)) problems.push(`${f} is staged without ${twin}`);
  }
}
finish();

function finish() {
  for (const p of problems) console.error(`readme-pair: ${p}`);
  if (!problems.length) console.log("readme-pair: ok");
  process.exit(problems.length ? 1 : 0);
}
