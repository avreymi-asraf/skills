#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""cortex.py - the exact part of keeping a cortex, standard library only.

    uv run cortex.py store  <source-id> [--file PATH] [--more]    # a source's text into its extract, from the file or stdin
    uv run cortex.py store  <source-id> --compare [--file PATH]   # a second copy: which stored passages it lacks
    uv run cortex.py check  [--strict]
    uv run cortex.py claims [--status S] [--grep TEXT] [--from TEXT] [--unplaced]
    uv run cortex.py links  <node>

It does what can be decided exactly: a link leads somewhere, a claim names a source and a place in it,
quoted words are in the stored text, a stored text was not edited. Everything that needs judgment
(what is worth a claim, whether a source carries it, how strong a basis is, what a page should say)
is an agent's work and is not attempted here.
Run it from the folder that contains the cortex. Files whose name starts with "_" are templates.
"""

import argparse
import datetime
import os
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

STATUS = ("draft", "checked", "withdrawn")
TEXT_HEADING = "## Text"

SOURCE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9.-]*$")
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
QUOTE_LINE_RE = re.compile(r"^\s*>\s?(.*)$")
OMISSION_RE = re.compile(r"\[\s*(?:\.\.\.|…)\s*\]|…")
TYPOGRAPHY = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "‐": "-", "‑": "-",
                            "־": "-", "״": '"', "׳": "'"})

EXTRACT_STUB = """---
type: source
kind:
origin:
published:
captured: {today}
location:
version:
read:
route:
---
# {source_id}

## Notes

{heading}
"""


@dataclass
class BasisItem:
    target: str                    # the [[source]] the item names
    place: str                     # the rest of the line: where in the source, and what it says there
    quotes: list = field(default_factory=list)


@dataclass
class Node:
    path: Path
    rel: str                       # path inside the cortex, without ".md"
    meta: dict
    title: str
    text: str                      # body with code removed (for links)
    lines: list                    # raw body lines
    basis: list = field(default_factory=list)
    basis_words: str = ""          # what the Basis section says in words, outside its list
    sections: dict = field(default_factory=dict)

    @property
    def kind(self) -> str:
        return self.meta.get("type", "")


def read_meta(raw: str) -> tuple:
    meta, body = {}, raw
    if raw.startswith("---\n") and "\n---" in raw[4:]:
        head, body = raw[4:].split("\n---", 1)
        for line in head.splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                key, value = line.split(":", 1)
                meta[key.strip()] = value.split(" #", 1)[0].strip().strip("\"'")
    return meta, body


def read_node(path: Path, root: Path) -> Node:
    meta, body = read_meta(path.read_text(encoding="utf-8"))
    body = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)  # template hints left in a node are not content
    lines = body.splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), "")
    text = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
    text = re.sub(r"`[^`\n]*`", "", text)
    node = Node(path, path.relative_to(root).with_suffix("").as_posix(), meta, title, text, lines)

    section, current, in_code, in_quote, words = "", None, False, False, []
    for line in lines:
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        if line.startswith("## "):
            section, current = line[3:].strip().lower(), None
            node.sections[section] = ""
            continue
        if section:
            node.sections[section] += line + "\n"
        if section != "basis":
            continue
        quoted = QUOTE_LINE_RE.match(line)
        if quoted and current is not None:
            if not in_quote:
                current.quotes.append("")  # each blockquote under an item is checked as one quote
            current.quotes[-1] += " " + quoted.group(1)
            in_quote = True
            continue
        in_quote = False
        link = LINK_RE.search(line)
        if re.match(r"^\s*[-*]\s", line) and link:
            current = BasisItem(link.group(1).strip(), (line[:link.start()] + line[link.end():]).strip())
            node.basis.append(current)
        elif line.strip():
            words.append(line.strip())
            current = None
    for item in node.basis:
        item.quotes = [q.strip() for q in item.quotes if q.strip()]
    node.basis_words = " ".join(words)
    return node


def split_extract(raw: str) -> tuple:
    """An extract in its two parts: (header and notes, which are ours; the source's text, or None when none is stored)."""
    lines = raw.split("\n")
    for i, line in enumerate(lines):
        if line.strip() == TEXT_HEADING:
            return "\n".join(lines[:i]), "\n".join(lines[i + 1:])
    return raw, None


class Cortex:
    def __init__(self, cortex: Path, sources: Path | None):
        self.root = cortex.resolve()
        if not self.root.is_dir():
            sys.exit(f"[ERROR] No cortex folder at {cortex}. Run from the folder that contains it, or pass --cortex.")
        inside, beside = self.root / "sources", self.root.parent / "sources"
        self.sources = sources.resolve() if sources else (inside if inside.is_dir() else beside)
        self.extracts = self.sources / "extract"
        files = sorted(p for p in self.root.rglob("*.md")
                       if not any(part.startswith(("_", ".")) for part in p.relative_to(self.root).parts)
                       and not p.is_relative_to(self.sources))
        self.nodes = [read_node(p, self.root) for p in files]
        self.by_path = {n.path: n for n in self.nodes}

    def claims(self) -> list:
        return [n for n in self.nodes if n.kind == "claim"]

    def extract_files(self) -> list:
        if not self.extracts.is_dir():
            return []
        return sorted(p for p in self.extracts.glob("*.md") if not p.name.startswith("_"))

    def resolve(self, target: str) -> Path | None:
        """Where a [[target]] leads: a source's extract, or a file or folder in the cortex or beside it."""
        target = target.strip().removesuffix(".md")
        if target.startswith("sources/"):
            extract = self.extracts / (target.split("/", 1)[1].removeprefix("extract/") + ".md")
            if extract.exists():
                return extract.resolve()
        for base in (self.root, self.root.parent, self.sources.parent):
            for candidate in (base / f"{target}.md", base / target):
                if candidate.exists():
                    return candidate.resolve()
        matches = [n.path for n in self.nodes if n.rel == target or n.rel.endswith("/" + target)]
        return matches[0] if len(matches) == 1 else None

    def links_of(self, node: Node) -> list:
        """(target text, resolved path or None) for every link in a node, placeholders skipped."""
        found = []
        for target in LINK_RE.findall(node.text):
            if any(mark in target for mark in ("<", ">", "...")):
                continue
            found.append((target.strip(), self.resolve(target)))
        return found

    def placed(self) -> set:
        """Claims that something other than a claim links to: a page, a question, a row of a table."""
        claim_paths = {c.path for c in self.claims()}
        return {path for node in self.nodes if node.kind != "claim"
                for _, path in self.links_of(node) if path in claim_paths}


def squash(text: str) -> str:
    """Text reduced to what must match: no whitespace, hyphens, emphasis marks, case, typography, accents or niqqud."""
    text = unicodedata.normalize("NFKD", text).translate(TYPOGRAPHY)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[\s\-*_`]+", "", text.lower())


def quote_found(quote: str, source: str) -> bool:
    haystack, position = squash(source), 0
    for segment in OMISSION_RE.split(quote):
        needle = squash(segment)
        if not needle:
            continue
        position = haystack.find(needle, position)
        if position < 0:
            return False
        position += len(needle)
    return True


def text_edits(cx: Cortex) -> list:
    """Extracts whose stored text is no longer what was first committed plus what was appended. Git is the record."""
    if not cx.extracts.is_dir():
        return []
    git = lambda *args: subprocess.run(["git", *args], cwd=cx.extracts, capture_output=True, text=True, check=False)
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        return []
    prefix = git("rev-parse", "--show-prefix").stdout.strip()
    touched = set(git("log", "--diff-filter=MD", "--format=", "--name-only", "--relative", "--", ".").stdout.split())
    touched |= set(git("diff", "--name-only", "--relative", "HEAD", "--", ".").stdout.split())
    edited = []
    for name in sorted(touched):
        added = git("log", "--diff-filter=A", "--format=%H", "--", name).stdout.split()
        if not added:
            continue  # not committed yet
        first = split_extract(git("show", f"{added[-1]}:{prefix}{name}").stdout)[1]
        if first is None or not first.strip():
            continue  # no text was stored when it was first committed (a lead)
        path = cx.extracts / name
        now = split_extract(path.read_text(encoding="utf-8"))[1] if path.exists() else None
        if now is None or not now.startswith(first.rstrip("\n")):
            edited.append(name)
    return edited


def check_claim(cx: Cortex, node: Node, errors: list) -> None:
    status = node.meta.get("status", "")
    if status not in STATUS:
        errors.append(f"{node.rel}: status '{status}' is not one of {', '.join(STATUS)}")
    if not node.title:
        errors.append(f"{node.rel}: no '# ' title; the title is the claim's sentence")
    if not node.basis:
        errors.append(f"{node.rel}: its Basis names no source (a list item with a [[source]] and the place in it)")
    elif not node.basis_words:
        errors.append(f"{node.rel}: its Basis lists sources and does not say, in words, how strong they are together")
    for item in node.basis:
        if len(re.sub(r"[\W_]+", "", item.place)) < 2:
            errors.append(f"{node.rel}: names [[{item.target}]] and no place in it (section, page, minute, record)")
        path = cx.resolve(item.target)
        if path is None or not path.is_file():
            continue  # a link that leads nowhere is reported once, with the links
        raw = path.read_text(encoding="utf-8", errors="replace")
        if path.is_relative_to(cx.extracts):
            if read_meta(raw)[0].get("read", "").startswith("not obtained"):
                errors.append(f"{node.rel}: rests on [[{item.target}]], whose text was not obtained; a lead yields no claims")
                continue
            raw = split_extract(raw)[1]
            if raw is None and item.quotes:
                errors.append(f"{node.rel}: quotes [[{item.target}]], which has no stored text (`cortex.py store`)")
                continue
        for quote in item.quotes:
            if not quote_found(quote, raw or ""):
                errors.append(f"{node.rel}: quoted words are not in [[{item.target}]]: \"{quote[:70]}...\"")
    explained = bool(node.sections.get("withdrawn", "").strip())
    if status == "withdrawn" and not explained:
        errors.append(f"{node.rel}: withdrawn, with no '## Withdrawn' section saying when and why")
    if status != "withdrawn" and explained:
        errors.append(f"{node.rel}: has a '## Withdrawn' section but status is '{status}'")


def cmd_check(cx: Cortex, args: argparse.Namespace) -> None:
    errors, review = [], []
    claim_paths = {n.path: n for n in cx.claims()}
    indexes = [n for n in cx.nodes if n.rel == "index" or n.kind == "index"]
    indexed = {path for index in indexes for _, path in cx.links_of(index)}
    used_sources = set()

    for node in cx.nodes:
        links = cx.links_of(node)
        for target, path in links:
            if path is None:
                errors.append(f"{node.rel}: [[{target}]] leads nowhere")
        if node.kind == "claim":
            check_claim(cx, node, errors)
            used_sources |= {cx.resolve(item.target) for item in node.basis}
            continue
        if not node.kind:
            continue  # the profile, the root index, a log, a table: they route, and are not listed anywhere
        answered = node.meta.get("status") == "answered"  # an answered question keeps the claims it was about
        for _, path in links:
            claim = claim_paths.get(path)
            if claim is not None and claim.meta.get("status") == "withdrawn" and not answered:
                review.append(f"{node.rel}: rests on withdrawn claim {claim.rel}")
        if indexes and node.path not in indexed:
            review.append(f"{node.rel}: in no index")

    errors += [f"sources/extract/{name}: its stored text was changed or removed; a stored text is only added to"
               for name in text_edits(cx)]
    for path in cx.extract_files():
        if path.resolve() in used_sources:
            continue
        meta = read_meta(path.read_text(encoding="utf-8", errors="replace"))[0]
        if meta.get("read", "").startswith("not obtained"):
            review.append(f"sources/{path.stem}: text not obtained; a lead, to `add` when a route to its text works")
        else:
            review.append(f"sources/{path.stem}: no claim rests on it yet")

    live = [c for c in cx.claims() if c.meta.get("status") != "withdrawn"]
    placed = cx.placed()
    unplaced = [c for c in live if c.path not in placed]
    drafts = [c for c in live if c.meta.get("status") == "draft"]

    for line in errors:
        print(f"ERROR   {line}")
    for line in review:
        print(f"REVIEW  {line}")
    counts = {}
    for claim in cx.claims():
        counts[claim.meta.get("status", "?")] = counts.get(claim.meta.get("status", "?"), 0) + 1
    by_status = ", ".join(f"{n} {s}" for s, n in sorted(counts.items())) or "none"
    typed = sum(1 for n in cx.nodes if n.kind and n.kind != "claim")
    print(f"{len(cx.claims())} claim(s) ({by_status}), {typed} page(s) and question(s), {len(cx.extract_files())} source(s): "
          f"{len(errors)} error(s), {len(review)} to review.")
    print(f"{len(drafts)} draft claim(s) wait for a second agent (cortex skill, Verify).")
    print(f"{len(unplaced)} claim(s) are in no page or question yet (`claims --unplaced`); `consolidate` places them.")
    if errors or (args.strict and review):
        sys.exit(1)


def cmd_claims(cx: Cortex, args: argparse.Namespace) -> None:
    placed = cx.placed() if args.unplaced else set()
    rows = []
    for claim in sorted(cx.claims(), key=lambda n: (n.meta.get("created", ""), n.rel)):
        origin = "; ".join(f"{item.target} {item.place}" for item in claim.basis)
        if args.status and claim.meta.get("status") != args.status:
            continue
        if args.unplaced and (claim.path in placed or claim.meta.get("status") == "withdrawn"):
            continue
        if args.origin and args.origin.lower() not in origin.lower():
            continue
        haystack = f"{claim.title} {claim.meta.get('description', '')} {claim.rel}".lower()
        if args.grep and args.grep.lower() not in haystack:
            continue
        rows.append((claim.meta.get("status", "?"), claim.meta.get("created", "-"), str(len(claim.basis)), claim.rel, claim.title))
    if not rows:
        print("No claims match.")
        return
    print("| status | created | sources | file | claim |")
    print("|---|---|---|---|---|")
    for row in rows:
        print("| " + " | ".join(row) + " |")
    print(f"\n{len(rows)} claim(s).")


def cmd_links(cx: Cortex, args: argparse.Namespace) -> None:
    path = cx.resolve(args.node)
    if path is None:
        sys.exit(f"[ERROR] '{args.node}' is not a node or a source of this cortex.")
    node = cx.by_path.get(path)
    if node is not None:
        status = f" [{node.meta['status']}]" if node.meta.get("status") else ""
        print(f"{node.rel}{status}: {node.title}\n\nPoints to:")
        for target, resolved in cx.links_of(node):
            other = cx.by_path.get(resolved)
            note = f" [{other.meta['status']}]" if other is not None and other.meta.get("status") else ""
            print(f"  [[{target}]]{note}" + ("" if resolved else "  (leads nowhere)"))
    else:
        print(f"{args.node} (not a node of the cortex: a source, or a file beside it)")
    print("\nPointed to by:")
    for other in cx.nodes:
        if other is node:
            continue
        for line in other.lines:
            if any(cx.resolve(t) == path for t in LINK_RE.findall(line)):
                print(f"  {other.rel}: {line.strip()[:140]}")


def read_input(path: Path | None) -> str:
    text = path.read_text(encoding="utf-8") if path else sys.stdin.read()
    return text.replace("\r\n", "\n").replace("\r", "\n")


def passages(text: str) -> list:
    """A text in passages: blank-line separated blocks, each heading a passage of its own, omissions dropped."""
    found, block = [], []
    for line in text.splitlines() + [""]:
        heading = re.match(r"^\s*#+\s*(.*)$", line)
        if heading or not line.strip():
            if block:
                found.append(" ".join(block))
            block = []
            if heading and heading.group(1).strip():
                found.append(heading.group(1).strip())
        else:
            block.append(line.strip())
    return [p for p in found if not OMISSION_RE.fullmatch(p)]


def cmd_store(cx: Cortex, args: argparse.Namespace) -> None:
    """Put a source's text into its extract exactly as a route delivered it, or compare it with a second copy."""
    if not SOURCE_ID_RE.match(args.source_id):
        sys.exit(f"[ERROR] '{args.source_id}' is not a source id: lowercase kebab-case, as in [[sources/<source-id>]].")
    target = cx.extracts / f"{args.source_id}.md"
    existing = target.read_text(encoding="utf-8") if target.exists() else None
    stored = split_extract(existing)[1] if existing is not None else None
    if args.compare:
        if not stored or not stored.strip():
            sys.exit(f"[ERROR] No text is stored for {args.source_id} in {target}.")
        second, parts = read_input(args.file), passages(stored)
        missing = [p for p in parts if not quote_found(p, second)]
        for passage in missing:
            print(f"NOT IN THE SECOND COPY  \"{passage[:90]}...\"")
        print(f"{len(parts) - len(missing)} of {len(parts)} stored passage(s) found in the second copy.")
        if missing:
            sys.exit(1)
        return
    text = read_input(args.file)
    if not text.strip():
        sys.exit("[ERROR] No text came in. Give --file, or pipe the text on standard input.")
    text = text if text.endswith("\n") else text + "\n"
    if stored is not None and stored.strip() and not args.more:
        sys.exit(f"[ERROR] {target} already holds text, and a stored text is never edited. "
                 "Add more of the same source with --more; a new version of the source gets its own source id.")
    target.parent.mkdir(parents=True, exist_ok=True)
    if existing is None:
        stub = EXTRACT_STUB.format(today=datetime.date.today().isoformat(), source_id=args.source_id, heading=TEXT_HEADING)
        target.write_text(stub + text, encoding="utf-8")
    elif stored is None:
        target.write_text(existing.rstrip("\n") + f"\n\n{TEXT_HEADING}\n" + text, encoding="utf-8")
    else:
        target.write_text(existing.rstrip("\n") + "\n\n" + text, encoding="utf-8")
    print(f"Stored {len(text)} characters in {os.path.relpath(target)} ({len(passages(text))} passage(s)), under '{TEXT_HEADING}'. "
          "The header and the Notes above it are yours to write.")


def main() -> None:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--cortex", type=Path, default=Path("cortex"), help="The cortex folder (default: ./cortex)")
    common.add_argument("--sources", type=Path, help="The sources folder (default: <cortex>/sources, else beside the cortex)")
    parser = argparse.ArgumentParser(description="The exact part of keeping a cortex (stdlib only)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_store = sub.add_parser("store", parents=[common], help="Put a source's text into its extract unchanged (from --file or stdin)")
    p_store.add_argument("source_id", help="The source id, as in [[sources/<source-id>]]")
    p_store.add_argument("--file", type=Path, help="Read the text from this file instead of standard input")
    p_store.add_argument("--more", action="store_true", help="Append more text of a source whose extract already holds text")
    p_store.add_argument("--compare", action="store_true",
                         help="Read a second copy instead, and list the stored passages it does not contain")

    p_check = sub.add_parser("check", parents=[common], help="Links, the form of claims, quoted words, stored texts; and what waits")
    p_check.add_argument("--strict", action="store_true", help="Fail on the review items too")

    p_claims = sub.add_parser("claims", parents=[common], help="List claims, filtered")
    p_claims.add_argument("--status", choices=STATUS)
    p_claims.add_argument("--grep", metavar="TEXT", help="A word in the claim, its description or its file name")
    p_claims.add_argument("--from", dest="origin", metavar="TEXT", help="A source id, or a word in the place a claim names")
    p_claims.add_argument("--unplaced", action="store_true", help="Only live claims that no page or question links to")

    p_links = sub.add_parser("links", parents=[common], help="What a node points to and what points to it")
    p_links.add_argument("node", help="A node or a source, as in a link: claims/<name>, pages/<name>, sources/<source-id>")

    args = parser.parse_args()
    cx = Cortex(args.cortex, args.sources)
    {"store": cmd_store, "check": cmd_check, "claims": cmd_claims, "links": cmd_links}[args.cmd](cx, args)


if __name__ == "__main__":
    main()
