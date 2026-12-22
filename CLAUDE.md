# Zinapsia — maintenance (Odoo modules)

Project memory for the `maintenance` repository: existing Zinapsia modules that
are maintained over time (bug fixes, small improvements, version upgrades).
Most work here is **modifying existing code**, not creating new modules, so the
rules favor small, safe, reviewable changes.

This repo is a **module development repo**: every module folder has its own
`__manifest__.py`.

- Local path (macOS): `/Volumes/ExternalSSD/devzinapsia/maintenance`
  (equivalent to `$ZINAPSIA_MODULES_ROOT/maintenance`).

## Company info (used in every manifest / LICENSE / README)

- Legal name: Zinapsia SRL (only in the LICENSE copyright line).
- Manifest `author` / README "Credits > Authors": just "Zinapsia" (no "SRL");
  it must match exactly across all modules or the Apps list splits authors.
- Website: https://www.zinapsia.com
- Dev contact: dev@zinapsia.com
- GitHub org: https://github.com/devzinapsia
- This repo: https://github.com/devzinapsia/maintenance

## Local paths (per machine, never hardcoded here)

Read `~/.claude/local-paths.env` at the start of every session. Keys:
`ODOO_19_SRC`, `ODOO_18_SRC`, `ODOO_19_ENTERPRISE_SRC`,
`ZINAPSIA_MODULES_ROOT`, `ZINAPSIA_CLIENTS_ROOT`, `ZINAPSIA_DB_BACKUPS_ROOT`.
If a key you need is missing, ask the user before continuing; never guess a
path. Works the same on macOS and on Windows (Git Bash); on plain PowerShell
flag it, since the commands in this file are bash/POSIX.

- Odoo source matching the branch: used for tests and to confirm real
  view/menu/xml ids and model/field names before writing any xpath or
  override (never from memory).
- Enterprise source: only to inspect Enterprise-only apps; confirm the
  client's edition before depending on anything Enterprise.
- **Always confirm the current git branch** (`git branch`) and match it to the
  Odoo version: `19.0` -> `ODOO_19_SRC`, `18.0` -> `ODOO_18_SRC`. Don't assume
  the checked-out branch is the right one. The same module can live on several
  version branches; a fix may need to be repeated (forward/back-port) on each,
  but only when the user asks.
- Before creating a fresh test database, check `ZINAPSIA_DB_BACKUPS_ROOT` for a
  dump of the right Odoo version/client; reproducing a client bug on a real
  backup is usually better than on an empty database.

## Working on existing code (the main rule of this repo)

- **Read before touching.** Understand the module (manifest, models, views,
  security, tests, README, git log of the files involved) before changing it.
- **Keep diffs minimal.** Do not reformat, rename, reorder or "clean up"
  existing code while fixing something else. The original file style wins over
  these guidelines in existing files; apply the rules in this file to new code.
  Cleanups go in their own `[CLN]` / `[LINT]` commit, and only when asked.
- **Reproduce first.** For a bug, write a failing test (or a reproducible shell
  snippet) before the fix, then show it passing after.
- **No behavior changes beyond the request.** If you notice a different bug or
  an improvement, report it at the end; don't fix it silently.
- **Be careful with data.** A change to a field (type, name, required,
  selection values), a constraint, or a model name can break existing data.
  Check whether a migration script (`migrations/<version>/pre-` or
  `post-migration.py`) is needed, and say so before implementing.
- **Bump the manifest `version`** (`19.0.x.y.z`) whenever a change needs a
  module update (new fields, views, data, security, migration), so the client's
  server runs the update.
- **Check dependents.** Before changing a field, method or view id, search the
  repo (and the client's submodules if known) for other modules that use it.
- **Update the docs that describe behavior:** `readme/*.rst` and `README.rst`
  when behavior or configuration changes; add translations for any new or
  changed UI string.
- For third-party code (`ingadhoc/*`, `OCA/*`), never modify it; extend it from
  this repo.

## Things to always ask — don't assume, don't skip

1. **Brand-new module**: `auto_install = True` or opt-in (`False`, default)?
2. **New standalone model with its own ABM**: does it need chatter
   (`mail.thread` / `mail.activity.mixin`)? Which fields are search filters
   and which default group-by options?
3. **New field on an existing model** (`account.move`, `res.partner`...):
   searchable? group-by? optional list column (`optional="hide"`)?
4. **Fix vs. feature**: if a request looks like a behavior change rather than a
   bug fix, confirm it before implementing.

## Module development rules

### Module folder naming
English, snake_case, descriptive. Technical name only (folder, package,
xmlids); the manifest `name` is Spanish.

### Standard module contents (every module)

    <module_name>/
    ├── __init__.py
    ├── __manifest__.py
    ├── LICENSE                    (full AGPL-3 text, same as repo root)
    ├── README.rst                 (what it does, how to configure, how to use)
    ├── models/
    ├── views/
    ├── security/
    ├── data/                      (config/seed data, noupdate="1")
    ├── i18n/                      (.pot, es.po, es_AR.po, no empty msgstr)
    ├── static/description/index.html
    ├── readme/                    (DESCRIPTION.rst, CONFIGURE.rst, USAGE.rst)
    └── tests/

`README.rst` is built from the `readme/*.rst` fragments (OCA convention), plus
a "Bug Tracker" section linking to this repo's GitHub URL and "Credits >
Authors" listing "Zinapsia". `static/description/index.html` alone is not
enough. When touching an older module that lacks some of this, do not retrofit
it silently: list what is missing and ask.

### Manifest (mandatory on new modules)
- `license`: `"AGPL-3"`, `author`: `"Zinapsia"`,
  `website`: `"https://www.zinapsia.com"`.
- `name` and `summary` are written directly in **Spanish** (no po entry),
  e.g. `"name": "Notificaciones de vencimientos de pago"`. Mirror it in the
  README title and in `index.html` (`<title>`, `<h2 class="oe_slogan">`).
- Existing modules: do not rename the manifest `name` or change `author`
  unless separately asked.

### Coding language rules (strict)
1. All Python/XML/JS code and ALL comments/docstrings: English.
2. UI-facing strings (`string=`, menu/action `name=`, help): English source,
   fully translated in `es.po` and `es_AR.po`, no empty `msgstr`. Exception:
   manifest `name`/`summary`.
3. Business seed values may stay in Spanish when they are proper nouns or
   client-facing terms; confirm case by case.
4. Label capitalization: sentence case only ("Agreed payment method").
   Applies to English source and Spanish translations.

### Odoo conventions (check the version of the branch)
- Odoo 18/19 view syntax: `<list>` (not `<tree>`), `invisible="..."` and
  `readonly="..."` as direct attributes, never `attrs={}`.
- Odoo 19: SQL constraints with `models.Constraint(...)`; Odoo 18 still uses
  `_sql_constraints`. Confirm the exact signature in the matching source.
- Never assume a view id, menu id or xpath from memory: confirm against the
  matching Odoo source or a sibling module; otherwise leave a `TODO` and flag
  it.
- `account.move` has one shared form for all `move_type`: scope fields with
  `invisible="move_type not in (...)"`, don't duplicate views.
- Optional list columns: `optional="hide"`. Group By in search views is
  available, not auto-activated, unless asked.
- Use `Command.set` (replace), not `Command.link`, when syncing relational
  fields from another source.
- Prefer reusing core fields with obvious names (e.g. `invoice_ids` on
  payments) over new custom technical fields.
- If a module needs to interoperate optionally with a third-party module that
  is not installed everywhere, build a bridge module
  `<base_module>_<other_module>` (`depends=[base, other]`,
  `auto_install=True`) instead of a hard dependency or defensive
  `if field in self._fields` checks.

### Security patterns
- `ir.model.access.csv`: read for `account.group_account_invoice`, full CRUD
  for `account.group_account_manager`; adapt to the module's domain.
- Multi-company models: `ir.rule` with
  `['|', ('company_id', '=', False), ('company_id', 'in', company_ids)]`.
- Never log secrets (tokens, API keys, passwords).

### Emails
Outgoing mail is static HTML in third-party clients. Do not use Font Awesome
glyphs or inline `data:image/svg+xml` images. For "open this record" links,
make the record's own text the hyperlink:

    from markupsafe import Markup
    link = Markup('<a href="%s" title="%s">%s</a>') % (url, "view document", label)

Use `↗` as plain text only when there is nothing natural to hyperlink.

### Testing & validation before showing a diff
1. `python3 -m py_compile` on all changed `.py` files (on Windows Git Bash,
   check whether `python` or `python3` is the right interpreter first).
2. Well-formed XML check on all changed `.xml` files.
3. `TransactionCase` tests for the fixed bug or the changed behavior, plus the
   existing tests of the module still passing. External HTTP calls mocked.
4. **Always run the install/update/uninstall cycle** against the matching local
   Odoo source and a local test database: install (or update `-u` an existing
   install, which is the realistic case here), verify active (`--stop-after-init`
   exits cleanly and/or `ir.module.module` state is `installed`), uninstall,
   install again. Report each step explicitly. If there is no test database,
   ask what is needed; do not skip silently.
5. Run the "Security validation" checklist and the second look; report them.
6. For client-specific bugs, test against the client's real third-party
   modules: point a temporary `--addons-path` at their deployment submodules
   (`$ZINAPSIA_CLIENTS_ROOT/<client>/ingadhoc/*`, `.../OCA/*`) and use a
   restored backup when available. Reading and installing those for diagnosis
   is fine; never modify them.

## Security validation (mandatory on every change)

Every change, however small, goes through this checklist before the diff is
shown. Report the result explicitly ("Security review: no findings" or the list
of findings); never skip it silently. If a finding is outside the scope of the
request, report it and do not fix it without asking.

### Checklist for the changed code
1. **Access control.** New or changed models have `ir.model.access.csv` rows
   with the least privilege that works; no `perm_*` granted to
   `base.group_user` or empty groups unless intended. Multi-company and
   per-user data have `ir.rule`. Check that new fields don't expose data that
   the model's groups were meant to protect (use `groups=` on sensitive
   fields).
2. **`sudo()` and `with_user`/`with_context`.** Every `sudo()` needs a reason
   in a comment, the narrowest possible scope (specific record, specific
   operation), and must never run on user-controlled ids without checking the
   user may access that record first. Never `sudo()` just to make an access
   error go away.
3. **SQL.** No string formatting or concatenation into `cr.execute`. Use
   parameters (`%s`) or `odoo.tools.SQL`; identifiers only from fixed
   whitelists. Never build domains or `order=`/`groupby` from raw user input
   without validation.
4. **Code execution.** No `eval`, `exec`, `pickle`, `yaml.load` (use
   `safe_load`), `subprocess` with `shell=True`, or `__import__` on external
   data. Where evaluating expressions is unavoidable, use `safe_eval` and
   explain why.
5. **XSS and HTML.** `Markup` only for strings that are fully escaped or built
   with `Markup.format`/`%` on escaped parts; never wrap user data in `Markup`
   directly. In QWeb, never `t-raw`; use `t-out` and leave escaping on. Check
   `fields.Html` sanitization stays on (`sanitize=True`) unless there is a
   documented need. Chatter/email bodies built from user data are escaped
   (`html_escape`).
6. **Controllers and routes.** `auth='public'` or `auth='none'` only when
   justified, never on routes that read or write business data without their
   own strong check. Keep CSRF on for POST (`csrf=True` default); `type='http'`
   with `csrf=False` needs a written reason. Validate and type-check every
   parameter; verify the record belongs to the caller (IDOR), including access
   tokens compared with `consteq`.
7. **Files and paths.** Uploaded filenames and paths are never used raw: no
   path traversal (`..`), no writing outside the filestore, check content type
   and size. Don't trust the client's MIME type or extension.
8. **Outgoing HTTP (SSRF).** Calls to URLs that a user can influence use a
   whitelist or validate scheme and host (no internal/link-local addresses),
   set a `timeout`, verify TLS (never `verify=False`), and don't follow
   redirects blindly.
9. **Secrets and personal data.** No tokens, passwords, API keys or personal
   data in the repo, logs, error messages, chatter, test fixtures or
   `README`. Secrets live in protected settings (`groups="base.group_system"`)
   or environment/`ir.config_parameter` with restricted access, never in
   `data/` XML. Mask them when displayed. Don't log full payloads from
   external services.
10. **Templates and rendering.** `mail.template` and report bodies don't render
    user-supplied template code; dynamic placeholders only from trusted
    fields. Be careful with `inline_template` and `inline_template`-style
    fields editable by non-admin users.
11. **Server actions and automation.** Don't create server actions or
    automated rules with Python code editable by non-admin groups.
12. **Dependencies.** Don't add a new Python package, JS library or external
    URL/CDN without asking. If one is added, pin the version, state the
    license, and check for known vulnerabilities (see tooling below).
13. **Error handling.** Don't swallow exceptions around security checks
    (`except Exception: pass`); errors shown to users don't leak stack traces,
    SQL, paths or other users' data. Use `AccessError`/`UserError` correctly.
14. **Mass operations.** Wizards and cron jobs that act on many records
    respect the caller's rights and companies, are idempotent, and don't
    expose cross-company data.

### Static analysis tooling (ask before installing anything)
If available, run on the changed files and report the output:
- `bandit -r <module>` for Python security issues.
- `pip-audit` (or `pip list --outdated` plus advisories) when a requirement
  was added or changed.
- `semgrep --config auto <module>` if the user has it installed.
Do not install tools or change the user's environment without asking; if a tool
is missing, say so and continue with the manual checklist. Treat tool output as
leads to confirm, not as verdicts: explain real findings and justify or dismiss
false positives.

### Second look (additional review pass)
Before showing the diff, do a **separate review pass** with a different stance
from the one used to write the change: reread the full diff as a hostile user
and as a skeptical code reviewer, and answer in writing:
- What could an unprivileged user, a portal/public user, or a user from another
  company do with this change that they could not do before?
- What happens with empty, huge, malformed or malicious input?
- What did this change break for existing data, other modules and other
  companies?
- Which assumption am I making that I haven't verified in the Odoo source or
  with a test?
When Claude Code offers it, use a fresh-context reviewer for this pass (a
subagent, or the built-in `/security-review` command) so the check doesn't
inherit the author's blind spots, and include its findings in the report. For
changes that touch access rights, controllers, `sudo()`, SQL, payments,
authentication, or anything exposed to portal/public users, a second look is
**required**, not optional, and the user decides whether it is enough or wants
a human review before merging.

### Security tests
For any fix that closes a vulnerability or changes access, add tests with a
non-privileged user (`new_test_user` / `with_user`) that prove: the allowed
user can do the action, the forbidden user gets `AccessError`, and the other
company's data is not visible. Use the manual `try/except` pattern when state
must be inspected after the error.

### If a vulnerability is found
Stop and tell the user first. Describe it without exploit detail in commit
messages, issues or PR text (use "[FIX] module: restrict access to X"). Don't
publish a fix to a public repo or branch before the user decides how to handle
disclosure and deployment to clients.

## Git guidelines (Odoo conventions, adapted to Zinapsia)

Based on Odoo's git guidelines:
https://www.odoo.com/documentation/19.0/contributing/development/git_guidelines.html

`user.name` and `user.email` must be defined in the local git config.

### Commit message structure

    [TAG] module: describe your change in a short sentence (ideally < 50 chars)

    Long description: the WHY of the change, technical choices if any,
    wrapped at about 72 columns.

    References (if any)

### Tags
- `[FIX]` bug fixes (the most common tag in this repo).
- `[IMP]` improvements: incremental changes not covered by another tag.
- `[ADD]` adding a new module (only for the module's first commit).
- `[REF]` refactoring: a feature heavily rewritten.
- `[REM]` removing resources: dead code, views, modules.
- `[MOV]` moving files: use `git mv` and do not change the content in the same
  commit, so history is kept; also moving code between files.
- `[REV]` reverting a commit that caused issues or is not wanted.
- `[PERF]` performance patches.
- `[CLN]` code cleanup.
- `[LINT]` linting passes.
- `[I18N]` translation-only changes. Translations that accompany a fix or
  feature go in that same commit (they are mandatory here).
- `[REL]`, `[MERGE]`, `[CLA]`: not used day to day here.

### Module name
Use the **technical** name, since functional names change. One module per
commit; a change that touches several modules is split into one commit per
module so each can be reverted alone. If a commit really spans modules, list
them or write `various`.

### Short description (header)
- Self-explanatory and with the reason; never single words like "bugfix" or
  "improvements".
- Written so it makes a valid sentence when applied ("this commit will ...").
  Good: `[FIX] sales_base: keep pricelist currency on mass update`.
  Imperative mood, lowercase after the colon, no trailing period.
- Ideally under 50 characters; never over 72 for the whole line.

### Full description (body)
- Explain **why** first (what was failing, for whom, how to reproduce); the
  what can be read in the diff. Explain the what only when there were technical
  choices, and then say why that option.
- End with references, one per line, when they exist: `task-123`,
  `Fixes #123`, `Closes #123`, `opw-123`. Use only the ones the user gives you;
  never invent numbers.

### Granularity and flow
- One logical change per commit; atomic, module installable, tests green.
  Don't mix cleanup or reformatting with functional changes.
- Keep diffs minimal and don't touch unrelated files.
- Work on the branch that matches the Odoo version of the task. If a feature
  branch is used, prefix it with the base branch: `19.0-<short-topic>`.
- Always show `git status`, the full `git diff` and the result of the
  "Security validation" section (checklist, tooling output and second look)
  before committing.
- **Never commit or push without explicit user confirmation, every time.**
  Ask before each push to `origin/<branch>`.
- Deploying to a client (updating the submodule pointer in their repo, odoo.sh
  branches) is a separate step done only when the user asks.

## Hard-won Odoo debugging lessons

- `.po` `#:` occurrence comments matter: the loader uses them to decide which
  record gets the `msgstr`. A new `ir.actions.server` reusing an existing
  label is not auto-translated; add its own
  `#: model:ir.actions.server,name:<module>.<xml_id>` line under the msgid in
  every `.po`/`.pot`.
- A `related=` field without its own `string=`/`help=` still gets its own
  `ir.model.fields` row: add `#:` references for both fields (e.g. company and
  `res.config.settings`). `domain=` is not inherited by related fields on
  `res.config.settings`; repeat it explicitly.
- `assertRaises` rolls back everything done before the exception. To inspect
  state after an expected exception, use manual `try/except` + `self.fail`.
- When overriding a method that other installed modules also override (e.g.
  `account.payment.action_post()`), verify the real MRO owner with
  `inspect.getsourcefile(type(record).method_name)` in `odoo-bin shell` before
  debugging logic that may never run.
- Third-party modules sometimes add their own unnamed `<notebook>` (e.g.
  `l10n_latam_check` on `account.payment`); check the resolved view with
  `get_view(...)` before assuming a tab landed correctly; use
  `position="move"` plus a high view `priority` if needed.
- Checkbox inside a `<setting>` with its own non-bold label: plain
  `<field name="x"/>` followed by `<label for="x" class="fw-normal me-1"/>`, no
  wrapper div. Copy point_of_sale's "Show product images" verbatim; don't use
  inline `style` (it is dropped) or `o_setting_left_pane`/`right_pane`.
- "I pushed the fix and it's still broken": before blaming the code, confirm a
  rebuild ran. Check the module's installed version in Apps against the
  manifest in the latest commit; if it matches but behavior is old, the
  workers may still hold old Python in memory and need an explicit rebuild.
