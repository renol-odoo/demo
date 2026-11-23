# Odoo Workshop: from bug report to merged Pull Request

Welcome! Today you'll do what an Odoo developer does every day. You'll get a
ticket from a Product Owner, find the bug in an Odoo module, fix it, **prove it is
fixed with an automated test**, and submit your work as a Pull Request (PR) for
review.

You don't need to know Odoo beforehand. You do need to read code, search, and
reason about it, which you already know how to do.

**Duration:** 60 to 90 minutes. **Odoo version:** 20.0 Community.

---

## 1. The challenges

This repository contains 3 small Odoo modules, used by a fictional campus.
Each one has **one bug**. Pick **one** challenge (your facilitator may assign it):

| # | Topic | Module | Spec & ticket |
|---|-------|--------|---------------|
| 1 | Security, user groups & access rights | `campus_equipment` | [specs/01_campus_equipment.md](specs/01_campus_equipment.md) |
| 2 | User interface, views & JavaScript | `campus_event` | [specs/02_campus_event.md](specs/02_campus_event.md) |
| 3 | Backend, fields & business logic | `campus_library` | [specs/03_campus_library.md](specs/03_campus_library.md) |

Each spec has two parts:
* the **functional specification** written by the Product Owner: how the feature
  *should* behave;
* the **ticket**: what the user reports as broken.

> You are done when (1) the behavior described in the spec works in the UI,
> (2) an automated test fails without your fix and passes with it, and (3) your
> PR has been reviewed.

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
* The **web client** is written in JavaScript with the **OWL** framework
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

Your machine has (or your facilitator gives you) an Odoo 20.0 Community
checkout (`odoo/`) and a running PostgreSQL. Clone **your fork** of this repository next to it:

```bash
git clone <url-of-your-fork> odoo-workshop
cd odoo-workshop
```

Create a database with the workshop modules **and their demo data**:

```bash
cd ../odoo
./odoo-bin --addons-path=addons,../odoo-workshop/addons \
           -d workshop --with-demo \
           -i campus_equipment,campus_event,campus_library \
           --dev=xml,reload
```

Open <http://localhost:8069> and log in with `admin` / `admin`.

`--dev=xml,reload` reloads the server when you change Python files and
re-reads XML views, which saves time.

**Developer mode:** add `?debug=1` to the URL, e.g. `http://localhost:8069/odoo?debug=1`.
It unlocks the *Settings → Technical* menu, where you can inspect models, fields,
views, groups and access rights. Use it!

---

## 4. The workflow: the life of a Pull Request

Follow these steps in order. Your facilitator will check them during the review.

### Step 1: Understand the request (≈ 10 min)
Read the spec **and** the ticket. What is the expected behavior? Which user,
which screen, which data?

### Step 2: Reproduce the bug (≈ 10 min)
Reproduce it **in the UI**, following the steps of the ticket. A bug you cannot
reproduce is a bug you cannot fix (or prove fixed).

### Step 3: Create a branch
Never work on the main branch:

```bash
git switch -c 20.0-campus_library-fix-due-date-<your-initials>
```

### Step 4: Find the root cause (≈ 15-20 min)
Read the code of the module. Form hypotheses, check them (in the code, in
developer mode, with `print()` / `console.log()` / the debugger...).
Look for the **root cause**, not a workaround that hides the symptom.

### Step 5: Write a test that reproduces the bug (≈ 15 min)
Before fixing, write an automated test that **fails** because of the bug.
Each module already has tests you can use as an example.

* Python tests: `tests/test_*.py`. Don't forget to import new test files in
  `tests/__init__.py`.
* JavaScript tests: `static/tests/*.test.js`.

Run the tests of your module:

```bash
# Python tests (+ the module's JS tests) of one module
./odoo-bin --addons-path=addons,../odoo-workshop/addons -d workshop \
           --test-tags=/campus_library --stop-after-init

# if you changed Python fields, XML or CSV files, add "-u <module>" to update the module first
./odoo-bin --addons-path=addons,../odoo-workshop/addons -d workshop \
           -u campus_library --test-tags=/campus_library --stop-after-init
```

JavaScript tests can also be run in your browser (easier to debug):
open <http://localhost:8069/web/tests?debug=assets> and filter on `@campus_event`.

> Running JS tests from the command line requires Google Chrome/Chromium and the
> Python package `websocket-client`.

### Step 6: Fix the bug
Make the **smallest** change that fixes the root cause. Run your test again:
it must now pass, and all the other tests too. Check the UI again.

### Step 7: Commit (≈ 5 min)
Odoo uses a [commit message convention](https://www.odoo.com/documentation/20.0/contributing/development/git_guidelines.html):

```
[FIX] campus_library: <short summary, < 50 chars, imperative>

<Why: describe the bug and how to reproduce it>

<How: explain the root cause and the fix>
```

Tags: `[FIX]` bug fix, `[IMP]` improvement, `[ADD]` new module, `[REF]`
refactoring, ...

```bash
git add -p                  # review what you commit!
git commit
git push -u origin <your-branch>
```

### Step 8: Open the Pull Request
Open a PR against `main`. In the description, link the ticket and explain:
* **Description of the issue**: what was broken, steps to reproduce;
* **Root cause**: why it was broken;
* **Fix**: what you changed and why this is the right place;
* **Tests**: what your test checks.

### Step 9: Code review (≈ 10 min)
Review the PR of another team, and answer the comments on yours. Typical
questions a reviewer asks:
* Does the test fail without the fix? (Did *you* check it?)
* Is this the root cause or a workaround?
* Could the fix break something else?
* Is the commit message clear for someone who reads it in 2 years?

---

## 5. Useful references

* Odoo developer documentation: <https://www.odoo.com/documentation/20.0/developer.html>
* The Odoo source code is the best documentation. Look at how the standard
  modules do it (`odoo/addons/*` and `odoo/odoo/addons/base`), e.g.:
  * groups & access rights: `addons/hr_attendance/security/`
  * field widgets: `addons/web/static/src/views/fields/` (e.g. `badge/`)
  * JS tests: `addons/web/static/tests/views/fields/`
  * computed fields: search for `@api.depends` in `addons/`
* `grep` (or `git grep`) is your best friend: `git grep -n "ir.access" -- addons/hr*`

Good luck, and have fun! 🐞
