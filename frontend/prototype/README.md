# Character desktop prototype

A standalone visual experiment for LOCAL AI COMPANION. It does not connect to
the backend, Ollama, microphone, accounts, or network services.

## Run on Pop!_OS / Ubuntu

Python 3.10+:

```bash
cd frontend/prototype
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

If pygame reports missing SDL libraries:

```bash
sudo apt install python3-venv python3-dev libsdl2-2.0-0
```

## Interactions

- Gentle idle bobbing and head sway.
- Eyes follow the pointer.
- Irregular automatic blinking.
- Left-click the head for a shy reaction.
- Hold the left mouse button on the head and move to pet.
- Petting emits floating hearts and triggers a happy expression.
- Clicking outside the head triggers a surprised reaction.

Close the window to exit. The current character is temporary vector artwork;
the approved illustration and prepared expression assets can replace it in
the next visual pass.
