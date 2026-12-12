# Data model, privacy rules, and the build

Read this before adding, editing, or publishing anything.

## Contents
- The files
- Record schema
- Status values
- Privacy contract
- Build and check
- Working without the repo

## The files

```
In the PRIVATE repo, SirRoughRider/ticket-stub-pile-private (data only):
stub-pile-data.json        PRIVATE master — the only file you edit by hand.
stub-pile.html             PRIVATE tracker, all data baked in. Generated.
stub-pile.jsx              PRIVATE React tracker. Generated.
stub-pile-shows.jsx        PRIVATE SHOWS array only. Generated.

In the PUBLIC repo, SirRoughRider/ticket-stub-pile (code, skill, public output):
public/ticket-stub-pile.json   public rows. Committed. Generated.
public/ticket-stub-pile.csv    same rows, flat. Committed. Generated.
public/ticket-stub-pile.md     same rows by year, readable. Committed. Generated.
docs/index.html            public tracker page for GitHub Pages. Committed. Generated.
build/build.py             the generator. build/*.tmpl are the page templates.
build/init_private.py      one-time setup of the private repo (templates in build/private-template/).
```

"Generated" means: never hand-edit; change the master or the template and rebuild.

Clone the two repos side by side. `build/build.py` looks for `./stub-pile-data.json` first,
then `../ticket-stub-pile-private/stub-pile-data.json`; `--master PATH` overrides both. Private
outputs are written beside the master, public outputs into the public repo. The private file
names stay in the public repo's `.gitignore` and are refused by the hook and CI, so a stray
copy can't be committed there.

## Record schema

One object per show in `items`, newest first. The master file wraps them:

```json
{ "exported": "2026-09-06", "count": 56, "items": [ ... ] }
```

| field | type | notes |
|---|---|---|
| `band` | string | the act the person names — the headliner, or the opener they came for |
| `headliner` | string | who closed the night, **only when it wasn't `band`** (e.g. band `Flat Black`, headliner `Godsmack`); empty otherwise. For festivals with a lead-act `band`, the main-stage closer. |
| `support` | string | everyone else on the bill, comma-separated, best-known first; parentheticals allowed: `Shadows Fall (co-headline)`. Co-headlines are marked here, not in `headliner`. |
| `tour` | string | tour or event name |
| `venue` | string | the name on the ticket that night, not the current name |
| `city` | string | `City, ST` |
| `date` | string | `YYYY-MM-DD` |
| `status` | string | see below |
| `seat` | string | private |
| `companions` | string | comma-separated names — **the only place a person's name may appear** |
| `tags` | string | comma-separated: genre, `festival`, `acoustic`, `comedy`, `food`, `upcoming` … |
| `rating` | number | 0–5 |
| `link` | string | private |
| `notes` | string | published — the detail that makes the night specific |
| `question` | string | published — what's still unresolved; drives "Still to find out" |
| `id` | string | `seed-<band10>-<date>`; generated if missing |
| `public_after` | string | optional, private. `YYYY-MM-DD`: keep the show off the public site until this date, even after it's attended (an embargoed taping, a surprise). Omit it otherwise. |

Identity is `band` + `date`. Splitting comma lists follows the app's rule: split on commas
that are not inside parentheses.

## Status values

| status | meaning | public? |
|---|---|---|
| `wishlist` | want to go, no ticket | no |
| `tickets` | ticket in hand, night not yet happened | no |
| `attended` | was there | yes |
| `missed` | had a ticket or a plan, didn't go | yes, stamped MISSED |

Rules the app applies: "shows seen" counts `attended`; "ahead" counts `tickets` + `wishlist`;
"got away" counts `missed`; artists / venues / cities / the year bar exclude `missed`.
When a show passes: `tickets` → `attended` or `missed`, and remove the `upcoming` tag.

## Privacy contract

The public set is produced only by `build/build.py`, which:

1. keeps rows whose status is `attended` or `missed`, whose date is not in the future, and
   whose `public_after` date (if any) has arrived;
2. drops `seat`, `companions`, `link`, `id`, `public_after` (`headliner` and `support` are published);
3. collects every name that appears in any `companions` field in the master and refuses to
   build if any of those names appears in a published field (`notes`, `question`, `tour`,
   `support`) — so a companion cannot leak through prose;
4. bakes `docs/index.html` with `PUBLIC = true`, which hides the solo stat, the who-with filter,
   the "ahead" count, and the "went with" block.

The pre-commit hook and the CI workflow run `build/build.py --check`, which fails if any
committed file is stale relative to the master or if a private filename is staged.

An embargoed show appears only when a build runs on or after its `public_after` date — nothing
rebuilds on its own, so rebuild and push once the date passes.

What this does **not** protect: prose that identifies someone without naming them ("went with my
wife"). Keep that kind of phrase out of `notes`; put people in `companions` only.

## Build and check

```
python3 build/build.py            # regenerate everything from the master
python3 build/build.py --check    # exit 1 if anything is stale; exit 2 on a privacy hit
```

Typical change:

1. Edit `stub-pile-data.json` in the private repo (or commit the app's Export → .json there as the new master).
2. Bump `exported` to today; the build fixes `count`.
3. `python3 build/build.py` and read the summary line — the counts should match what you expect.
4. Commit and push the private repo. Commit and push `public/` and `docs/` in the public repo if they changed; the hook re-runs the check.

If the person edited shows inside the app, their edits are only in that page's memory. Have
them Export → .json and treat that download as the new master before doing anything else.

## Working without the repo

In a plain chat session, the master is whatever JSON the person shares. Return the full
updated JSON (same shape, newest first), state the counts, and tell them to commit it to the
private repo as `stub-pile-data.json` and run the build. Don't produce a public copy by hand — the build is
the only path that applies the privacy contract.
