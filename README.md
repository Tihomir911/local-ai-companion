# LOCAL AI COMPANION

A personal, self-hosted AI desktop companion with text and voice interaction, an animated 2D character, and permission-controlled tools.

## Project status

The project is in the concept and documentation stage. The approved system concept is maintained in [`concept/`](concept/). This repository structure does not imply implementation or deployment.

## Planned architecture

- Backend: Python, FastAPI and orchestration on the home server.
- Local inference: Ollama, with optional explicitly configured cloud providers.
- Desktop client: Tauri, Vue and TypeScript.
- Character: a 2D animated desktop character, initially prototyped with a sprite and potentially upgraded to Live2D.
- Voice: replaceable local speech-recognition and speech-synthesis components.
- Persistence: SQLite.
- Tools: permission-checked operations; state-changing actions require explicit approval.

## Repository layout

| Directory | Purpose |
|---|---|
| `concept/` | Approved project concept and related concept-stage materials. |
| `docs/` | Architecture, subsystem, security and planning documentation. |
| `backend/` | Server-side API, orchestration and tool execution. |
| `frontend/` | Desktop application interface. |
| `character/` | Character assets, animation definitions and integration. |
| `models/` | Model manifests, configuration examples and metadata; not model weights. |
| `tests/` | Automated tests and fixtures. |
| `deployment/` | Deployment templates and service configuration examples. |
| `scripts/` | Development and maintenance scripts. |

## Security principles

The home-server deployment is intended for private LAN/VPN access. Secrets, personal data, model weights and runtime state must not be committed. Tools must be restricted to approved workspaces; write operations and external actions require explicit user approval.

## Development approach

Documentation and design decisions are reviewed before implementation. Development will be incremental, with hardware and model compatibility measured on the target server rather than assumed.
