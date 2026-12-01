# Capture source attribution

The camera-only compatibility changes for main repository PR #426 selectively
reuse Driver PR #580, commit 8242cffab75ec78a1b62ba4569e3ff4f71888d65,
by Sebasian237 <2740799338@qq.com> (GitHub Haochen163-ctrl).
Files reused: camera_live.py, camera_owner.py, camera_worker.py,
DUAL_CAMERA.md, deploy/dual-camera.compose.yml and camera regression tests.
They were applied onto Driver main d6509f6726a4d3d39ca1f0632f2424f7999ff2b5,
without merging that PR or changing arm motion code or default configuration.

Main PR #426 HEAD inspected: 738058be85e5c6eba7d3349df65b1cb4ab507941.
Its source_header parser and VOP propagation already support this contract.
No downstream relabeling or metadata card is required.

Device hashes identify configured paths, not independently verified serials.
Each worker open receives a new session UUID. Host-read time is sampled after
V4L2 read and before encoding; it is not exposure time or hardware sync.
JPEG, sequence and timestamp share the worker's locked mailbox snapshot.
The parent attaches the corresponding worker-open session to that snapshot.

See DUAL_CAMERA.md and PR426_FIELD.md before configuring real devices.
