#!/usr/bin/env node
// Check that a plan of the playbook multi-phase-plan has the form that the skill implement can run: each issue has its
// blocks in sequence, at least one acceptance criterion, and waits only for an earlier issue.
import fs from "node:fs";
import process from "node:process";

const BLOCKS = [
	"Blocked by.",
	"What to build.",
	"Specification.",
	"Files.",
	"Acceptance criteria.",
	"Proof on the surface.",
	"Owner review.",
];
const WITH_BOXES = ["What to build.", "Files.", "Acceptance criteria."];
const BOX = /^\s*- \[[ x]\] \S/;
const PLACEHOLDER = /<[A-Z][^<>]*>/;

const file = process.argv[2];
if (!file) {
	console.error("Usage: node check-plan.mjs <plan.md>");
	process.exit(2);
}

const problems = [];
const fail = (line, message) => problems.push(`${file}:${line}: ${message}`);

let fence = false;
const lines = fs
	.readFileSync(file, "utf8")
	.split(/\r?\n/)
	.map((text, i) => {
		const edge = /^\s*```/.test(text);
		const code = fence || edge;
		if (edge) fence = !fence;
		return { n: i + 1, text: code ? "" : text };
	});

for (const l of lines) {
	const found = l.text.replace(/`[^`]*`/g, "").match(PLACEHOLDER);
	if (found) fail(l.n, `placeholder is not filled: ${found[0]}`);
}

const sections = [];
for (const l of lines) {
	if (l.text.startsWith("## ")) sections.push({ title: l.text.slice(3).trim(), n: l.n, body: [] });
	else if (sections.length) sections.at(-1).body.push(l);
}

if (!lines.some((l) => l.text.startsWith("# "))) fail(1, "no H1 title");
const sequence = sections.findIndex((s) => s.title === "Sequence");
const close = sections.findIndex((s) => s.title === "Close the goal");
if (sequence === -1) fail(1, 'no "## Sequence" section');
if (close === -1) fail(1, 'no "## Close the goal" section');
const issues = sequence === -1 || close === -1 ? [] : sections.slice(sequence + 1, close);
if (issues.length === 0) fail(1, "no issue between Sequence and Close the goal");

const earlier = new Set();
for (const issue of issues) {
	const id = issue.title.match(/\(([^()]+)\)$/)?.[1];
	if (!id) fail(issue.n, `${issue.title}: the heading does not end with an issue id in parentheses`);
	else if (earlier.has(id)) fail(issue.n, `${id}: two issues have this id`);

	const blocks = [];
	for (const l of issue.body) {
		const m = l.text.match(/^\*\*([^*]+)\*\*(.*)$/);
		if (m) blocks.push({ name: m[1], n: l.n, rest: m[2].trim(), boxes: 0, text: m[2].trim() });
		else if (blocks.length) {
			blocks.at(-1).text += l.text.trim();
			if (BOX.test(l.text)) blocks.at(-1).boxes += 1;
		}
	}
	const names = blocks.map((b) => b.name);
	if (names.join("|") !== BLOCKS.join("|")) {
		fail(issue.n, `${issue.title}: blocks are [${names.join(" ")}], expected [${BLOCKS.join(" ")}]`);
	}
	for (const b of blocks) {
		if (b.text === "") fail(b.n, `${issue.title}: ${b.name} is empty`);
		if (WITH_BOXES.includes(b.name) && b.boxes === 0) fail(b.n, `${issue.title}: ${b.name} has no box`);
	}
	const blocked = blocks.find((b) => b.name === "Blocked by.")?.rest.replace(/\.$/, "") ?? "";
	if (blocked !== "" && blocked !== "None") {
		for (const name of blocked.split(",").map((s) => s.trim())) {
			if (!earlier.has(name)) fail(issue.n, `${issue.title}: ${name} is not an earlier issue of the plan`);
		}
	}
	if (id) earlier.add(id);
}

console.log(`${issues.length} issues, ${problems.length} problems`);
for (const p of problems) console.error(p);
process.exit(problems.length ? 1 : 0);
