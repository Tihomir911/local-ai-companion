# Security and privacy

## Principles

- Private LAN/VPN access by default; no public inbound service by default.
- Authentication between the desktop client and backend.
- Ollama must not be exposed publicly.
- Secrets and personal runtime data stay outside Git.
- File access is restricted to explicitly approved workspaces.
- No unrestricted shell or privilege escalation.
- State-changing and external actions require explicit approval.
- Tool execution is logged and bounded by timeouts and cancellation.
