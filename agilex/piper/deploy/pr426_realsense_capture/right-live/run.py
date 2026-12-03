
import pathlib,subprocess,signal,threading,time,os,urllib.request
ROOT=pathlib.Path(__file__).resolve().parent
stopping=threading.Event()
signal.signal(signal.SIGTERM,lambda *_:stopping.set());signal.signal(signal.SIGINT,lambda *_:stopping.set())
cmd='. /opt/ros/humble/setup.bash; . /home/agilex/pr426-build-20261202/install/setup.bash; export ROS_DOMAIN_ID=222 ROS_LOCALHOST_ONLY=1 MOTUS_CAPTURE_V1=1 FASTRTPS_DEFAULT_PROFILES_FILE=/opt/phanthy-motus/dds-local.xml; exec ros2 run realsense2_camera realsense2_camera_node --ros-args -r __node:=camera_r -r __ns:=/pr426_right_live -p camera_name:=camera_r -p serial_no:=_262522071522 -p enable_depth:=false -p enable_infra:=false -p enable_infra1:=false -p enable_infra2:=false -p enable_color:=true -p rgb_camera.color_profile:=640,480,15'
sdk=relay=None
try:
 sdk=subprocess.Popen(['bash','-c',cmd],stdin=subprocess.DEVNULL,stdout=open(ROOT/'capture.log','ab'),stderr=subprocess.STDOUT,start_new_session=True)
 (ROOT/'capture.pid').write_text(str(sdk.pid)+'\n')
 relay=subprocess.Popen(['docker','exec','-i','-e','PYTHONDONTWRITEBYTECODE=1','piper-pr589-canvas','bash','-c','. /opt/ros/humble/setup.bash; cd /work; python3 -u -'],stdin=subprocess.PIPE,stdout=open(ROOT/'card.log','ab'),stderr=subprocess.STDOUT,start_new_session=True)
 relay.stdin.write((ROOT/'server.py').read_bytes());relay.stdin.close()
 (ROOT/'relay-exec.pid').write_text(str(relay.pid)+'\n')
 while not stopping.wait(.5):
  if sdk.poll() is not None or relay.poll() is not None:break
finally:
 if relay is not None and relay.poll() is None:
  try:
   req=urllib.request.Request('http://127.0.0.1:15802/pr426/shutdown',data=b'{}',method='POST')
   urllib.request.urlopen(req,timeout=3).close()
  except Exception:pass
  try:relay.wait(timeout=8)
  except subprocess.TimeoutExpired:print('Relay stop timed out; inspect exact owned endpoint',flush=True)
 if sdk is not None and sdk.poll() is None:
  os.killpg(sdk.pid,signal.SIGINT)
  try:sdk.wait(timeout=8)
  except subprocess.TimeoutExpired:os.killpg(sdk.pid,signal.SIGKILL);sdk.wait()
 print('OWNED_CAPTURE_RELEASED',flush=True)
