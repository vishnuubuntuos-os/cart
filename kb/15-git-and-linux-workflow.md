# 15 — Git & Linux Workflow

## Repository

- **GitHub:** https://github.com/vishnuubuntuos-os/cart
- **Account:** vishnuubuntuos-os
- **Branch:** main

---

## Pushing changes to GitHub (do this every time you finish work)

```bash
cd /home/vishnu/Documents/Projects/Cart

git add -A                        # stage everything (new files, edits, deletes)
git commit -m "what you changed"  # describe what you did
git push                          # upload to GitHub
```

That's it. Three commands every time.

### Good commit message examples
```bash
git commit -m "Add delivery zone page"
git commit -m "Fix price floor bug on checkout"
git commit -m "Update stockist charges form"
```

---

## Checking what changed before you commit

```bash
git status          # list of changed files (M = modified, ? = new, D = deleted)
git diff            # show exactly what lines changed
```

---

## Checking history

```bash
git log --oneline        # one line per commit, newest first
git log --oneline -10    # last 10 commits only
```

---

## If you made a mistake in a file and want to undo

```bash
# Undo changes to one file (goes back to last commit)
git checkout -- accounts/views.py

# Undo ALL uncommitted changes (careful — cannot be reversed)
git checkout -- .
```

---

## Running the project (Linux)

```bash
cd /home/vishnu/Documents/Projects/Cart

# First time only — create virtual environment
python3 -m venv venv

# Every time — activate the environment
source venv/bin/activate

# Install packages (first time, or after requirements.txt changes)
pip install -r requirements.txt

# Run the server
DEBUG=True python3 manage.py runserver 127.0.0.1:8888
```

Open: http://127.0.0.1:8888/

To stop the server: press **Ctrl + C**

---

## Quick health checks (run before pushing)

```bash
python3 manage.py check                   # checks for Django config errors
python3 manage.py makemigrations --check  # checks if any model change needs a migration
```

Both should say clean (0 issues / No changes detected) before you push.

---

## After changing a model (database table)

Whenever you add or change a field in `models.py`, run these two extra commands before pushing:

```bash
python3 manage.py makemigrations   # creates the migration file
python3 manage.py migrate          # applies it to your local database
git add -A                         # the new migration file must be committed too
git commit -m "your message"
git push
```

---

## Project remote details

```
Remote URL : https://github.com/vishnuubuntuos-os/cart.git
SSH URL    : git@github.com:vishnuubuntuos-os/cart.git
Branch     : main
```

To check the remote at any time:
```bash
git remote -v
```
