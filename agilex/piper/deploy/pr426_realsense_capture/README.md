Current follow-up: [2026-12-03 native build and real #588 evidence](FIELD_20261203.md).

# PR426 field acquisition follow-up — 2026-12-02

This record supersedes the earlier offline connectivity statement, not its test boundaries.
No field files, services, devices, canvas or container settings were changed.

## Observed architecture

Host: x86_64 Ubuntu 22.04.5, NVIDIA RTX 4060 8 GiB, driver 570.195.03.
No /etc/nv_tegra_release: do not deploy JetPack images.
Running Core: phanthy-motus-agent-core-1, image
sha256:351f7477ee8521a58fa8b429a62b7211ee559e4b859a8df454e1ee18a6665588,
tag phanthy-core:pr424-375d52b-amd64-site. This belongs to #424 and MUST NOT
be replaced or reconfigured for this task. No running Perception container found.
Driver piper-pr598-canvas: image
sha256:1bfd9fd37b46f9bc7c183fdae8be781c2b518d92e68b4e2c3dd47910a15989ed,
tag agilex-piper:release.261201.10877e6-amd64. Its image revision label is
83e101f4acd97f80e0cd3248af3c5b3d2d8fceb0, with PR587 f02df47c and PR589
56b5fa72 labels; labels alone do not prove source ancestry. No Driver source bind
mount. Config bind: /home/agilex/piper-workcell/left-follower.grasp-pair-26d74af5.config.yaml
-> /etc/phanthy-motus/piper-grasp-pair.yaml (read-only).
Both containers use host networking, domain 42, rmw_fastrtps_cpp and
/opt/phanthy-motus/dds-local.xml (UDP loopback only). Driver additionally mounts
/home/agilex/phanthymotus-main/integrations/agilex_lab/camera-source-dds.xml
(SHM-only profile). Do not alter these settings or restart these containers.

## Physical binding and current data

Read-only /camera_{f,l,r}/device_info calls returned:

| role | RealSense serial_number | firmware_update_id / USB by-id serial | observed device |
|---|---|---|---|
| front | 262522073030 | 343223027043 | video6 |
| left | 262322074813 | 343223024762 | video0 |
| right | 262522071522 | 343323021103 | video12 reported physical_port; by-id index0 currently video16 |

All report D435, firmware 5.15.1.55, USB 3.2. These are two DIFFERENT serial
namespaces, not a proven misconfiguration. Physical-port path and actual node
ownership must be rechecked immediately before approved deployment; do not bind
by numeric video node. No operator lens-cover identification was performed.

Actual camera processes use domain 222, ROS_LOCALHOST_ONLY=1. Front PID 5300
is a child of user service motus-lab-camera-source.service, which invokes
/home/agilex/camera_ros/scripts/start_realsense_camera.sh and reads
/home/agilex/aloha_tools/camera_roles.json. Left PID 109193 uses recovery params
under /home/agilex/ccy/piper_ccy/logs/left_camera_recovery/. Right PID 193829
uses /home/agilex/ccy/piper_ccy/configs/camera_r_rgbd.yaml. Do not restart the
three-camera service assuming it owns all three current nodes. Other teleoperation
and bottle services are running: do not interact with motion or their lifecycle.

Eight-second read-only subscriber: each /camera_{f,l,r}/color/image_raw/compressed
had one publisher and yielded at least three valid JPEG envelopes. Received
headers: camera_{f,l,r}_color_optical_frame. Sample age approximately 36–41 ms.
These headers lack capture sessions/sequence/device identity. This is native
camera -> separate subscriber evidence, not VOP/Core/Monitor acceptance.

Domain 42 discovery found /agilex/piper/camera/{live,depth}, /agilex/piper/rgb
and other topics, but NO /aloha_lab/camera/{front,left,right}/jpeg. No active
camera_cards.py / camera_reader.py process was found. The existing external
bridge source is /home/agilex/phanthymotus-main/integrations/agilex_lab/:
- camera_reader.py: domain222 RGB/depth subscriber, forwards original stamp/header;
  SHA256 b3597c962e2adf1a5d2e6f44afe6cf2abb41d60b5f7c1e3ab926467e9681793f.
- camera_cards.py: publishes ALOHA JPEG topics into domain42 when enabled;
  SHA256 e65a2d72bdc358c7957ca5987c923e254341262c42ae339e1f1258d3a8d5b95c.
Neither source directory nor RealSense source has Git metadata. Exact replacement
PR for #580 remains UNPROVEN. Actual acquisition is RealSense ROS 4.56.4 under
/home/agilex/camera_ros/src/realsense-ros, not ThreeViewLive.

## Candidate patch and local validation

This directory contains a source-hash-pinned patch for the actual RealSense
acquisition implementation (Intel / LibRealSense ROS Team, Apache-2.0; original
copyright retained). No #580 implementation is copied. apply_to_copy.py accepts
only the exact audited source hashes, checks both patches before applying, and
must only be run on an offline source COPY.

MOTUS_CAPTURE_V1=1 opts in. Default behavior is unchanged. Sensor open creates
new random session(s); sensor close revokes queued records. Raw color callback
records host system-clock read time and increasing sequence, bound to retained
frame identity, profile, counter and device timestamp. Publication requires an
exact record; it never creates downstream session/time. Image transport then
compresses the same Image/header. Filtered/evicted/untracked color frames drop.
Only color is tagged; depth/calibration remains UNVALIDATED, leave Depth empty.
The device_id is the device-reported numeric serial encoded as ASCII hex and
right-padded with zeroes to 32 chars (maximum 16 digits), not a path hash.
Raw serial -> identity mapping is auditable using device_info. camera_id is
realsense_<serial>; optical_frame_id retains the actual original optical label.
The timestamp is host_read, not exposure time or synchronization evidence.

Executed: native MinGW C++14 -Wall -Wextra -Werror lifecycle test; duplicate read
immutability, close/reopen invalidation, new session/sequence and independent
profiles; exact-source patch application plus changed-source refusal; emitted
native tag parsed by main #426 capture_identity. Main regressions: 91 passed.
FULL ROS/RealSense BUILD AND REAL IMAGE_TRANSPORT PROPAGATION NOT YET TESTED.
No inference, canvas, VOP, dropout/reopen hardware or end-to-end acceptance.

## Exact next write proposal: backup and isolated BUILD ONLY

This proposal does NOT replace/restart any service, image, mount, DDS profile or
canvas. Local Docker is unavailable and WSL access is denied. A native build on
this host requires field writes and therefore awaits this run's confirmation.
No camera devices will be opened by the build. Resource impact: compiler CPU/RAM
and disk usage; use sequential colcon build and coordinate with current users.
Do not run commands below until confirmation. Paths are explicit; stop if the
backup/build directory already exists. Do not install dependencies implicitly.

```sh
umask 077
B=/home/agilex/pr426-backup-20261202
T=/home/agilex/pr426-build-20261202
test ! -e "$B" && test ! -e "$T" || exit 1
mkdir "$B" "$T"
# Copy complete deployed source including uncommitted/untracked content.
cp -a /home/agilex/camera_ros/src "$B/camera_ros-src"
cp -a /home/agilex/phanthymotus-main/integrations/agilex_lab "$B/agilex_lab"
cp -a /home/agilex/camera_ros/scripts "$B/camera-scripts"
cp -a /home/agilex/aloha_tools/camera_roles.json "$B/"
cp -a /home/agilex/ccy/piper_ccy/configs/camera_l_rgbd.yaml "$B/"
cp -a /home/agilex/ccy/piper_ccy/configs/camera_r_rgbd.yaml "$B/"
cp -a /home/agilex/camera_ros/config "$B/camera-config"
cp -a /home/agilex/.config/systemd/user "$B/user-services"
cp -a /opt/phanthy-motus/dds-local.xml "$B/"
docker inspect piper-pr598-canvas > "$B/driver-inspect.json"
# Inspect/backup may contain secrets: keep private, never commit/report contents.
cp -a /home/agilex/piper-workcell/left-follower.grasp-pair-26d74af5.config.yaml "$B/"
docker save sha256:1bfd9fd37b46f9bc7c183fdae8be781c2b518d92e68b4e2c3dd47910a15989ed -o "$B/driver-image.tar"
cp -a /home/agilex/camera_ros/src "$T/src"
# Upload ONLY this reviewed patch directory into $T/patch after approval.
python3 "$T/patch/apply_to_copy.py" "$T/src/realsense-ros"
. /opt/ros/humble/setup.bash
cd "$T"
colcon build --base-paths "$T/src" --build-base "$T/build" --install-base "$T/install" --executor sequential
```

This isolated build changes no active source or executable: rollback is stop the
build and leave its private directory unused. Do not source its install in active
services. Dependency/build failures require review, not apt installs or switching
to the old JetPack image.

A subsequent TEST DEPLOYMENT is NOT ready for approval: complete the native build,
inspect JPEG propagation with real image_transport, and agree camera-owner outage
windows and a separate Core/Perception/Monitor stack. Core #424 cannot be reused or
changed. Preserve/export existing canvas using read-only API before any approved
canvas editing; its canvas/database were not opened or backed up in this round.
No accurate replacement startup/rollback command can yet name the future isolated
Perception image or test services. Do not substitute guessed names/digests.

When that stage is prepared: A RGB -> VOP A and consistency A RGB; VOP A JSON ->
A Objects; B likewise, Depth empty. Derive rig only from observed tagged messages
and verified device_info; run capture_preflight.py on four actual topics. Require
successful real inference, independent process transport and Monitor JSON, then
approved per-camera interruption/reopen and delayed-old-session rejection. No
calibration means degraded RGB-only diagnostics, no geometric acceptance.

Latest read-only GitHub HEADs: main #426 738058be85e5c6eba7d3349df65b1cb4ab507941;
Driver #580 8242cffab75ec78a1b62ba4569e3ff4f71888d65;
#588 8593b80389a976e558d187bdde8219f9b9527ce5;
#598 9cafafc29d9ee7d8d4fa286733d59f42728d9fc4;
#622 36340ccd14f0f4220a3dbd9630e41cf109fa814d.
Updated #588 source still forwards publisher.publish(message), not acquisition
identity generation. No official PR was changed or commented on.

Driver camera_live regression attempted on Windows: collection blocked by missing POSIX fcntl. No Linux camera regression pass is claimed for this round.
