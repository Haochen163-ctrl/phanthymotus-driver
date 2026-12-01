# PR #426 field handover — 2026-12-01

## Offline follow-up: existing acquisition takes priority

The operator confirmed the robot is not connected for this development round.
No further site connection or deployment is part of this offline follow-up.
The team marked #580 as superseded by someone else's camera implementation.
Retain this branch's camera patch as a fallback candidate; do not replace the
existing acquisition until its actual source/configuration has been inspected.

Driver #588 HEAD `a77be93dd07c48f531f0a561e1029f9b613a9a94`, authored in
OCEAN12138-ocean/phanthymotus-driver, provides a relevant existing relay:
`three_view_card.py` forwards each complete ALOHA CompressedImage unchanged.
It preserves capture provenance when present, but does not generate identity,
device binding or reopen sessions. This alone does not establish that it is
the implementation referenced by the team's status message. The underlying
ALOHA JPEG producer is absent from inspected Driver main; its contract remains
unverified. Do not invent missing metadata in this relay.

Main repository `perception/tools/capture_preflight.py` now checks the four
observed RGB/VOP topics and generates a candidate RGB-only rig only when
current identities, original-frame matches and timing meet explicit diagnostic
budgets. See the main processor documentation for the exact command and limits.
This is a command-line subscriber, not another canvas metadata card.

## Current evidence and boundaries

The Windows workspace originally contained no repository or uncommitted work.
No AGENTS.md was found in the checked-out trees. Both CONTRIBUTING.md files
and Driver README_dev.md were inspected. Both repositories use isolated
codex/piper-426-compat branches. No robot actions or site writes were performed.
SSH to agilex@192.168.3.39:22 timed out with network access enabled.
Therefore host architecture, JetPack, cameras, mounts, images, actual topics,
ROS domain, DDS profiles and canvas state remain unverified.

Driver main still publishes the fixed optical frame label, which cannot identify
two capture sessions. The selected camera-only #580 patch supplies #426's
existing contract. Original single-camera defaults remain opt-in and unchanged.
Do not treat historical CAMERA_LIVE.md deployment records as this run's evidence.

## Executed offline regression evidence

- Native amd64 Linux temporary container: camera unittest suite 15/15 passed;
  PiPER unified interface suite 67/67 passed. Hardware was replaced by the
  suites' existing fakes; no CAN or V4L2 devices were mounted.
- #426 checkout plus added VOP provenance test: cross-view, VOP and depth
  suites 173/173 passed in the existing local ARM64 emulated jp511 test image.
  This tests software behavior, not TensorRT engine loading or live inference.
- Windows cross-view and VOP tests: 81/81 passed. Initial Windows full run
  had 171 passed and one missing-PyYAML import failure; the complete container
  rerun above resolved that environment limitation.
- Fresh ARM64 emulated DDS check: two independent Python processes, domain
  187, rmw_fastrtps_cpp, isolated local container network. Subscriber reported
  publishers=0, received=0 after 12 seconds; publisher reported publishers=1.
  The historical emulated discovery failure therefore still reproduces in
  this environment. Native PiPER DDS and Core/Monitor remain untested.
- Identical native amd64 process probe: subscriber publishers=1, received=1.
- Driver and main repository diff whitespace checks passed.

Probe implementation: main repository
`perception/tests/cross_view_dds_process_probe.py`. It sends diagnostic JSON,
not camera observations. Run sub and pub as separate processes after sourcing
the actual ROS setup, with identical domain/RMW/profile environment.

## Read-only site inventory commands

After reconnecting from a machine on the site network:

```sh
ssh agilex@192.168.3.39
uname -m
cat /etc/nv_tegra_release
cat /etc/os-release
docker ps --no-trunc
docker inspect embodied-agilex-piper
ls -l /dev/v4l/by-id/
v4l2-ctl --list-devices
```

For each operator-selected color path, inspect `readlink -f`,
`udevadm info --query=property --name "$DEVICE"`, and
`v4l2-ctl --device "$DEVICE" --list-formats-ext`. Confirm serial and physical
camera by observing each lens separately. Do not copy fixture device names.
Inspect Driver, Perception and Core container environments, image IDs/digests,
mounts, network settings and DDS profile contents. Inside each actual ROS
environment run `ros2 topic list -t` and `ros2 topic info -v` on both image
topics and the processor output. Do not assume domain 42 or historical 87.

## Prepare replacement and obtain deployment approval

Before site writes, agree on a backup directory; save source including dirty
diffs, exact image digests (and docker save where needed), compose/config files,
mounted DDS profiles, persistent Core state and an exported canvas. Record the
original start command and service name. Protect credentials in the backup.
Prepare a tested rollback command using those exact files and image digests.

Candidate replacement scope is the existing PiPER Driver service with only
these camera changes, its explicit dual-camera configuration/device mappings,
and Perception built from #426 if it is not already present. Core should need
no replacement. This is provisional until site inventory; submit the exact
service/image/config diff for this test deployment's confirmation first.
Build using the discovered native architecture and JetPack dependencies.
The local jp511 regression image must not be deployed based on these tests.

## Configuration and start after approval

Preserve the complete site config, add distinct `camera.camera_id` and
`camera.secondary.camera_id`, set their `device` fields to the verified by-id
color paths, and enable each `live.enabled`. Retain existing arm settings.
See DUAL_CAMERA.md for all supported acquisition parameters. Set:

```sh
export PIPER_CAMERA_A="$VERIFIED_A_BY_ID"
export PIPER_CAMERA_B="$VERIFIED_B_BY_ID"
export PIPER_DUAL_CAMERA_CONFIG="$VERIFIED_CONFIG_FILE"
export PIPER_MOTION_ENABLED=0
docker compose -f "$SITE_COMPOSE" -f agilex/piper/deploy/dual-camera.compose.yml config
# Only after reviewing the rendered changes and receiving approval:
docker compose -f "$SITE_COMPOSE" -f agilex/piper/deploy/dual-camera.compose.yml up -d --no-deps agilex-piper
```

These commands require the actual site compose to contain `agilex-piper`;
service.yml is a service fragment, not a standalone Compose document.
Do not combine the single-camera override with the dual-camera override.
Do not restart unrelated services. Re-enumeration can require recreating only
the camera container after rechecking the host by-id targets.

## Canvas and evidence

Use a separate test canvas; acquire and release its editing lease. Never start
motion tasks. Connect A RGB to VOP A and cross-view A RGB; VOP A JSON to A
Objects. Repeat for B. Enable VOP publish_bbox. Leave both depth ports empty.
Read camera_id/device_id from each Driver info result and verify them against
the actual capture headers; derive rig_json from those IDs and the exact
observed image/VOP topic names, following main repository
perception/docs/cross-view-object-consistency.md. Do not reuse example IDs or
unmeasured timing tolerances. Record observed host-read skew and age; a
diagnostic tolerance does not establish exposure synchronization.

Require independent Driver, Perception and Core processes to discover each
other on the actual native host. Record publisher counts, QoS, frame headers,
JPEG-to-VOP source equality and inference latency. Capture the output JSON
in a separate ROS subscriber and in Monitor. Model loading and successful
inference must be observed; container startup is insufficient.

Stop A while B continues, then reopen A; repeat for B. Record distinct new
sessions, increasing sequence, no valid placeholder observations, stale
diagnostics and rejection of delayed retired-session frames. Export the test
canvas/results, stop test processors/cameras and release the canvas lease.

RGB-only acceptance covers identity, frame association, timing diagnostics,
loss/recovery and JSON transport. Missing-calibration/degraded capability is
expected. 2D requires measured intrinsics/extrinsics, rectification and timing
error bounds; 3D additionally requires validated registered depth. None of
these field acceptance levels has been established by this offline run.

## Rollback

Stop only the test camera/processors, restore the saved config/compose and
Driver/Perception image digests, then recreate only services actually changed
with `docker compose -f "$SAVED_COMPOSE" up -d --no-deps "$CHANGED_SERVICE"`.
Restore the exported canvas if changed, verify original topics and camera
ownership, and release the lease. Exact paths/digests cannot be supplied until
the unreachable host has been inventoried and backed up.
