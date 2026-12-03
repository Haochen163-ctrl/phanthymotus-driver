
import signal,threading
from http.server import ThreadingHTTPServer
from common.vendor_runtime import DualDomainROS2, DriverBundle, make_handler
from agilex.piper.three_view_card import ThreeViewLive
ros=DualDomainROS2(222,42)
card=ThreeViewLive('piper_workstation_test',ros,{'source_domain':'robot','sources':{'front':'/camera_f/color/image_raw/compressed','left':'/camera_l/color/image_raw/compressed','right':'/pr426_right_live/camera_r/color/image_raw/compressed'}})
bundle=DriverBundle([card])
base=make_handler(lambda:bundle,'piper-pr588-three-view','piper-pr588-three-view')
class Handler(base):
 def do_POST(self):
  if self.path=='/pr426/shutdown':
   self.send_json(200,{'stopping':True});threading.Thread(target=server.shutdown,daemon=True).start()
  else:super().do_POST()
server=ThreadingHTTPServer(('127.0.0.1',15802),Handler)
def stop(*_):threading.Thread(target=server.shutdown,daemon=True).start()
signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
try:
 ros.start_spin();bundle.start_all();print('SENSOR_ONLY_588_READY',flush=True);server.serve_forever()
finally:
 server.server_close();bundle.stop_all();ros.shutdown()
