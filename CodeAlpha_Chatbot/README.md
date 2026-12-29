# CodeBot: Rule-Based Chatbot

CodeAlpha Python Programming internship, Task 4. Python 3.9+, standard library only.

**Features:** keyword and phrase intent matching, confidence score with "did you
mean" and fallback replies, typo tolerance, `/help` `/clear` `/export` `/quit`,
timestamped TXT/JSON chat logs.

## Run

Run these inside this folder (on Windows, use `py` if `python` is not found).

```bash
python main.py                                      # chat
python main.py --script sample_data/demo_script.txt # replay a demo
python -m unittest discover -s tests                # tests
```

## Design choices

- Intents are data (`intents.py`), so new ones need no new `if` branches.
- Two thresholds: confident answers, unsure suggestions, otherwise fallback.
- `ChatBot` never calls `input()` or `print()`, so tests can drive it directly.
- Exports are saved only when asked for, to `chat_logs/` (ignored by Git).
