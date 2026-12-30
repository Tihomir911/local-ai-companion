# Character system

## Purpose

Describe the desktop character, visual states, animation events and rendering integration.

## Current prototype

The first experimental desktop implementation lives in `frontend/prototype/`.
It is a standalone pygame window and deliberately has no connection to the AI
backend. It uses temporary vector artwork so interaction and timing can be
tested before the final character asset set is prepared.

### Implemented behaviour

- Subtle idle bobbing and head sway.
- Eye direction follows the pointer.
- Automatic blinking at irregular intervals.
- Left-clicking the head triggers a shy reaction.
- Holding the left mouse button and moving over the head triggers petting.
- Petting emits floating heart particles and a happy reaction.
- Clicking outside the head triggers a surprised reaction.

## Next visual iteration

Replace the temporary vector drawing with the approved chest-up character art
and separately prepared expression assets. Keep rendering independent from
input handling so the artwork can be changed without rewriting interaction
logic.

## Future integration

The prototype is a visual interaction experiment, not a VRM, VRoid or Live2D
model. It has no skeletal rig. Future desktop-client integration may reuse its
semantic states and pointer events.
