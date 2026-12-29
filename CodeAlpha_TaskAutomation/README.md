# Task Automation Toolkit

CodeAlpha Python Programming internship, Task 3. One command-line tool covering all
three automation ideas. Python 3.9+.

| Command | What it does |
|---|---|
| `move-jpg` | Moves `.jpg`/`.jpeg` files to another folder, never overwriting |
| `extract-emails` | Saves unique email addresses from a text file |
| `scrape-title` | Saves a web page's title with a timestamp |

Every command accepts `--dry-run` (preview only) and `--log-file PATH`, and ends
with a summary of counts.

## Run

Run these inside this folder (on Windows, use `py` if `python` is not found).

```bash
pip install -r requirements.txt

# Make a throwaway copy of the sample photos, preview, then move
python -c "import shutil; shutil.copytree('sample_data/photos', 'demo_in', dirs_exist_ok=True)"
python main.py move-jpg demo_in demo_out --dry-run
python main.py move-jpg demo_in demo_out

python main.py extract-emails sample_data/contacts.txt --dry-run
python main.py extract-emails sample_data/contacts.txt -o output/emails.txt

python main.py scrape-title
python main.py scrape-title https://www.python.org --log-file output/run.log

python -m unittest discover -s tests
```

## Design choices

- Subcommands: each automation has its own module and arguments.
- Safety first: dry run changes no files and makes no network request (only an
  optional `--log-file` is written); name clashes get a numbered suffix.
- Network and path errors give a readable message and exit code 1.
- The email pattern covers common addresses, not every form the standard allows.
