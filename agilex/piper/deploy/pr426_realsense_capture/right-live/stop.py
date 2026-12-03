
import os,signal,pathlib
root=pathlib.Path(__file__).resolve().parent
pid=int((root/'supervisor.pid').read_text())
try:
 args=pathlib.Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')
 if str(root/'run.py').encode() not in args:raise SystemExit('PID no longer belongs to this service; refusing signal')
 os.kill(pid,signal.SIGTERM);print('Stop requested for owned sensor-only service')
except FileNotFoundError:print('Service already stopped')
