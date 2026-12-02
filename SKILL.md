# GitHub Repo SEO

## Audit the local folder before anything is pushed

- Work on the local repo folder only. Never push, publish or edit a live GitHub repo as part of this audit.

- Keep the intended repo metadata in a `repo.json` file in the repo root that the user maintains by hand:

  ```json
  {
    "name": "repo-folder-name",
    "description": "What the repo does and who it is for.",
    "topics": ["topic-one", "topic-two"],
    "homepage": ""
  }
  ```

- Run the audit script against the folder:

  ```bash
  python3 scripts/audit_repo.py <repo-folder>
  ```

- Read the generated `audit.md` in the repo folder. It gives a score out of 100 and, for every failed check, the exact fix text to paste.

- Apply the ready-to-paste fixes to `README.md`, `repo.json` and the missing files it names, then re-run the audit.

- Repeat until the score is clean: no failed checks left, or every remaining failure is one the user has explicitly accepted.

## Rank on name, description and topics first

- Treat the repo name, the description and the topics as the highest-weighted signals in GitHub search. Fix those before polishing anything else.

- Keep the repo folder name lowercase with hyphens, no spaces, no underscores and no capital letters.

- Lead the description with the primary keyword and the use case. Say what the repo does and who it is for inside the first 160 characters.

- Keep the description at 350 characters or fewer, and at least 50 characters so it carries a real use case.

- Start the description with a verb so the first words state the action, not a slogan.

- Never write the description in ALL CAPS or repeat the repo name inside it as filler.

## Keep topics real and relevant

- Use at most 20 topics and aim for at least 5, so the repo is neither invisible nor diluted.

- Use only real GitHub topics: lowercase, words joined by hyphens, no spaces, no duplicates, no invented tags.

- Take topic suggestions from the audit script first. It detects the stack from the files in the folder and matches it against `data/topic_bank.json`.

- Add a suggested topic only when the repo genuinely uses that stack or covers that subject.

- Never keyword-stuff: no topic that the README and the code do not back up, and no near-duplicate topics added just to fill the count.

## Open the README with problem, solution, quick start

- Open the README with an H1 that names the project, then a problem section, then a solution section, then a quick start or usage section, in that order.

- Keep the README between 300 and 8000 characters: long enough to state the problem and the quick start, short enough to stay a landing page rather than documentation.

- Include a license section in the README and a `LICENSE` file in the repo root.

- Include a `.gitignore` in the repo root so the pushed repo stays clean.

## Stay offline and deterministic

- Run everything locally with the Python 3 standard library only. No LLM API key, no network call and no hosted pipeline is needed or allowed for the audit itself.

- Trust the script output over memory: the same folder must always produce the same score and the same fixes.

- Report the final score and the list of applied fixes plainly, and name any check the user chose to leave failing.
