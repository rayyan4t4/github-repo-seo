#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

VERBS = {
    "audit", "analyze", "analyse", "automate", "build", "check", "clean",
    "convert", "create", "detect", "download", "find", "fix", "generate",
    "help", "manage", "monitor", "optimize", "optimise", "parse", "plan",
    "predict", "scan", "score", "search", "serve", "simplify", "sort",
    "track", "train", "transform", "validate", "verify", "write",
}

SECTION_PATTERNS = {
    "Problem": [r"problem", r"why", r"motivation", r"the pain"],
    "Solution": [r"solution", r"features", r"what it does", r"overview", r"how it works"],
    "Quick start / Usage": [r"quick ?start", r"usage", r"getting started", r"installation", r"how to use"],
    "License (README section)": [r"licen[cs]e"],
}

WEIGHTS = {
    "README exists": 10,
    "H1 present": 8,
    "Problem": 8,
    "Solution": 8,
    "Quick start / Usage": 8,
    "License (README section)": 4,
    "README length 300-8000 chars": 8,
    "Description present": 6,
    "Description length 50-350 chars": 8,
    "Description has a verb early": 4,
    "Description has no ALL-CAPS spam": 3,
    "Topics count 5-20": 8,
    "Topics format valid": 5,
    "Topics have no duplicates": 2,
    "Repo folder name hygiene": 4,
    "LICENSE file present": 3,
    ".gitignore present": 3,
}

TOPIC_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def load_topic_bank():
    here = Path(__file__).resolve()
    for candidate in (here.parent.parent / "data" / "topic_bank.json",
                      here.parent / "topic_bank.json"):
        if candidate.is_file():
            return json.loads(candidate.read_text(encoding="utf-8"))
    return {"signals": []}


def detect_topics(repo, bank):
    suggestions = {}
    names = {p.name for p in repo.iterdir()} if repo.is_dir() else set()
    for entry in bank.get("signals", []):
        match = entry.get("match", {})
        hit = False
        for fname in match.get("files", []):
            if (repo / fname).exists():
                hit = True
        for pattern in match.get("globs", []):
            if any(repo.rglob(pattern)):
                hit = True
        for fname, needles in match.get("contains", {}).items():
            target = repo / fname
            if target.is_file():
                text = target.read_text(encoding="utf-8", errors="ignore").lower()
                if any(n.lower() in text for n in needles):
                    hit = True
        if hit:
            for topic in entry.get("topics", []):
                suggestions.setdefault(topic, entry.get("signal", "files in repo"))
    return suggestions


def main():
    if len(sys.argv) != 2:
        print("usage: audit_repo.py <repo-folder>")
        return 2
    repo = Path(sys.argv[1]).expanduser().resolve()
    if not repo.is_dir():
        print(f"not a folder: {repo}")
        return 2

    checks = []

    def add(name, ok, fix):
        checks.append((name, WEIGHTS[name], bool(ok), fix))

    readme_path = repo / "README.md"
    readme = readme_path.read_text(encoding="utf-8", errors="ignore") if readme_path.is_file() else ""
    add("README exists", readme_path.is_file(),
        "Create `README.md` in the repo root — GitHub search and visitors read it first.")
    add("H1 present", re.search(r"^# \S", readme, re.M) is not None,
        "Open the README with an H1 naming the project, e.g. `# my-project — what it does in one line`.")

    headings = "\n".join(re.findall(r"^#{1,6} .*$", readme, re.M)).lower()
    body = readme.lower()
    for section, patterns in SECTION_PATTERNS.items():
        found = any(re.search(p, headings) or re.search(p, body[:2000]) for p in patterns)
        fixes = {
            "Problem": "Add a `## Problem` section right after the intro stating the problem this repo solves.",
            "Solution": "Add a `## Solution` (or `## What it does`) section explaining how this repo solves the problem.",
            "Quick start / Usage": "Add a `## Quick start` section with the shortest path from clone to a working result.",
            "License (README section)": "Add a `## License` section naming the license, e.g. `## License\n\nMIT — see [LICENSE](LICENSE).`",
        }
        add(section, found, fixes[section])

    add("README length 300-8000 chars", 300 <= len(readme) <= 8000,
        f"README is {len(readme)} chars. Aim for 300-8000 chars: enough to state the problem, the solution and the quick start, no more.")

    meta = {}
    meta_path = repo / "repo.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            meta = {}
    desc = str(meta.get("description", "") or "").strip()
    topics = [str(t) for t in meta.get("topics", []) or []]

    add("Description present", bool(desc),
        'Add a "description" to repo.json (and the GitHub About field): one line saying what it does and who it is for.')
    add("Description length 50-350 chars", 50 <= len(desc) <= 350,
        f"Description is {len(desc)} chars. Rewrite it to 50-350 chars, leading with the primary keyword and use case, with what it does + who for in the first 160 chars. Paste-ready shape: `Builds/Audits/Converts <thing> for <audience> — <key benefit or feature>.`")
    first_words = re.findall(r"[a-zA-Z']+", desc.lower())[:5]
    add("Description has a verb early", any(w in VERBS or w.endswith("s") and w[:-1] in VERBS for w in first_words),
        "Start the description with a verb in the first few words, e.g. `Audits local GitHub repos for search discoverability before you push.`")
    letters = [c for c in desc if c.isalpha()]
    caps_ratio = (sum(1 for c in letters if c.isupper()) / len(letters)) if letters else 0
    add("Description has no ALL-CAPS spam", caps_ratio <= 0.4,
        "Rewrite the description in normal sentence case — ALL-CAPS text reads as spam and hurts trust and search.")

    add("Topics count 5-20", 5 <= len(topics) <= 20,
        f"Repo has {len(topics)} topic(s). Use 5-20 real GitHub topics in repo.json (and the GitHub About topics field).")
    bad_topics = [t for t in topics if not TOPIC_RE.match(t) or len(t) > 50]
    add("Topics format valid", not bad_topics,
        "Fix invalid topic format (lowercase, hyphens only, no spaces): " + (", ".join(bad_topics) if bad_topics else "all topics must match `lowercase-with-hyphens`."))
    add("Topics have no duplicates", len(topics) == len(set(t.lower() for t in topics)),
        "Remove duplicate topics from repo.json — each topic may appear only once.")
    add("Repo folder name hygiene", re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", repo.name) is not None,
        f"Rename the folder `{repo.name}` to lowercase-with-hyphens, e.g. `{repo.name.lower().replace('_', '-').replace(' ', '-')}` — the folder name becomes the repo name.")
    add("LICENSE file present", any((repo / n).is_file() for n in ("LICENSE", "LICENSE.md", "LICENSE.txt")),
        "Add a `LICENSE` file in the repo root (MIT is the common default) — repos without one read as unfinished.")
    add(".gitignore present", (repo / ".gitignore").is_file(),
        "Add a `.gitignore` in the repo root for your stack (OS files, editor files, build output, secrets).")

    bank = load_topic_bank()
    detected = detect_topics(repo, bank)
    existing = {t.lower() for t in topics}
    suggestions = {t: s for t, s in detected.items() if t not in existing}

    score = sum(w for _, w, ok, _ in checks if ok)
    lines = [f"# Repo SEO Audit — {repo.name}", "", f"**Score: {score}/100**", "", "## Checks", ""]
    for name, weight, ok, fix in checks:
        lines.append(f"- [{'x' if ok else ' '}] {name} ({weight} pts)")
        if not ok:
            lines.append(f"  - Fix: {fix}")
    lines += ["", "## Topic suggestions", ""]
    if suggestions:
        lines.append("Detected from the files in this repo and matched against the topic bank. Add only the ones the repo genuinely covers:")
        lines.append("")
        for topic, signal in sorted(suggestions.items()):
            lines.append(f"- `{topic}` — detected via {signal}")
    else:
        lines.append("No missing topics detected from the files in this repo.")
    lines.append("")
    report = "\n".join(lines)
    (repo / "audit.md").write_text(report, encoding="utf-8")

    failed = [name for name, _, ok, _ in checks if not ok]
    print(f"Score: {score}/100")
    print(f"Checks: {len(checks) - len(failed)}/{len(checks)} passed")
    if failed:
        print("Failed: " + "; ".join(failed))
    print(f"Topic suggestions ({len(suggestions)}): " + (", ".join(sorted(suggestions)) if suggestions else "none"))
    print(f"Wrote {repo / 'audit.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
