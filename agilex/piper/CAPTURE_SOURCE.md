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


## Offline source investigation, 2026-12-01

No exact replacement for Driver #580 has been established. Do not treat this
record or similar PR titles as team confirmation. No acquisition source adapter
can be selected until the actual ALOHA JPEG publisher is available for inspection.

Fresh GitHub API HEAD checks:

| Driver PR | HEAD | Source findings |
| --- | --- | --- |
| #382 | e1e5959e34992a1a08b69a96cdbbded369e04127 | camera_live.py uses the single CameraSession path, no capture_session_id contract |
| #395 | ef2b3d79fa71d5600da3c56c56f2e1a8501ffc53 | same legacy color capture interface; two arm bindings do not prove independent dual acquisition |
| #402 | 71c5dbd01f30b03537e234cee7bfc4827a3a89fc | inherits the legacy camera path; teaching does not establish a replacement |
| #588 | a77be93dd07c48f531f0a561e1029f9b613a9a94 | ThreeViewLive subscribes to /aloha_lab/camera/{front,left,right}/jpeg and publisher.publish(message) preserves the original message |
| #598 | 011e2679c623083ad188d520d0c7b3d3304a8958 | RealSense/ROS depth acquisition; not evidence of the missing ALOHA RGB source |

Evidence endpoints: https://api.github.com/repos/4paradigm/phanthymotus-driver/pulls/{number}
and /pulls/{number}/files; #588 source is pinned at
https://github.com/OCEAN12138-ocean/phanthymotus-driver/blob/a77be93dd07c48f531f0a561e1029f9b613a9a94/agilex/piper/three_view_card.py
The #588 issue comments include the latest review identifying its live-relay /
capture-description mismatch. Neither #580 nor #588 comments inspected contain
a team declaration linking #588 to replacement of #580.

GitHub code search for the exact /aloha_lab/camera string returned zero indexed
results. Full, non-truncated recursive trees of upstream Driver main and the
pinned #588 fork identified no named ALOHA acquisition/bridge source (only the
three-view relay/workcell/tests in the fork). PR search for PiPER cameras and
ALOHA found #588 and #622; #622 describes joint leader/follower monitoring,
not camera acquisition. These bounded searches do not prove absence in private,
unindexed, external or differently named code.

Interface gap: CompressedImage contains JPEG and Header, but a normal optical
frame_id and timestamp cannot establish camera/device identity, worker-open
session, sequence or timestamp_source. #588 does not generate these, correctly
leaving the acquisition contract to its publisher. Existing motus.capture/1 tags
can already pass unchanged through the relay and VOP. Plain headers must fail
capture preflight; do not generate rig candidates from topic names or relabel
old images. No metadata card, motion edit or #580 merge is needed.

Main-repo preflight now revokes older matched evidence immediately when RGB/VOP
claim one capture tag with different timestamps. timestamp_source is part of
the pinned binding, preventing a clock change from reusing earlier evidence.
Regressions cover these failures, recovery with a fresh exact pair, and ordinary
ALOHA optical headers remaining insufficient. Relevant offline tests: 91 passed
(capture_preflight, vop_plugin, cross_view_object_consistency). The VOP tests use
a fake inference model; this does not validate GPU inference.

Local independent-process DDS: existing cross_view_dds_process_probe.py ran in
motus-local-amd64:dev (x86_64, ROS Humble), network none, all capabilities dropped,
no hardware mounts, ROS_LOCALHOST_ONLY=1, domain 137. Subscriber: publishers=1,
received=1; publisher exited normally. Input was diagnostic JSON, not camera
JPEG, not four-topic preflight, not field communications or VOP acceptance.
Native WSL had no rclpy; the existing local container supplied ROS.

Field work remains: identify and inspect the deployed upstream JPEG publisher,
verify physical device bindings, atomic payload/header ownership, session change
on reopen, sequence and clock semantics, then run four real RGB/VOP topics through
preflight and validate actual inference, dropout/replug and timing/calibration.
No SSH, deployment, CAN access or robot action was performed.
