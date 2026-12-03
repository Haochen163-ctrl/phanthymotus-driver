# Right-wrist live #588 service (site-specific)

These are the exact sensor-only scripts used after the user's explicit startup
request on2026-12-03. They do not instantiate an arm Driver or add a new Card.
Use only the audited site build/serial/loopback port after a new occupancy check.
Current installed location: /home/agilex/pr426-right-card-20261203.

- run.py owns the private SDK source and existing ThreeViewLive endpoint.
- server.py is fed over stdin into the current Driver container; no container
  source is changed. It exposes ONLY piper_three_view, bound to127.0.0.1:15802.
- stop.py verifies its recorded supervisor PID belongs to this exact launcher
  before stopping. run.py closes its own relay and SDK process group.

Active startup/backup, proof and rollback are described in main-repo
perception/docs/field-three-camera-audit-20261203.md. Existing Card lifecycle
follows #588: stopping a canvas connection does not own the hardware pipeline;
use the private stop.py to release this test camera. Do not start a second copy.
No credentials are included. No VOP/three-view consistency acceptance is claimed.
