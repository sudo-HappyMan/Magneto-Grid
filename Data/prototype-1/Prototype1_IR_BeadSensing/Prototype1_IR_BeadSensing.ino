#include <Servo.h>

Servo myservo; 
int pos = 0;
int servo_angle = 135;

// --- Pin Definitions ---
const int PIN_SENSOR_A = A0; 
const int PIN_SENSOR_B = A1; 

// --- Calibration Settings ---
const unsigned long CALIBRATION_TIME_MS = 3000; // 3 seconds for initial calibration
bool isCalibrated = false;

unsigned long sumA = 0;
unsigned long sumB = 0;
unsigned long sampleCount = 0;

int baselineA = 0;
int baselineB = 0;

// --- Detection Settings ---
// How much the analog reading needs to drop below the baseline to count as a bead.
// You may need to tune this number based on your live readings.
const int SENSITIVITY_DROP = 30; 

// --- State Tracking Variables ---
bool isBlockedA = false;
unsigned long beadCountA = 0;

bool isBlockedB = false;
unsigned long beadCountB = 0;

void setup() {
  Serial.begin(9600);
  Serial.println("Starting 3-second calibration. Do NOT drop beads yet...");
  myservo.attach(9);
}

void loop() {
  myservo.write(servo_angle);
  unsigned long currentMillis = millis();
  int rawA = analogRead(PIN_SENSOR_A);
  int rawB = analogRead(PIN_SENSOR_B);

  // ==========================================
  // PHASE 1: CALIBRATION
  // ==========================================
  if (!isCalibrated) {
    if (currentMillis < CALIBRATION_TIME_MS) {
      sumA += rawA;
      sumB += rawB;
      sampleCount++;
      delay(5); // Small delay to prevent counting too fast
    } else {
      // Calculate the averages
      baselineA = sumA / sampleCount;
      baselineB = sumB / sampleCount;
      isCalibrated = true;
      
      Serial.println("--- Calibration Complete ---");
      Serial.print("Baseline A: "); Serial.println(baselineA);
      Serial.print("Baseline B: "); Serial.println(baselineB);
      Serial.println("System Ready. Drop beads!");
      Serial.println("Time(s),Branch,Event,Count");
    }
    return; // Skip the rest of the loop until calibration is done
  }

  // ==========================================
  // PHASE 2: BEAD DETECTION
  // ==========================================
  
  float currentTimeSec = currentMillis / 1000.0;

  // Calculate the thresholds based on the calibrated baselines
  int thresholdA = baselineA - SENSITIVITY_DROP;
  int thresholdB = baselineB - SENSITIVITY_DROP;

  // --- Check Branch A ---
  bool currentlyBlockedA = (rawA < thresholdA);

  if (currentlyBlockedA && !isBlockedA) {
    isBlockedA = true;
    beadCountA++;
    Serial.print(currentTimeSec);
    Serial.print(",A,CROSSING,");
    Serial.println(beadCountA);
  } 
  else if (!currentlyBlockedA && isBlockedA) {
    isBlockedA = false;
  }

  // --- Check Branch B ---
  bool currentlyBlockedB = (rawB < thresholdB);

  if (currentlyBlockedB && !isBlockedB) {
    isBlockedB = true;
    beadCountB++;
    Serial.print(currentTimeSec);
    Serial.print(",B,CROSSING,");
    Serial.println(beadCountB);
  } 
  else if (!currentlyBlockedB && isBlockedB) {
    isBlockedB = false;
  }
}