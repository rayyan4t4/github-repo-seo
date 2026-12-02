# GitHub Repo SEO — Offline Pre-Push Repository Audit

Good repositories stay invisible in GitHub search every day. The code is solid, the project solves a real problem, and nobody ever finds it — because the repo name is vague, the description is twelve characters long, there are no topics, and the README never says what the project is for. GitHub search weighs the repo name, the description (350 characters max) and the topics (max 20) most heavily, and most repos lose on all three before a single line of code is read.

**github-repo-seo** is an agent skill that audits a local repository folder *before* you push it, scores its discoverability out of 100, and hands you the exact fixes to paste — a rewritten description, valid topics matched to your actual stack, and the README sections GitHub search and human visitors look for.

## How this is better

Existing GitHub SEO tools (`repo-seo`, `github-repo-seo-optimizer` and similar pipelines) need an LLM API key, send your repo to a hosted model, and give you different advice on every run. This skill is the opposite:

- **Offline** — runs entirely on your machine with the Python 3 standard library. Nothing leaves the folder.
- **No API key** — no LLM, no account, no quota, no cost.
- **Pre-push** — catches the invisible-repo mistakes while they are still free to fix, not after the repo is public.
- **Deterministic** — the same folder always produces the same score and the same fix text. You can re-audit after every edit and watch the score move.

## What it checks

- README exists, opens with an H1, and contains problem → solution → quick start (or usage) → license sections
- README length inside the 300–8000 character band
- Description present, 50–350 characters, verb-led, says what it does and who it is for in the first 160 characters, no ALL-CAPS spam
- Topics: 5–20 of them, valid GitHub topic format (lowercase, hyphens), no duplicates
- Topic suggestions detected from your stack — `package.json`, `requirements.txt`, notebooks, `SKILL.md` and more — matched against a built-in topic bank
- Repo folder name hygiene (lowercase-hyphen), plus `LICENSE` and `.gitignore` presence

## Usage

1. Add a `repo.json` to your repo root with the metadata you intend to publish:

   ```json
   {
     "name": "my-project",
     "description": "What it does and who it is for.",
     "topics": ["topic-one", "topic-two"],
     "homepage": ""
   }
   ```

2. Run the audit:

   ```bash
   python3 scripts/audit_repo.py /path/to/my-project
   ```

3. Open the generated `audit.md` in the repo folder, paste the fixes it gives you, and re-run until the score is clean.

As an agent skill, just ask your agent to audit a repo folder for GitHub SEO — it will gather the folder and `repo.json`, run the audit, apply the fixes with you, and re-audit until the score is clean.

## Rules it enforces

- Never keyword-stuff. Every topic must be a real GitHub topic the code and README actually back up.
- Description ≤ 350 characters, with the what and the who in the first 160.
- README opens problem → solution → quick start, so a visitor — and GitHub search — gets the point in seconds.

## Keywords

github seo, repository seo, github topics, readme optimization, discoverability, agent skill
