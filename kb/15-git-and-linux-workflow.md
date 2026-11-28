# 15 — Git & Linux Workflow

## Repository

- GitHub: https://github.com/vishnuubuntuos-os/cart
- Branch: `main`

## Pushing changes (every time you finish work)

```bash
cd /home/vishnu/Documents/Projects/Cart
git add -A
git commit -m "what you changed"
git push
```

## Before pushing

```bash
python3 manage.py check                   # Django config errors
python3 manage.py makemigrations --check  # no migration drift
```

Both should return clean.

## After changing a model

```bash
python3 manage.py makemigrations   # creates migration file
python3 manage.py migrate          # applies to local DB
git add -A                         # commit migration with the model change
git commit -m "your message"
git push
```

## Checking what changed

```bash
git status          # changed files
git diff            # exact line changes
git log --oneline -10   # last 10 commits
```

## Undoing a mistake

```bash
# Undo changes to one file
git checkout -- accounts/views.py

# Undo ALL uncommitted changes (irreversible)
git checkout -- .
```

## Running the project

```bash
source venv/bin/activate
pip install -r requirements.txt    # first time, or after requirements change
DEBUG=True python3 manage.py runserver 127.0.0.1:8888
```

Stop: **Ctrl+C**. Open: http://127.0.0.1:8888/

## Check remote

```bash
git remote -v
```
