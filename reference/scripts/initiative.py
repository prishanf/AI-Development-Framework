#!/usr/bin/env python3
"""Repository-native initiative orchestration primitives and CLI."""
import argparse, copy, fnmatch, hashlib, json, os, sys
from pathlib import Path
try:
    import yaml
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "schemas" / "initiative.schema.json"
sys.path.insert(0, str(ROOT / "reference" / "scripts" / "lib"))
from minischema import validate, load_yaml

def read(path):
    with open(path) as fh: return load_yaml(path)

def load(path):
    data = read(path)
    errors = validate(data, json.load(open(SCHEMA)))
    if errors: raise ValueError("invalid initiative:\n" + "\n".join("- " + e for e in errors))
    items = {i["id"]: i for i in data["work_items"]}
    mids = {m["id"] for m in data["milestones"]}
    if len(items) != len(data["work_items"]): raise ValueError("duplicate work-item id")
    for item in items.values():
        if item["milestone"] not in mids: raise ValueError(f"{item['id']}: unknown milestone")
        missing = set(item["dependencies"]) - set(items)
        if missing: raise ValueError(f"{item['id']}: unknown dependencies: {sorted(missing)}")
    cycle(items)
    return data, items

def cycle(items):
    visiting, done = set(), set()
    def visit(key):
        if key in visiting: raise ValueError("dependency cycle involving " + key)
        if key in done: return
        visiting.add(key)
        for dep in items[key]["dependencies"]: visit(dep)
        visiting.remove(key); done.add(key)
    for key in items: visit(key)

def next_item(data, items):
    candidates = [i for i in items.values() if i["status"] == "ready" and all(items[d]["status"] == "closed" for d in i["dependencies"])]
    if not candidates: raise ValueError("no safe ready item: dependencies are blocked or no item is ready")
    candidates.sort(key=lambda i: (len(i["dependencies"]), i["id"]))
    return candidates[0]

def packet(data, item, root):
    source = item.get("source_revision", "working-tree")
    body = {"schema_version": "1", "initiative": data["id"], "item": item["id"], "source_revision": source,
            "read": ["project.yaml", "AGENTS.md"], "current_state": {"status": item["status"], "milestone": item["milestone"]},
            "allowed": item.get("allowed_files", []), "forbidden": item.get("forbidden_files", []),
            "acceptance": item["acceptance"], "verify": item["verification"], "decisions": data.get("decisions", []), "risks": data.get("risks", [])}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    body["content_hash"] = "sha256:" + hashlib.sha256(canonical).hexdigest()
    return body

def conflicts(item, changed):
    bad = []
    for path in changed:
        if any(fnmatch.fnmatch(path, pat) for pat in item.get("forbidden_files", [])): bad.append("forbidden file: " + path)
        if item.get("allowed_files") and not any(fnmatch.fnmatch(path, pat) for pat in item["allowed_files"]): bad.append("outside allowed files: " + path)
    return bad

def main(argv=None):
    p = argparse.ArgumentParser(prog="aidf-initiative"); p.add_argument("initiative")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("validate"); sub.add_parser("next")
    q = sub.add_parser("packet"); q.add_argument("item"); q.add_argument("--output", required=True)
    c = sub.add_parser("conflicts"); c.add_argument("item"); c.add_argument("files", nargs="+")
    args = p.parse_args(argv)
    data, items = load(args.initiative)
    if args.command == "validate": print("valid initiative: " + data["id"])
    elif args.command == "next": print(json.dumps(next_item(data, items), indent=2, sort_keys=True))
    elif args.command == "packet":
        if args.item not in items: raise ValueError("unknown work item: " + args.item)
        out = Path(args.output); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(packet(data, items[args.item], ROOT), indent=2, sort_keys=True) + "\n"); print(out)
    elif args.command == "conflicts":
        found = conflicts(items.get(args.item, {}), args.files)
        if found: print("\n".join(found)); return 1
        print("no conflicts")
    return 0

if __name__ == "__main__":
    try: raise SystemExit(main())
    except (ValueError, KeyError) as exc: print("aidf-initiative: " + str(exc), file=sys.stderr); raise SystemExit(1)
