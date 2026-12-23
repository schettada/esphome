#!/usr/bin/env python3
"""Host-side tests of the actual Fireplace YAML lambdas (mock hardware/clock).

Requires PyYAML and a C++17 compiler. No ESPHome hardware, network or secrets.
This models command state, not contact behaviour, gas flow or flame.
"""
from pathlib import Path
import re
import subprocess
import tempfile
import textwrap

import yaml


ROOT = Path(__file__).resolve().parents[1]
config = yaml.safe_load((ROOT / "fireplace-package.yaml").read_text())
entry = (ROOT / "fireplace.yaml").read_text()
assert 'installation_verified: "false"' in entry
assert "web_server: !remove" in entry and "captive_portal: !remove" in entry
assert "ap: !remove" in entry and "encryption: {}" in entry
assert config["switch"][0]["internal"] is True
assert config["switch"][0]["restore_mode"] == "ALWAYS_OFF"
assert config["switch"][1]["id"] == "${device_id}_relay"
assert config["switch"][1]["restore_mode"] == "ALWAYS_OFF"
assert config["switch"][2]["restore_mode"] == "ALWAYS_ON"


def replace_subs(source):
    return source.replace("${device_id}", "fireplace").replace(
        "${installation_verified}", "verified_installation"
    )


control = replace_subs(config["script"][0]["then"][0]["lambda"])
# ESPHome codegen passes a bare component id() as a pointer, while id().member
# is translated to pointer-member access. Model bare IDs in the publishing helpers.
control = re.sub(r"(publish_(?:number|text)\()id\(", r"\1&id(", control)
heartbeat = replace_subs(config["text_sensor"][-1]["on_value"][0]["lambda"])
duration = replace_subs(config["select"][0]["set_action"][0]["lambda"])

globals_cpp = "\n".join(
    f"{g['type']} {replace_subs(g['id'])} = {g['initial_value']};"
    for g in config["globals"]
)
reset_globals_cpp = "\n".join(
    f"{replace_subs(g['id'])} = {g['initial_value']};"
    for g in config["globals"]
    if not g.get("restore_value")
)

mocks = r"""
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <string>
#include <type_traits>
#define id(x) x
#define ESP_LOGI(...) do {} while (0)
uint32_t ms = 1000;
uint32_t millis() { return ms; }
bool verified_installation = true;
template<class T> struct Entity {
    T state{};
    bool known = false;
    bool has_state() const { return known; }
    void publish_state(T value) { state = value; known = true; }
    void turn_on() { state = true; }
    void turn_off() { state = false; }
    T current_option() const { return state; }
};
struct Clock {
    int64_t timestamp = 1800000000;
    int year = 2027, day_of_year = 1;
    bool valid = true;
    bool is_valid() const { return valid; }
    Clock now() const { return *this; }
} homeassistant_time;
struct WiFi {
    bool connected = true;
    bool is_connected() const { return connected; }
} fireplace_wifi;
struct Api {
    bool connected = true;
    bool is_connected_with_state_subscription() const { return connected; }
} fireplace_api;
Entity<bool> fireplace_relay_gpio, fireplace_relay, fireplace_control_lock, fireplace_ha_healthy;
Entity<std::string> fireplace_operating_status, fireplace_shutdown_reason, fireplace_duration;
Entity<float> fireplace_session_runtime, fireplace_remaining_runtime,
              fireplace_runtime_today, fireplace_runtime_lifetime;
void execute(const std::string &event);
struct Control {
    void execute(const std::string &event) { ::execute(event); }
} fireplace_control;

void advance(uint32_t seconds) {
    ms += seconds * 1000U;
    homeassistant_time.timestamp += seconds;
}
void hb();
"""

tests = r"""
void hb() { heartbeat(std::to_string(homeassistant_time.timestamp)); }
void reset(bool verified = true, bool retain_counters = false) {
    RESET_GLOBALS
    if (!retain_counters) fireplace_runtime_saved = {0, 0, 0};
    ms = 1000;
    verified_installation = verified;
    homeassistant_time = Clock{};
    fireplace_wifi.connected = fireplace_api.connected = true;
    fireplace_relay_gpio.state = true;  // prove boot commands OFF
    execute("boot");
    assert(!fireplace_relay_gpio.state && fireplace_locked);
    assert(fireplace_remaining_runtime.state == 0);
}
void ready() {
    hb();
    assert(fireplace_ha_healthy.state);
    execute("unlock");
    assert(!fireplace_locked);
}
void start() {
    execute("start");
    assert(fireplace_relay_gpio.state && fireplace_session_active);
}
void off() { assert(!fireplace_relay_gpio.state && !fireplace_session_active); }
void fresh_steps(unsigned seconds) {
    // Real heartbeat events are independent of the one-second guard.
    for (unsigned i = 1; i <= seconds; ++i) {
        advance(1);
        if (i % 15 == 0) hb();
        else execute("tick");
    }
}

int main() {
    reset(false);
    hb(); execute("unlock"); execute("start"); off();
    assert(fireplace_operating_status.state == "Blocked: installation not verified");

    reset();
    execute("unlock"); execute("start"); off(); // no valid heartbeat
    ready();
    assert(fireplace_duration.state == "30 min");
    duration_request("15 min");
    start();
    auto start_ms = fireplace_session_start;
    assert(fireplace_session_limit == 900000U);
    assert(fireplace_remaining_runtime.state == 15);
    fresh_steps(60);
    execute("start"); // cannot extend
    assert(fireplace_session_start == start_ms);
    duration_request("60 min"); // cannot edit a running session
    assert(fireplace_duration.state == "15 min");
    assert(fireplace_remaining_runtime.state == 14);
    assert(fireplace_session_runtime.state == 1);
    fresh_steps(839);
    assert(fireplace_relay_gpio.state);
    fresh_steps(1);
    off();
    assert(fireplace_locked);
    assert(fireplace_shutdown_reason.state == "Session timer expired");
    execute("start"); off(); // expired session requires fresh explicit unlock

    execute("unlock"); start();
    fresh_steps(10); execute("stop"); off();
    assert(fireplace_shutdown_reason.state == "Manual OFF");
    duration_request("45 min");
    start();
    assert(fireplace_session_limit == 2700000U);
    execute("lock"); off();

    reset(); ready(); start();
    advance(44); execute("tick"); assert(fireplace_relay_gpio.state);
    // Replay the original timestamp; never renew the heartbeat.
    heartbeat(std::to_string(homeassistant_time.timestamp - 44));
    advance(1); execute("tick"); off();
    assert(fireplace_locked);
    assert(fireplace_shutdown_reason.state == "HA connection or heartbeat lost");
    hb(); execute("start"); off(); // recovery never unlocks/restarts
    execute("unlock"); start();
    fireplace_wifi.connected = false; execute("disconnect"); off();
    fireplace_wifi.connected = true; advance(15); hb(); execute("start"); off();

    reset(); ready(); start();
    fireplace_api.connected = false; execute("tick"); off();
    reset(); ready(); start();
    heartbeat("unavailable"); off(); assert(fireplace_locked);
    reset(); ready(); start();
    homeassistant_time.valid = false; execute("tick"); off();
    assert(std::isnan(fireplace_runtime_today.state));
    reset(); ready(); start();
    advance(46); heartbeat(std::to_string(homeassistant_time.timestamp - 46)); off();
    reset(); ready(); start();
    heartbeat(std::to_string(homeassistant_time.timestamp + 10)); off();

    reset(); ready();
    duration_request("60 min"); start();
    assert(fireplace_session_limit == 3600000U);
    fresh_steps(300);
    assert(fireplace_runtime_saved[0] == 300000U);
    assert(fireplace_runtime_today.state > 0);
    const auto before_midnight = fireplace_runtime_live[0];
    homeassistant_time.day_of_year++;
    fresh_steps(1);
    assert(fireplace_runtime_live[1] == 1000U);
    assert(fireplace_runtime_live[0] == before_midnight + 1000U);
    execute("maintenance"); off();
    assert(fireplace_shutdown_reason.state == "Maintenance or reboot");
    execute("unlock"); execute("start"); off();
    auto saved = fireplace_runtime_saved;
    reset(true, true);
    assert(fireplace_runtime_live[0] == saved[0]);
    assert(fireplace_locked && !fireplace_session_active);
    assert(fireplace_duration.state == "30 min");
    execute("start"); off();

    // Unsigned elapsed arithmetic must work over millis() wrap.
    reset();
    ms = std::numeric_limits<uint32_t>::max() - 2000U;
    execute("tick"); ready(); duration_request("15 min"); start();
    fresh_steps(900); off();
    assert(fireplace_shutdown_reason.state == "Session timer expired");

    // Bad selected value is rejected even if the UI is bypassed.
    reset(); ready(); fireplace_selected_minutes = 90; execute("start"); off();
    fireplace_relay_gpio.state = true; execute("tick"); off();
    assert(fireplace_locked);
    assert(fireplace_shutdown_reason.state == "Unexpected relay command");

    std::cout << "Fireplace mocked logic passed: verification gate, boot, lock, "
                 "timer, manual cycles, stale/replayed/malformed heartbeat, "
                 "disconnect, recovery, maintenance, checkpoint/restore, midnight, rollover\n";
}
"""

with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    source = path / "test.cpp"
    source.write_text(
        mocks + "\n" + globals_cpp + "\nvoid execute(const std::string &event) {\n"
        + textwrap.indent(control, "    ") + "\n}\nvoid heartbeat(const std::string &x) {\n"
        + textwrap.indent(heartbeat, "    ") + "\n}\nvoid duration_request(const std::string &x) {\n"
        + textwrap.indent(duration, "    ") + "\n}\n"
        + tests.replace("RESET_GLOBALS", reset_globals_cpp)
    )
    subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
                    str(source), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
