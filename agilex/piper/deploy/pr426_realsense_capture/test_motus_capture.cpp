#include "motus_capture.h"
#include <cassert>
#include <iostream>
int main() {
 using namespace motus_capture;
 Registry r; Record a,b;
 Key k{1,1,1.0,(void*)1}, next{1,2,2.0,(void*)2};
 assert(!r.find(k,a)); r.receive(k,1); assert(!r.find(k,a));
 r.open(1); r.receive(k,10); assert(r.find(k,a));
 r.receive(k,99); assert(r.find(k,b) && b.stamp==10 && b.sequence==1);
 r.receive(next,20); assert(r.find(next,b) && b.sequence==2 && b.session==a.session);
 r.close(1); assert(!r.find(k,b)); r.receive(k,30); assert(!r.find(k,b));
 r.open(1); assert(!r.find(k,b)); r.receive(k,40); assert(r.find(k,b));
 assert(b.session!=a.session && b.sequence==1 && b.stamp==40);
 r.open(2); r.receive(Key{2,1,1.0,(void*)3},50); Record c;
 assert(r.find(Key{2,1,1.0,(void*)3},c) && c.session!=b.session);
 assert(tag("262522073030","camera_f_color_optical_frame",b).find("|host_read|")!=std::string::npos);
 std::cout << tag("262522073030","camera_f_color_optical_frame",b) << std::endl;
 assert(tag("bad|serial","optical",b).empty());
 assert(tag("262522073030","bad|optical",b).empty());
}

