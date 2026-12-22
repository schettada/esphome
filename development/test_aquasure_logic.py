"""Host-side checks of the exact YAML evaluator and raw-distance lambda.

Requires Python 3, PyYAML and a C++17 compiler. Run from any directory:
    python3 development/test_aquasure_logic.py
This does not emulate hardware, ESPHome filtering, persistence or networking.
"""
from pathlib import Path
import subprocess
import tempfile
import yaml

root = Path(__file__).resolve().parent.parent
source = root / "water-softener.yaml"
if not source.exists():
    source = Path(__file__).resolve().with_name("water-softener.yaml")
config = yaml.safe_load(source.read_text())
evaluate = config["script"][0]["then"][0]["lambda"]
validate = config["sensor"][0]["filters"][0]["lambda"]

mock = r"""
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <string>
#include <iostream>
#define id(x) x
struct Sensor {
  float state = NAN;
  void publish_state(float value) { state = value; }
};
struct Binary {
  bool state = false, known = false;
  void publish_state(bool value) { state = value; known = true; }
  void invalidate_state() { known = false; }
};
struct Text {
  std::string state;
  void publish_state(const char *value) { state = value; }
};
struct Light {
  float r = 0, g = 0, b = 0;
  Light &turn_on() { return *this; }
  void set_brightness(float) {}
  void set_rgb(float a, float c, float d) { r = a; g = c; b = d; }
  void set_transition_length(int) {}
  void perform();
};
Light esp32_status_light;
void Light::perform() { esp32_status_light = *this; }
bool aquasure_ready = false, aquasure_seen_valid = false,
     aquasure_latest_valid = false, aquasure_sample_received = false,
     aquasure_low_latched = false;
uint64_t aquasure_last_valid_ms = 0, now_ms = 0;
uint64_t millis_64() { return now_ms; }
Sensor aquasure_full_cm, aquasure_empty_cm, aquasure_low_threshold,
       aquasure_filtered_distance, ultrasonic_range;
Binary aquasure_measurement_valid, aquasure_low_salt;
Text aquasure_level_status;
"""
tests = r"""
void sample(float cm) {
  aquasure_sample_received = aquasure_seen_valid =
      aquasure_latest_valid = true;
  aquasure_last_valid_ms = now_ms;
  aquasure_filtered_distance.state = cm;
  evaluate();
}
void at_level(float level) {
  sample(aquasure_empty_cm.state -
         level * (aquasure_empty_cm.state - aquasure_full_cm.state) / 100.0f);
}
void assert_status(const char *s, float r, float g, float b) {
  assert(aquasure_level_status.state == s);
  assert(esp32_status_light.r == r && esp32_status_light.g == g &&
         esp32_status_light.b == b);
}
int main() {
  assert(std::isnan(validate(NAN)));
  assert(std::isnan(validate(INFINITY)));
  assert(std::isnan(validate(0.01f)));
  assert(std::isnan(validate(1.01f)));
  assert(std::abs(validate(0.19f) - 19.0f) < 0.01f);
  assert(std::abs(validate(0.60f) - 60.0f) < 0.01f);
  aquasure_full_cm.state = 19;
  aquasure_empty_cm.state = 60;
  aquasure_low_threshold.state = 15;
  evaluate(); // setup callbacks must not touch outputs
  assert(!aquasure_measurement_valid.known);
  aquasure_ready = true;
  evaluate();
  assert_status("Waiting for measurement", 0, 0, 1);
  assert(!aquasure_measurement_valid.state && !aquasure_low_salt.known);
  assert(std::isnan(ultrasonic_range.state));
  sample(19); assert(ultrasonic_range.state == 100);
  assert_status("Good", 0, 1, 0);
  at_level(74.95f); assert_status("Moderate", 1, 1, 0);
  at_level(39.95f); assert_status("Getting low", 1, .75, 0);
  at_level(14.95f); assert_status("Refill required", 1, 0, 0);
  assert(aquasure_low_salt.known && aquasure_low_salt.state);
  at_level(17); assert(aquasure_low_salt.state);
  at_level(20.1); assert(!aquasure_low_salt.state);
  sample(60); assert(ultrasonic_range.state == 0 && aquasure_low_salt.state);
  sample(10); assert(ultrasonic_range.state == 100);
  sample(80); assert(ultrasonic_range.state == 0);
  sample(39.5f); assert(std::abs(ultrasonic_range.state - 50) < .01f);
  // A bad echo must not use a valid-looking old median or clear a latched alert.
  aquasure_latest_valid = false;
  evaluate(); assert_status("Invalid measurement", 0, 0, 1);
  assert(std::isnan(ultrasonic_range.state) && !aquasure_low_salt.known);
  sample(39.5f); assert(aquasure_measurement_valid.state);
  now_ms += 899999; evaluate(); assert(aquasure_measurement_valid.state);
  now_ms++; evaluate(); assert_status("Measurement stale", 0, 0, 1);
  assert(std::isnan(ultrasonic_range.state) && !aquasure_low_salt.known);
  sample(39.5f); assert(aquasure_measurement_valid.state);
  aquasure_empty_cm.state = 20; evaluate();
  assert_status("Invalid calibration", 0, 0, 1);
  assert(std::isnan(ultrasonic_range.state));
  aquasure_empty_cm.state = 70; evaluate();
  assert(aquasure_measurement_valid.state && ultrasonic_range.state > 50);
  aquasure_full_cm.state = 20; aquasure_empty_cm.state = 60;
  at_level(30); assert(!aquasure_low_salt.state);
  aquasure_low_threshold.state = 35; evaluate();
  assert(aquasure_low_salt.state);
  aquasure_low_threshold.state = 15; evaluate();
  assert(!aquasure_low_salt.state);
  std::cout << "Aquasure evaluator and raw-distance checks passed\n";
}
"""
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    cpp = path / "aquasure.cpp"
    cpp.write_text(mock + "\nvoid evaluate() {\n" + evaluate +
                   "\n}\nfloat validate(float x) {\n" + validate +
                   "\n}\n" + tests)
    exe = path / "aquasure"
    subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
                    str(cpp), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
