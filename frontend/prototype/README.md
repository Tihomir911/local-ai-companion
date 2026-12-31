# Layered character prototype

This is the first prototype using the Ludo.ai layered character export.

## Run

```bash
cd frontend/prototype
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

The application loads `assets/ludo_layers.zip` directly. It reads `layers.json`, composites the transparent PNG layers in manifest z-order, and uses the resulting portrait in a resizable Pygame window.

## Controls

- Left-click the head: shy reaction.
- Hold left mouse button and move over the character: petting and floating hearts.
- Click outside the head: surprised reaction.
- Esc: close.

The portrait has a subtle idle bob and sway. This is intentionally a first visual integration pass: the source export's face/eye masks are imperfect, so individual eye/pupil animation is not applied yet. It avoids destructive edits to the source artwork.
