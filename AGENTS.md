# Ticket Stub Pile — instructions for agents

This is the **public** half of a two-repo setup. Read this before changing anything.
`CLAUDE.md` just imports this file, so edit this one and leave `CLAUDE.md` as it is.

| repo | visibility | holds |
|---|---|---|
| `SirRoughRider/ticket-stub-pile` (this one) | public | build code, page templates, the concert-history skill, CI, the published files in `public/` and `docs/` |
| `SirRoughRider/ticket-stub-pile-private` | private | data only: `stub-pile-data.json` (the master) and the generated private tracker (`stub-pile.html`, `stub-pile.jsx`, `stub-pile-shows.jsx`) |

## Hard rules

- **Never commit private data here.** No master, no private tracker, no companion names,
  seats, links, or shows with status `tickets`/`wishlist`. `.gitignore`, `scripts/pre-commit`
  and `.github/workflows/check.yml` all enforce this. Don't weaken or bypass them.
- **Never put code, templates or skill files in the private repo.** It stays data only.
- **Never make the private repo public**, and don't copy its contents anywhere public.
- **Never hand-edit generated files**: `public/*`, `docs/index.html`, and the private
  `stub-pile.html` / `.jsx` files. Change the master or a `build/*.tmpl` template, then rebuild.
- People's names go in `companions` only. `notes`, `tour`, `support` and `question` are
  published, and the build refuses to run if a companion's name shows up in them.

## Setting up the private repo

Do this only if the private repo doesn't exist yet: a fresh start, a lost repo, or your own
copy of this project. The build stops with "master not found" until it exists.

1. On GitHub, create a new **empty, private** repository named `ticket-stub-pile-private`
   (no README, license or .gitignore). Double-check it's set to private.
2. Clone it beside this repo, so the two folders are siblings.
3. From this repo, run `python3 build/init_private.py`. It writes the private repo's
   `README.md`, `AGENTS.md`, `CLAUDE.md` (from `build/private-template/`) and an empty
   `stub-pile-data.json`, then runs `build.py --private-only` to generate the private tracker.
   It never overwrites existing files, and it never touches this repo's `public/` or `docs/`.
4. Commit and push the private repo.
5. Add shows to the master and rebuild as below. A different folder name works with
   `--dir PATH` for the setup and `--master PATH` for the build.

To change what a new private repo starts with, edit `build/private-template/*.tmpl`.
Those templates are the source of the private repo's README and AGENTS.md.

## Workflow

```sh
# clone side by side (the build expects this layout)
git clone https://github.com/SirRoughRider/ticket-stub-pile
git clone https://github.com/SirRoughRider/ticket-stub-pile-private
ln -sf ../../scripts/pre-commit ticket-stub-pile/.git/hooks/pre-commit

# 1. edit ../ticket-stub-pile-private/stub-pile-data.json
# 2. rebuild from this repo
cd ticket-stub-pile && python3 build/build.py
#    reads the master from ../ticket-stub-pile-private/ (a ./stub-pile-data.json here wins;
#    --master PATH overrides), writes the private tracker beside the master and the
#    public files here
# 3. commit and push the private repo (master + private tracker)
# 4. if public/ or docs/ changed, commit and push them here
```

A change to private fields only (companions, seat, link, a future show) leaves the public
files unchanged, so only the private repo gets a commit. `python3 build/build.py --check`
shows what's stale without writing anything.

If the session also has the Claude project "Concert History", write the updated
`stub-pile-data.json` and `stub-pile.html` back to it (`claude/stub-pile-data.json`,
`claude/stub-pile.html`) as a backup. The private repo wins if the two disagree.

## Data and research

How to research shows, plus the schema, the status rules and the privacy contract, are in
the skill: `.claude/skills/concert-history/SKILL.md` and its `references/`. Identity is
band + date. Fill in blanks, never overwrite what the owner typed. Keep missed shows as
`missed` instead of deleting them.
