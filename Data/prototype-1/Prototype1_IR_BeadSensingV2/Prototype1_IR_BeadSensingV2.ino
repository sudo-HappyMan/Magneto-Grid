#include <Servo.h>

Servo myservo;
int pos = 0;
int servo_angle = 135;

// --- Pin Definitions ---
const int PIN_SENSOR_A = A0;
const int PIN_SENSOR_B = A1;

// --- Serial ---
// Works at 9600. 115200 (set here AND in the Serial Monitor dropdown) gives identical
// text but prints bursts ~12x faster, so timestamps during a burst stay exact.
const unsigned long BAUD_RATE = 9600;

// --- Calibration Settings (automatic, same 3-second baseline as before) ---
const unsigned long CALIBRATION_TIME_MS = 3000;
bool isCalibrated = false;

unsigned long sumA = 0;
unsigned long sumB = 0;
unsigned long sumSqA = 0;
unsigned long sumSqB = 0;
unsigned long sampleCount = 0;

int baselineA = 0;
int baselineB = 0;

// ==========================================
// DETECTION SETTINGS
// ==========================================
const int SENSITIVITY_DROP  = 30;  // drop below baseline that starts a bead event
const int RELEASE_DROP      = 15;  // event ends when drop falls back under this
// Rise+fall that separates two touching beads. 3 mm beads leave only a shallow dip
// between them, so this is now set automatically per sensor from the noise measured
// during the 3-second calibration: as small as possible without counting noise.
const int VALLEY_HYST_MIN = 6;
const int VALLEY_HYST_MAX = 15;
const float VALLEY_NOISE_MULT = 5.0;   // hysteresis = 5 x sensor noise (std dev), clamped

// Clumps with no visible gap are estimated from total shadow (drop x time)
// divided by the shadow of ONE bead, which the sketch learns by itself while running.
const bool  USE_AREA_ESTIMATE = true;
const float FIXED_UNIT_AREA   = 0;     // 0 = learn automatically (no manual calibration needed)
const byte  MIN_UNIT_SAMPLES  = 5;     // single-bead events needed before estimating clumps
// Merged clumps that show only one dip end up in the learning set too and make
// "one bead" look too big. So the learner uses a lower percentile instead of the median.
const byte  UNIT_PERCENTILE   = 35;
// Rounding: a clump is counted as N beads once its area reaches (N - AREA_ROUNDING) x one bead.
// 0.4 -> 1.6x = 2 beads, 2.6x = 3 beads, ...
const float AREA_ROUNDING     = 0.4;
const unsigned int MAX_BEADS_PER_EVENT = 200;

const float BASELINE_TRACK = 0.0001;   // slow drift tracking when beam is clear (0 = off)
const bool  DEBUG_EVENTS   = false;    // extra "#..." lines for diagnosing; keep false for runs

// ==========================================
// PER-BRANCH STATE
// ==========================================
const byte UNIT_BUF = 25;
const byte PEND_BUF = 10;

struct Channel {
  char name;
  float baseline;
  int valleyHyst;
  bool inEvent;
  bool falling;
  int extreme;
  unsigned int dips;
  float area;
  unsigned long count;
  float unitSamples[UNIT_BUF];
  byte unitN;
  byte unitIdx;
  // Clumps seen before "one bead" was learned. They get corrected
  // as soon as it is learned, so early clumps are no longer lost.
  float pendArea[PEND_BUF];
  byte pendDips[PEND_BUF];
  byte pendN;
};

Channel chA = {'A'};
Channel chB = {'B'};

unsigned long lastMicros = 0;

// ==========================================
// NON-BLOCKING PRINT QUEUE (never stalls counting)
// ==========================================
// The previous version fell back to a blocking print when its 64-slot queue filled,
// and at 9600 baud that froze detection for ~20 ms per bead in a big burst. Missing
// beads there is the main suspect for your shortfall.
// Now each entry is 4 bytes (timestamp + branch bit), so the queue holds 150 events.
// If even that fills, beads keep being counted and their lines are printed afterwards.
const byte QUEUE_SIZE = 150;
unsigned long queue[QUEUE_SIZE];       // bit 31 = branch B, rest = millis()
byte qHead = 0, qTail = 0, qCount = 0;
const unsigned long BRANCH_B_BIT = 0x80000000UL;

unsigned long printedA = 0, printedB = 0;
unsigned int ovfA = 0, ovfB = 0;       // beads counted while queue was full
unsigned long ovfMsA = 0, ovfMsB = 0;
bool ovfToggle = false;

void printLine(unsigned long ms, char branch) {
  unsigned long n = (branch == 'A') ? ++printedA : ++printedB;
  Serial.print(ms / 1000.0);
  Serial.print(branch == 'A' ? ",A,CROSSING," : ",B,CROSSING,");
  Serial.println(n);
}

void queueEvent(unsigned long ms, char branch) {
  if (ovfA || ovfB || qCount == QUEUE_SIZE) {      // keep order: once overflowing, stay in overflow
    if (branch == 'A') { ovfA++; ovfMsA = ms; }
    else               { ovfB++; ovfMsB = ms; }
    return;
  }
  queue[qHead] = (ms & ~BRANCH_B_BIT) | (branch == 'B' ? BRANCH_B_BIT : 0);
  qHead = (qHead + 1) % QUEUE_SIZE;
  qCount++;
}

void drainQueue() {
  if (Serial.availableForWrite() < 28) return;
  if (qCount > 0) {
    unsigned long e = queue[qTail];
    qTail = (qTail + 1) % QUEUE_SIZE;
    qCount--;
    printLine(e & ~BRANCH_B_BIT, (e & BRANCH_B_BIT) ? 'B' : 'A');
  } else if (ovfA || ovfB) {
    ovfToggle = !ovfToggle;
    if (ovfA && (ovfToggle || !ovfB)) { ovfA--; printLine(ovfMsA, 'A'); }
    else                              { ovfB--; printLine(ovfMsB, 'B'); }
  }
}

// ==========================================
// HELPERS
// ==========================================
int readSensor(int pin) {
  analogRead(pin);          // dummy read after switching ADC channel
  return analogRead(pin);
}

// Valley hysteresis from calibration noise: std dev = sqrt(E[x^2] - E[x]^2)
int hystFromNoise(unsigned long sum, unsigned long sumSq, unsigned long n) {
  float mean = (float)sum / n;
  float var = (float)sumSq / n - mean * mean;
  if (var < 0) var = 0;
  int h = (int)(VALLEY_NOISE_MULT * sqrt(var) + 0.5);
  return constrain(h, VALLEY_HYST_MIN, VALLEY_HYST_MAX);
}

void countBead(Channel &c, unsigned long nowMs) {
  c.count++;
  queueEvent(nowMs, c.name);
}

float unitArea(Channel &c) {
  if (FIXED_UNIT_AREA > 0) return FIXED_UNIT_AREA;
  if (c.unitN < MIN_UNIT_SAMPLES) return 0;
  float tmp[UNIT_BUF];
  for (byte i = 0; i < c.unitN; i++) tmp[i] = c.unitSamples[i];
  for (byte i = 1; i < c.unitN; i++) {
    float v = tmp[i];
    int j = i - 1;
    while (j >= 0 && tmp[j] > v) { tmp[j + 1] = tmp[j]; j--; }
    tmp[j + 1] = v;
  }
  return tmp[(c.unitN * UNIT_PERCENTILE) / 100];
}

void addUnitSample(Channel &c, float a) {
  c.unitSamples[c.unitIdx] = a;
  c.unitIdx = (c.unitIdx + 1) % UNIT_BUF;
  if (c.unitN < UNIT_BUF) c.unitN++;
}

// Adds the beads hidden inside a clump (beyond the ones already counted from dips).
unsigned int applyArea(Channel &c, float area, unsigned int dips, float unit, unsigned long nowMs) {
  unsigned int estimate = dips;
  if (unit > 0) {
    unsigned int byArea = (unsigned int)(area / unit + AREA_ROUNDING);
    if (byArea > MAX_BEADS_PER_EVENT) byArea = MAX_BEADS_PER_EVENT;
    if (byArea > estimate) estimate = byArea;
  }
  for (unsigned int i = dips; i < estimate; i++) countBead(c, nowMs);
  return estimate;
}

void endEvent(Channel &c, unsigned long nowMs) {
  c.inEvent = false;
  float unit = unitArea(c);
  unsigned int counted = c.dips;

  if (USE_AREA_ESTIMATE) {
    if (unit > 0) {
      counted = applyArea(c, c.area, c.dips, unit, nowMs);
    } else if (c.pendN < PEND_BUF) {
      c.pendArea[c.pendN] = c.area;          // correct this one once "one bead" is known
      c.pendDips[c.pendN] = (c.dips > 255) ? 255 : c.dips;
      c.pendN++;
    }
  }

  if (c.dips == 1) addUnitSample(c, c.area);

  // "One bead" just became known: go back and correct the early events.
  if (USE_AREA_ESTIMATE && unit <= 0 && c.pendN > 0) {
    float newUnit = unitArea(c);
    if (newUnit > 0) {
      for (byte i = 0; i < c.pendN; i++) applyArea(c, c.pendArea[i], c.pendDips[i], newUnit, nowMs);
      c.pendN = 0;
    }
  }

  if (DEBUG_EVENTS) {
    Serial.print("#"); Serial.print(c.name);
    Serial.print(" dips="); Serial.print(c.dips);
    Serial.print(" area="); Serial.print(c.area);
    Serial.print(" unit="); Serial.print(unit);
    Serial.print(" counted="); Serial.println(counted);
  }
}

void processChannel(Channel &c, int raw, unsigned long nowMs, float dtMs) {
  float drop = c.baseline - raw;

  if (!c.inEvent) {
    if (drop > SENSITIVITY_DROP) {
      c.inEvent = true;
      c.falling = true;
      c.extreme = raw;
      c.dips = 1;
      c.area = drop * dtMs;
      countBead(c, nowMs);
    } else if (BASELINE_TRACK > 0 && abs(drop) < RELEASE_DROP / 2) {
      c.baseline += (raw - c.baseline) * BASELINE_TRACK;
    }
    return;
  }

  if (drop > 0) c.area += drop * dtMs;

  if (c.falling) {
    if (raw < c.extreme) c.extreme = raw;
    else if (raw >= c.extreme + c.valleyHyst) {
      c.falling = false;
      c.extreme = raw;
    }
  } else {
    if (raw > c.extreme) c.extreme = raw;
    else if (raw <= c.extreme - c.valleyHyst && drop > SENSITIVITY_DROP) {
      c.falling = true;
      c.extreme = raw;
      c.dips++;
      countBead(c, nowMs);
    }
  }

  if (drop < RELEASE_DROP) endEvent(c, nowMs);
}

// ==========================================
// SETUP / LOOP
// ==========================================
void setup() {
  Serial.begin(BAUD_RATE);
  Serial.println("Starting 3-second calibration. Do NOT drop beads yet...");
  myservo.attach(9);
  myservo.write(servo_angle);

#if defined(__AVR__)
  ADCSRA = (ADCSRA & 0xF8) | 0x04;   // faster ADC (~16 us per read)
#endif
}

void loop() {
  unsigned long currentMillis = millis();
  int rawA = readSensor(PIN_SENSOR_A);
  int rawB = readSensor(PIN_SENSOR_B);

  // ==========================================
  // PHASE 1: CALIBRATION (automatic baseline)
  // ==========================================
  if (!isCalibrated) {
    if (currentMillis < CALIBRATION_TIME_MS) {
      sumA += rawA;
      sumB += rawB;
      sumSqA += (unsigned long)rawA * rawA;
      sumSqB += (unsigned long)rawB * rawB;
      sampleCount++;
      delay(5);
    } else {
      baselineA = sumA / sampleCount;
      baselineB = sumB / sampleCount;
      chA.baseline = baselineA;
      chB.baseline = baselineB;
      chA.valleyHyst = hystFromNoise(sumA, sumSqA, sampleCount);
      chB.valleyHyst = hystFromNoise(sumB, sumSqB, sampleCount);
      isCalibrated = true;

      Serial.println("--- Calibration Complete ---");
      Serial.print("Baseline A: "); Serial.println(baselineA);
      Serial.print("Baseline B: "); Serial.println(baselineB);
      Serial.println("System Ready. Drop beads!");
      Serial.println("Time(s),Branch,Event,Count");
      lastMicros = micros();
    }
    return;
  }

  // ==========================================
  // PHASE 2: BEAD DETECTION
  // ==========================================
  unsigned long nowMicros = micros();
  float dtMs = (nowMicros - lastMicros) / 1000.0;
  lastMicros = nowMicros;

  processChannel(chA, rawA, currentMillis, dtMs);
  processChannel(chB, rawB, currentMillis, dtMs);

  drainQueue();
}
