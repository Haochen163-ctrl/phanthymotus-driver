#pragma once
// PR426 opt-in provenance at the RealSense acquisition boundary. Apache-2.0.
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iomanip>
#include <map>
#include <mutex>
#include <random>
#include <sstream>
#include <string>
#include <tuple>
namespace motus_capture {
inline bool enabled() { const char* p = std::getenv("MOTUS_CAPTURE_V1"); return p && std::string(p) == "1"; }
inline std::string nonce() {
    std::random_device random;
    std::ostringstream out;
    for (int i=0; i<16; ++i) out << std::hex << std::setfill('0') << std::setw(2) << (random() & 255);
    return out.str();
}
struct Record { std::string session; uint64_t sequence; int64_t stamp; };
// Pointer identity belongs to the retained rs2 frame; counter/time additionally
// prevent a recycled pointer from retrieving an older frame's record.
using Key = std::tuple<int, uint64_t, double, const void*>;
class Registry {
    struct Session { std::string id; uint64_t sequence = 0; };
    std::mutex lock;
    std::map<int, Session> sessions;
    std::map<Key, Record> frames;
    void clear(int profile) {
        for (auto i=frames.begin(); i!=frames.end();) {
            if (std::get<0>(i->first)==profile) i=frames.erase(i); else ++i;
        }
    }
public:
    void open(int profile) {
        std::lock_guard<std::mutex> guard(lock);
        clear(profile); sessions[profile] = Session{nonce(), 0};
    }
    void close(int profile) {
        std::lock_guard<std::mutex> guard(lock);
        clear(profile); sessions.erase(profile);
    }
    void receive(const Key& key, int64_t stamp) {
        std::lock_guard<std::mutex> guard(lock);
        auto i=sessions.find(std::get<0>(key));
        if(i==sessions.end() || frames.count(key)) return;
        frames[key] = Record{i->second.id, ++i->second.sequence, stamp};
        // Bounded queue. Missing/evicted records drop frames rather than invent identity.
        if(frames.size()>512) frames.erase(frames.begin());
    }
    bool find(const Key& key, Record& record) {
        std::lock_guard<std::mutex> guard(lock);
        auto i=frames.find(key);
        if(i==frames.end()) return false;
        record=i->second; return true;
    }
};
inline Registry& registry() { static Registry instance; return instance; }
inline int64_t host_read_ns() {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();
}
inline std::string tag(const std::string& serial, const std::string& optical, const Record& r) {
    // Fixed-width encoding of the device-reported serial, NOT a path hash.
    // Reject unsupported serial formats rather than truncate or collide.
    if(serial.empty() || serial.size()>16 || serial.find_first_not_of("0123456789")!=std::string::npos
       || optical.empty() || optical.find('|')!=std::string::npos) return {};
    std::ostringstream id;
    for(unsigned char c:serial) id << std::hex << std::setfill('0') << std::setw(2) << unsigned(c);
    std::string device=id.str(); device.append(32-device.size(), '0');
    return "motus.capture/1|realsense_"+serial+"|"+optical+"|"+r.session+"|"
        +std::to_string(r.sequence)+"|host_read|"+device;
}
}
