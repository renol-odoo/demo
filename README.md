# Odoo Workshop: from bug report to merged PR

Welcome! Today you'll do what an Odoo developer does every day. You'll get a
ticket from a Product Owner, find the bug in an Odoo module, fix it, **prove it is
fixed with an automated test**, and submit your work as a Pull Request (PR) for
review.

You don't need to know Odoo beforehand. You do need to read code, search, and
reason about it, which you already know how to do.

**Duration:** 60 to 90 minutes. **Odoo version:** Community, `master` branch
(the development version).

---

## 1. The challenges

This repository contains 3 small Odoo modules, used by a fictional campus.
Each one has **one bug**. Pick **one** challenge based on your preferences
(sorted from the easiest to the hardest):

| Topic | Module | Spec | Difficulty |
|-------|--------|------|------------|
| Backend, fields & business logic | `campus_library` | [specs/01_campus_library.md](specs/01_campus_library.md) | ⭐ |
| Security, user groups & access rights | `campus_equipment` | [specs/02_campus_equipment.md](specs/02_campus_equipment.md) | ⭐⭐ |
| User interface, views & JavaScript | `campus_event` | [specs/03_campus_event.md](specs/03_campus_event.md) | ⭐⭐⭐ |

Each spec has two parts:
* the **functional specification** written by the Product Owner: how the feature
  *should* behave;
* the **ticket**: what the user reports as broken.

> You are done when (1) the behavior described in the spec works in the UI,
> (2) an automated test fails without your fix and passes with it, and (3) your
> PR has been approved by a Product Owner and a code reviewer.

---

## 2. Odoo in 5 minutes

* An Odoo **module** (or *addon*) is a Python package with a `__manifest__.py`
  that declares its name, dependencies and the data files it loads.
* **Models** (`models/*.py`) are Python classes mapped to PostgreSQL tables
  by the ORM. Each class attribute `fields.Xxx(...)` is a column, or a computed value.
* **Views** (`views/*.xml`) describe how records are displayed: `list`, `form`,
  `search`, ... Menus and actions are XML records too.
* **Security** (`security/`) defines the **user groups** and the **access rights**
  (`ir.access.csv`: who can do what on which model, and on which records).
* The **web client** is written in JavaScript with the [**OWL**](https://odoo.github.io/owl/) framework
  (`static/src/`). Field widgets are OWL components.
* **Tests** live in `tests/` (Python, run by the server) and `static/tests/`
  (JavaScript, run in a browser with the **Hoot** test framework).

```
campus_xxx/
├── __manifest__.py      # module description, dependencies, data files
├── models/              # Python business logic (ORM)
├── views/               # XML views, actions, menus
├── security/            # groups (XML) & access rights (ir.access.csv)
├── demo/                # demo data (only loaded with --with-demo)
├── static/src/          # JavaScript / OWL components & templates
├── static/tests/        # JavaScript tests (Hoot)
└── tests/               # Python tests
```

---

## 3. Setup

Your machine needs an **[Odoo Community](https://github.com/odoo/odoo)**
checkout (`odoo/`) and a running **PostgreSQL**. [Installation gide](https://www.odoo.com/documentation/master/administration/on_premise/source.html)

You also need a **GitHub account**. Give your GitHub username to the
facilitator: you'll receive an invitation to collaborate on this repository (by
e-mail, or at <https://github.com/renol-odoo/demo/invitations>). **Accept it**,
otherwise you won't be able to push your branch.

Then, clone **this repository** next to your Odoo checkout. Everyone
pushes their branches to the same repository, like Odoo developers do.
Pick **one** way to authenticate with GitHub:

* **HTTPS** (easiest if you have nothing set up): install the
  [GitHub CLI](https://cli.github.com/), then log in once. It configures `git`
  for you:

  ```bash
  gh auth login               # GitHub.com → HTTPS → Login with a web browser
  git clone https://github.com/renol-odoo/demo.git
  ```

* **SSH** (if you already have an
  [SSH key on GitHub](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account)):

  ```bash
  git clone git@github.com:renol-odoo/demo.git
  ```

Create a database with the workshop modules **and their demo data**:

```bash
cd odoo
git switch master
./odoo-bin --addons-path=addons,../demo/addons -d demo --with-demo --dev=all -i base,web
```

> For windows users, you might have to add those options to allow connection to the postgerSQL db: `-r dbuser -w dbpassword`

Open <http://localhost:8069> and log in with `admin` / `admin`.

`--dev=all` reloads the server when you change Python files and re-reads XML
views. See the [command-line reference](https://www.odoo.com/documentation/master/developer/reference/cli.html).

**Developer mode:** add `?debug=1` to the URL, e.g. `http://localhost:8069/odoo?debug=1`.
It unlocks the *Settings → Technical* menu, where you can inspect models, fields,
views, groups and access rights. Use it!

---

## 4. The workflow: the life of a Pull Request

Follow these steps in order.

### Step 1: Understand the request
Read the spec **and** the ticket. What is the expected behavior? Which user,
which screen, which data?

### Step 2: Reproduce the bug
Reproduce it **in the UI**, following the steps of the ticket. A bug you cannot
reproduce is a bug you cannot fix (or prove fixed).

### Step 3: Create a branch
Never work directly on `master`:

```bash
git switch -c master-<target_module>-<short_description>-<your-initials>
```

The tickets come from customers on the stable version **20.0**. To keep things
simple, we fix them on `master`. In reality, the fix goes to the oldest
supported version that has the bug (20.0), then is forward-ported to the newer
ones.

### Step 4: Find the root cause
Read the code of the module. Form hypotheses, check them (in the code, in
developer mode, with `print()` / `console.log()` / the debugger...).
Look for the **root cause**, not a workaround that hides the symptom.

### Step 5: Write a test that reproduces the bug
Before fixing, write an automated test that **fails** because of the bug.
Each module already has tests you can use as an example.

* Python tests: `tests/test_*.py`. Don't forget to import new test files in
  `tests/__init__.py`.
* JavaScript tests: `static/tests/*.test.js`.

Run the tests of your module:

```bash
# Python tests (+ the module's JS tests) of one module
./odoo-bin --addons-path=addons,../demo/addons -d demo \
           --test-tags=/campus_library --stop-after-init

# if you changed Python fields, XML or CSV files, add "-u <module>" to update the module first
./odoo-bin --addons-path=addons,../demo/addons -d demo \
           -u campus_library --test-tags=/campus_library --stop-after-init
```

With `-u`, the JavaScript tests are not run: run them without it.

JavaScript tests can also be run in your browser (easier to debug):
open <http://localhost:8069/web/tests?debug=assets> and filter on `@campus_event`.

> Running JS tests from the command line requires Google Chrome/Chromium and the
> Python package `websocket-client`.

### Step 6: Fix the bug
Make the **smallest** change that fixes the root cause. Run your test again:
it must now pass, and all the other tests too. Check the UI again.

### Step 7: Commit
Odoo uses a [commit message convention](https://www.odoo.com/documentation/master/contributing/development/git_guidelines.html):

```
[FIX] <module_name>: <short summary>

- How to reproduce: the steps that show the bug
- Cause: the technical reason of the bug
- Solution: what you changed, and why
```

Tags: `[FIX]` bug fix, `[IMP]` improvement, `[ADD]` new module, `[REF]`
refactoring, ...

```bash
git add -A                  # review what you commit!
git commit                  # use --amend to update your last commit
git push -u origin <your-branch>
```

You can push your own branches, but `master` is protected: only the
facilitator can merge into it, and only through a reviewed Pull Request.

### Step 8: Open the Pull Request
On GitHub, open a PR from your branch against `master`. In the description,
link the ticket and explain:
* **Description of the issue**: what was broken, steps to reproduce;
* **Root cause**: why it was broken;
* **Fix**: what you changed and why this is the right place;
* **Tests**: what your test checks.

**Continuous integration.** Like Odoo's [runbot](https://runbot.odoo.com),
GitHub Actions builds every push to your PR (see the *Checks* tab):

* **`ci/runbot`**: installs the 3 modules with demo data on a fresh database
  (Odoo Community `master`), and runs their Python and JavaScript tests. Any
  `ERROR` in the log makes the build red. The full log is available as an
  artifact of the run.
* **`ci/style`**: checks the Python code style with [ruff](https://docs.astral.sh/ruff/)
  and Odoo's rules (whitespace, blank lines, imports, ...), and that each
  commit message follows `[TAG] module: summary`. To check the style locally,
  from this repository: `pip install ruff`, then `ruff check addons`
  (add `--fix` to fix most issues automatically).
* **`runbot/ui (live 20 min)`**, on demand: add the **`live`** label to the PR
  (*Labels* in the right column) and the Odoo of the PR is served online for
  20 minutes; a comment in the PR gives its link. Reviewers can check the fix in
  the UI without setting anything up. Log in with any user (`admin`, `alice`,
  `bob`, ...) and the password given by the facilitator. The live build stops
  on the next push, or when the PR is closed, and then removes the label: add
  it again to get a new one.

`ci/runbot` and `ci/style` must be green before your PR can be merged. Red?
Open the failing job, read the log, fix, then `git commit --amend` and
`git push --force-with-lease`: a new build starts, and the previous one is
cancelled.

### Step 9: Code review
Every PR needs **2 approvals**, from 2 different people with 2 different roles.
Review the PRs of other teams, playing one role on each, and answer the comments
on yours:

* **Product Owner** (functional review): does the fix do what the spec and the
  ticket ask? Add the `live` label to the PR, wait for the link, and follow the
  ticket's steps in the live Odoo. Check the acceptance criteria of the spec.
* **Code reviewer** (technical review): read the diff. Typical questions:
  * Does the test fail without the fix? (Did *you* check it?)
  * Is this the root cause or a workaround?
  * Could the fix break something else?
  * Is the commit message clear for someone who reads it in 2 years?

Say which role you play in your review comment. When the PR is good, the
reviewer **approves** it (*Files changed → Review changes → Approve*). If
changes are needed, the reviewer picks *Request changes*, and the author pushes
a new version of the commit:

```bash
git commit --amend          # keep one clean commit
git push --force-with-lease
```

### Step 10: Merge the Pull Request
Developers don't merge their own PRs: at Odoo, a bot called the *mergebot*
merges once the reviewers give their approval. Here, the **facilitator** plays the
mergebot. Once your PR has been **approved** by the Product Owner and the code reviewer:

1. **Rebase on the latest `master`.** Other teams may have merged their work
   since you created your branch:

   ```bash
   git fetch origin
   git rebase origin/master
   # conflict? fix the files, then: git add <files> && git rebase --continue
   git push --force-with-lease
   ```

   If another team already merged a fix for the **same bug**, compare both
   fixes. Is yours better, or does your test cover a case theirs doesn't? If
   not, close your PR with a comment linking theirs: duplicates happen in real
   life too!
2. **Tell the facilitator your PR is ready.** They check it and merge it with
   **Rebase and merge**: Odoo keeps a linear history, no merge commits. Your
   branch is deleted automatically after the merge.
3. Update your local `master` and check the merged fix is there:

   ```bash
   git switch master
   git pull
   git log --oneline -3
   ```

🎉 Your fix is in `master`: the task can be closed.

---

## 5. Useful references

* Odoo developer documentation: <https://www.odoo.com/documentation/master/developer.html>
* The Odoo source code is the best documentation. Look at how the standard
  modules do it (`odoo/addons/*` and `odoo/odoo/addons/base`), e.g.:
  * groups & access rights: `addons/hr_attendance/security/`
  * field widgets: `addons/web/static/src/views/fields/` (e.g. `badge/`)
  * JS tests: `addons/web/static/tests/views/fields/`
  * computed fields: search for `@api.depends` in `addons/`
* `grep` (or `git grep`) is your best friend: `git grep -n "ir.access" -- addons/hr*`

Good luck, and have fun! 🐞
