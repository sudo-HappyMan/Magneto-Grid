// Magneto-Grid motion controller for the original Ender 3 v1.1.4 board.
// ATmega1284P, 16 MHz. X motor: PD7 STEP, PC5 DIR, PD6 ENABLE.
// SG90 signal: PC4 (Z-MIN signal contact). Servo power: EXTERNAL 5 V.
// Ground of servo supply and Ender board must be common.
// Serial 115200: STATUS, CALJOG n, ZERO, REZERO, MOVE n, HOME, TILT25,
// SPEED percent, GATE OPEN, GATE CLOSE, GATE ANGLE n, GATE FEED, MAGNET ON,
// MAGNET OFF, STOP, TRIAL FEED low high, TRIAL START 0/1. Relay: Y-MIN PC3, active LOW.

#include <Arduino.h>
#include <Servo.h>
#include <avr/io.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

#if !defined(__AVR_ATmega1284P__)
#error Select ATmega1284P / 16 MHz, using the same bootloader as the working tilt sketch.
#endif

// These three settings came from my 40-degree calibration.
const bool DIR_HIGH_FOR_UP = false;
const float MOTOR_STEPS_PER_REV = 200.0f;
const float MICROSTEPS = 16.0f;
const float DRIVE_RATIO = 1.0f;
const float ANGLE_CAL = 1.0f;
const float STEPS_PER_DEG =
    MOTOR_STEPS_PER_REV * MICROSTEPS * DRIVE_RATIO * ANGLE_CAL / 360.0f;

const float MIN_ANGLE_DEG = -40.0f;
const float MAX_ANGLE_DEG = 40.0f;
const float MAX_SPEED_DEG_PER_SEC = 12.0f; // 100% speed; start lower if the motor misses steps.
const float MAX_CAL_OFFSET_DEG = 300.0f; // Pre-zero jog only; watch physical travel.
const uint8_t SERVO_OPEN_DEG = 0;
const uint8_t SERVO_CLOSED_DEG = 43;
const uint8_t SERVO_FEED_START_DEG = 28;
const unsigned long FEED_START_MS = 100;
// This small gate pulse kept the feeder moving in my tests.
// The beads were surprisingly picky about three degrees. :)
const uint8_t DEFAULT_TRIAL_FEED_LOW_DEG = 23;
const uint8_t DEFAULT_TRIAL_FEED_HIGH_DEG = 26;
const unsigned long TRIAL_FEED_HALF_CYCLE_MS = 120;
const unsigned long TRIAL_BASELINE_FLOW_MS = 3000;
const unsigned long TRIAL_MAGNET_FLOW_MS = 3000;
const unsigned long TRIAL_ARM_TIMEOUT_MS = 30000;
const uint8_t SERVO_SIGNAL_PIN = PIN_PC4; // Sanguino/MightyCore mapping: D20.
const int SERVO_MIN_US = 544;
const int SERVO_MAX_US = 2400;
const bool RELEASE_CLOSED_SERVO_AFTER_SETTLE = true;
const unsigned long SERVO_SETTLE_MS = 600;

Servo gateServo;
bool zeroKnown = false;
long positionSteps = 0;
long targetSteps = 0;
int16_t calibrationTenths = 0;
uint8_t rampSteps = 0;
uint8_t speedPercent = 100;
uint8_t gateAngleDeg = SERVO_CLOSED_DEG;
unsigned long gateReleaseAtMs = 0;
bool feedActive = false;
unsigned long feedStartedMs = 0;
bool trialFeedPattern = false;
uint8_t trialFeedLowDeg = DEFAULT_TRIAL_FEED_LOW_DEG;
uint8_t trialFeedHighDeg = DEFAULT_TRIAL_FEED_HIGH_DEG;
unsigned long trialFeedStageAtMs = 0;
bool magnetOn = false;
enum TrialPhase { TRIAL_IDLE, TRIAL_TILTING, TRIAL_SETTLING, TRIAL_ARMED, TRIAL_FLOWING,
                  TRIAL_COMPLETE, TRIAL_ABORTED };
TrialPhase trialPhase = TRIAL_IDLE;
bool trialUseMagnet = false;
unsigned long trialFlowMs() { return trialUseMagnet ? TRIAL_MAGNET_FLOW_MS : TRIAL_BASELINE_FLOW_MS; }
unsigned long trialPhaseAtMs = 0;
unsigned long nextStepUs = 0;
char commandLine[64];
uint8_t commandLength = 0;

void sendStatus();
bool trialActive() {
  return trialPhase == TRIAL_TILTING || trialPhase == TRIAL_SETTLING ||
         trialPhase == TRIAL_ARMED ||
         trialPhase == TRIAL_FLOWING;
}
const __FlashStringHelper *trialPhaseName() {
  switch (trialPhase) {
    case TRIAL_TILTING: return F("tilting");
    case TRIAL_SETTLING: return F("settling");
    case TRIAL_ARMED: return F("armed");
    case TRIAL_FLOWING: return F("flowing");
    case TRIAL_COMPLETE: return F("complete");
    case TRIAL_ABORTED: return F("aborted");
    default: return F("idle");
  }
}

long degToSteps(float deg) { return lroundf(deg * STEPS_PER_DEG); }
float stepsToDeg(long steps) { return (float)steps / STEPS_PER_DEG; }

void commandGate(uint8_t angle) {
  gateAngleDeg = angle;
  gateServo.write(angle);
  if (!gateServo.attached()) gateServo.attach(SERVO_SIGNAL_PIN, SERVO_MIN_US, SERVO_MAX_US);
  gateReleaseAtMs = angle == SERVO_CLOSED_DEG && RELEASE_CLOSED_SERVO_AFTER_SETTLE
      ? millis() + SERVO_SETTLE_MS : 0;
}

void serviceGate() {
  if (!gateReleaseAtMs || (long)(millis() - gateReleaseAtMs) < 0) return;
  // Detach with the output LOW so we do not leave a pulse half-sent.
  // Keep the timer interrupt out of the gap between the check and detach.
  noInterrupts();
  if (!(PINC & _BV(PC4))) {
    gateServo.detach();
    PORTC &= ~_BV(PC4);
    gateReleaseAtMs = 0;
  }
  interrupts();
}

void startFeed() {
  feedActive = true;
  trialFeedPattern = false;
  feedStartedMs = millis();
  commandGate(SERVO_FEED_START_DEG);
}

void startTrialFeed() {
  feedActive = true;
  trialFeedPattern = true;
  trialFeedStageAtMs = millis();
  commandGate(trialFeedLowDeg);
}

void serviceFeed() {
  if (!feedActive) return;
  const unsigned long now = millis();
  if (trialFeedPattern) {
    if (now - trialFeedStageAtMs >= TRIAL_FEED_HALF_CYCLE_MS) {
      commandGate(gateAngleDeg == trialFeedLowDeg ? trialFeedHighDeg : trialFeedLowDeg);
      trialFeedStageAtMs = now;
    }
    return;
  }
  const unsigned long elapsed = now - feedStartedMs;
  if (elapsed >= FEED_START_MS) {
    feedActive = false;
    commandGate(SERVO_OPEN_DEG);
    sendStatus();
  }
}

void setMagnet(bool on) {
  magnetOn = on;
  if (on) PORTC &= ~_BV(PC3); // Active-low relay: LOW energizes.
  else PORTC |= _BV(PC3);     // HIGH releases.
}

void motorEnable(bool on) {
  if (on) PORTD &= ~_BV(PD6);
  else PORTD |= _BV(PD6);
}

void motorDirection(bool positive) {
  if (positive == DIR_HIGH_FOR_UP) PORTC |= _BV(PC5);
  else PORTC &= ~_BV(PC5);
  delayMicroseconds(10);
}

void serviceMotor() {
  if (targetSteps == positionSteps) { rampSteps = 0; return; }
  const unsigned long now = micros();
  if ((long)(now - nextStepUs) < 0) return;
  const bool positive = targetSteps > positionSteps;
  const unsigned long remaining = labs(targetSteps - positionSteps);
  motorDirection(positive);
  motorEnable(true);
  PORTD |= _BV(PD7);
  delayMicroseconds(5);
  PORTD &= ~_BV(PD7);
  positionSteps += positive ? 1 : -1;

  const float speed = MAX_SPEED_DEG_PER_SEC * speedPercent / 100.0f;
  const unsigned long baseUs = (unsigned long)(1000000.0f / (STEPS_PER_DEG * speed));
  // Ease in/out over ~20 steps, so a new move does not start at full rate.
  if (rampSteps < 20) ++rampSteps;
  const uint8_t ramp = min(rampSteps, (uint8_t)min(remaining, 20UL));
  const unsigned long intervalUs = baseUs * (40UL - ramp) / 20UL;
  nextStepUs = micros() + intervalUs;
  if (positionSteps == targetSteps) rampSteps = 0;
}

void serviceTrial() {
  const unsigned long now = millis();
  if (trialPhase == TRIAL_TILTING && positionSteps == targetSteps) {
    trialPhase = TRIAL_SETTLING;
    trialPhaseAtMs = now;
    sendStatus();
  } else if (trialPhase == TRIAL_SETTLING && now - trialPhaseAtMs >= 1000UL) {
    // Wait for the PC to say the camera is recording. The beads only do one take.
    trialPhase = TRIAL_ARMED;
    trialPhaseAtMs = now;
    sendStatus();
  } else if (trialPhase == TRIAL_ARMED && now - trialPhaseAtMs >= TRIAL_ARM_TIMEOUT_MS) {
    feedActive = false;
    commandGate(SERVO_CLOSED_DEG);
    setMagnet(false);
    trialPhase = TRIAL_ABORTED;
    trialPhaseAtMs = now;
    sendStatus();
  } else if (trialPhase == TRIAL_FLOWING && now - trialPhaseAtMs >= trialFlowMs()) {
    feedActive = false;
    commandGate(SERVO_CLOSED_DEG);
    setMagnet(false);
    trialPhase = TRIAL_COMPLETE;
    trialPhaseAtMs = now;
    sendStatus();
  }
}

void sendStatus() {
  Serial.print(F("{\"type\":\"status\",\"zero\":"));
  Serial.print(zeroKnown ? F("true") : F("false"));
  Serial.print(F(",\"angle\":"));
  if (zeroKnown) Serial.print(stepsToDeg(positionSteps), 2);
  else Serial.print(F("null"));
  Serial.print(F(",\"target\":"));
  if (zeroKnown) Serial.print(stepsToDeg(targetSteps), 2);
  else Serial.print(F("null"));
  Serial.print(F(",\"cal_offset\":"));
  if (zeroKnown) Serial.print(F("null"));
  else Serial.print(stepsToDeg(positionSteps), 2);
  Serial.print(F(",\"moving\":"));
  Serial.print(positionSteps != targetSteps ? F("true") : F("false"));
  Serial.print(F(",\"speed\":")); Serial.print(speedPercent);
  Serial.print(F(",\"gate\":\""));
  Serial.print(feedActive ? F("feeding") : gateAngleDeg == SERVO_OPEN_DEG ? F("open") :
               gateAngleDeg == SERVO_CLOSED_DEG ? F("closed") : F("partial"));
  Serial.print(F("\",\"gate_angle\":")); Serial.print(gateAngleDeg);
  Serial.print(F(",\"feed_active\":")); Serial.print(feedActive ? F("true") : F("false"));
  Serial.print(F(",\"servo_output\":\""));
  Serial.print(gateServo.attached() ? F("active") : F("released"));
  Serial.print(F("\",\"magnet\":\""));
  Serial.print(magnetOn ? F("on") : F("off"));
  Serial.print(F("\",\"trial_supported\":true,\"trial_protocol\":4,\"trial_feed_low\":"));
  Serial.print(trialFeedLowDeg);
  Serial.print(F(",\"trial_feed_high\":"));
  Serial.print(trialFeedHighDeg);
  Serial.print(F(",\"trial_phase\":\""));
  Serial.print(trialPhaseName());
  Serial.print(F("\",\"trial_magnet_requested\":"));
  Serial.print(trialUseMagnet ? F("true") : F("false"));
  Serial.print(F(",\"trial_remaining_ms\":"));
  if (trialPhase == TRIAL_SETTLING) Serial.print(max(0L, 1000L - (long)(millis() - trialPhaseAtMs)));
  else if (trialPhase == TRIAL_ARMED) Serial.print(max(0L, (long)TRIAL_ARM_TIMEOUT_MS - (long)(millis() - trialPhaseAtMs)));
  else if (trialPhase == TRIAL_FLOWING) Serial.print(max(0L, (long)trialFlowMs() - (long)(millis() - trialPhaseAtMs)));
  else Serial.print(0);
  Serial.println(F("}"));
}

void acknowledge(bool ok, const __FlashStringHelper *message) {
  Serial.print(F("{\"type\":\"ack\",\"ok\":"));
  Serial.print(ok ? F("true") : F("false"));
  Serial.print(F(",\"message\":\""));
  Serial.print(message);
  Serial.println(F("\"}"));
  sendStatus();
}

bool numberAfter(const char *text, float &value) {
  while (*text == ' ') ++text;
  char *end;
  value = strtod(text, &end);
  while (*end == ' ') ++end;
  return end != text && *end == '\0' && isfinite(value);
}

void setTarget(float degrees) {
  if (!zeroKnown) { acknowledge(false, F("Set horizontal zero first")); return; }
  if (degrees < MIN_ANGLE_DEG || degrees > MAX_ANGLE_DEG) {
    acknowledge(false, F("Angle outside -40 to +40")); return;
  }
  targetSteps = degToSteps(degrees);
  acknowledge(true, F("Move accepted"));
}

void executeCommand(const char *line) {
  if (!strcmp(line, "STATUS")) { sendStatus(); return; }
  if (!strcmp(line, "STOP")) {
    targetSteps = positionSteps;
    feedActive = false;
    commandGate(SERVO_CLOSED_DEG);
    setMagnet(false);
    if (trialActive()) trialPhase = TRIAL_ABORTED;
    acknowledge(true, F("Stopped; gate closed; magnet off; motor holding")); return;
  }
  if (!strcmp(line, "MAGNET OFF")) {
    setMagnet(false);
    if (trialActive()) {
      targetSteps = positionSteps;
      feedActive = false;
      commandGate(SERVO_CLOSED_DEG);
      trialPhase = TRIAL_ABORTED;
    }
    acknowledge(true, F("Magnet relay off")); return;
  }
  if (!strcmp(line, "TRIAL RELEASE")) {
    if (trialPhase != TRIAL_ARMED) { acknowledge(false, F("Trial not armed")); return; }
    startTrialFeed();
    if (trialUseMagnet) setMagnet(true);
    trialPhase = TRIAL_FLOWING;
    trialPhaseAtMs = millis();
    acknowledge(true, F("Trial released: configured feed pulse")); return;
  }
  if (trialActive()) { acknowledge(false, F("Trial active; use STOP")); return; }
  if (!strncmp(line, "TRIAL FEED ", 11)) {
    int low = -1, high = -1;
    char trailing = 0;
    if (sscanf(line + 11, "%d %d %c", &low, &high, &trailing) != 2 ||
        low < 0 || high > 43 || low >= high) {
      acknowledge(false, F("TRIAL FEED needs low high integers, 0 to 43")); return;
    }
    trialFeedLowDeg = (uint8_t)low;
    trialFeedHighDeg = (uint8_t)high;
    acknowledge(true, F("Trial feed angles set")); return;
  }
  if (!strcmp(line, "TRIAL START 0") || !strcmp(line, "TRIAL START 1")) {
    if (!zeroKnown || positionSteps != targetSteps || feedActive) {
      acknowledge(false, F("Trial needs calibrated, stationary controller")); return;
    }
    trialUseMagnet = line[12] == '1';
    feedActive = false;
    setMagnet(false);
    commandGate(SERVO_CLOSED_DEG);
    speedPercent = 100;
    targetSteps = degToSteps(25.0f);
    trialPhase = TRIAL_TILTING;
    trialPhaseAtMs = millis();
    acknowledge(true, F("Trial started: tilt, settle, release, close")); return;
  }
  if (!strcmp(line, "MAGNET ON")) {
    setMagnet(true);
    acknowledge(true, F("Magnet relay on until OFF or STOP")); return;
  }
  if (!strcmp(line, "ZERO")) {
    if (positionSteps != targetSteps) {
      acknowledge(false, F("Wait until motion stops before setting zero")); return;
    }
    positionSteps = targetSteps = 0;
    zeroKnown = true;
    acknowledge(true, F("Horizontal zero recorded")); return;
  }
  if (!strcmp(line, "REZERO")) {
    targetSteps = positionSteps; // Stop before discarding the old reference.
    positionSteps = targetSteps = 0;
    calibrationTenths = 0;
    zeroKnown = false;
    rampSteps = 0;
    acknowledge(true, F("Old zero cleared; jog to horizontal")); return;
  }
  if (!strcmp(line, "HOME")) { setTarget(0.0f); return; }
  if (!strcmp(line, "TILT25")) { setTarget(25.0f); return; }
  if (!strcmp(line, "GATE OPEN")) {
    feedActive = false;
    commandGate(SERVO_OPEN_DEG);
    acknowledge(true, F("Gate commanded open at 0 deg")); return;
  }
  if (!strcmp(line, "GATE CLOSE")) {
    feedActive = false;
    commandGate(SERVO_CLOSED_DEG);
    acknowledge(true, F("Gate commanded closed at 43 deg")); return;
  }
  if (!strcmp(line, "GATE FEED")) {
    startFeed();
    acknowledge(true, F("Feeding: 28 deg for 0.1 s, then stay open")); return;
  }
  if (!strncmp(line, "GATE ANGLE ", 11)) {
    float angle;
    if (!numberAfter(line + 11, angle) || angle < SERVO_OPEN_DEG ||
        angle > SERVO_CLOSED_DEG || floorf(angle) != angle) {
      acknowledge(false, F("GATE ANGLE needs integer 0 to 43")); return;
    }
    feedActive = false;
    commandGate((uint8_t)angle);
    acknowledge(true, F("Gate angle updated")); return;
  }
  if (!strncmp(line, "MOVE ", 5)) {
    float angle;
    if (!numberAfter(line + 5, angle)) {
      acknowledge(false, F("MOVE needs a number")); return;
    }
    setTarget(angle); return;
  }
  if (!strncmp(line, "CALJOG ", 7)) {
    float delta;
    if (!numberAfter(line + 7, delta) || fabs(delta) > 5.0f || delta == 0) {
      acknowledge(false, F("CALJOG requires -5 to +5 deg, excluding 0")); return;
    }
    if (zeroKnown) {
      acknowledge(false, F("CALJOG only before zero; use MOVE after zero")); return;
    }
    const int16_t requestedTenths = calibrationTenths + (int16_t)lroundf(delta * 10.0f);
    if (abs(requestedTenths) > (int)(MAX_CAL_OFFSET_DEG * 10.0f)) {
      acknowledge(false, F("Calibration jog offset limit reached")); return;
    }
    calibrationTenths = requestedTenths;
    targetSteps = degToSteps(calibrationTenths / 10.0f);
    acknowledge(true, F("Calibration jog accepted")); return;
  }
  if (!strncmp(line, "SPEED ", 6)) {
    float percent;
    if (!numberAfter(line + 6, percent) || percent < 1 || percent > 100 ||
        floorf(percent) != percent) {
      acknowledge(false, F("SPEED must be integer 1 to 100")); return;
    }
    speedPercent = (uint8_t)percent;
    acknowledge(true, F("Speed updated")); return;
  }
  acknowledge(false, F("Unknown command"));
}

void setup() {
  speedPercent = 100; // Restore full configured stepper speed on every board reset.
  PORTC |= _BV(PC3); // HIGH before making Y-MIN an output: active-low relay off.
  DDRC |= _BV(PC3);
  PORTD |= _BV(PD6); // Disable X driver before output setup.
  DDRD |= _BV(PD6) | _BV(PD7);
  DDRC |= _BV(PC5);
  PORTD &= ~_BV(PD7);
  Serial.begin(115200);
  commandGate(SERVO_CLOSED_DEG);
  motorEnable(true); // Hold base at its current physical position.
  Serial.println(F("{\"type\":\"ready\",\"message\":\"Magneto-Grid controller ready\"}"));
  sendStatus();
}

void loop() {
  while (Serial.available()) {
    const char c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      commandLine[commandLength] = '\0';
      if (commandLength) executeCommand(commandLine);
      commandLength = 0;
    } else if (commandLength < sizeof(commandLine) - 1) {
      commandLine[commandLength++] = c;
    } else {
      commandLength = 0;
      acknowledge(false, F("Command too long"));
    }
  }
  serviceMotor();
  serviceTrial();
  serviceFeed();
  serviceGate();
}
