// --- Pin Definitions ---
const int PIN_SENSOR_A = A0; // Phototransistor analog output for Branch A
const int PIN_SENSOR_B = A1; // Phototransistor analog output for Branch B

void setup() {
  Serial.begin(9600);
  // Print a header for the Serial Plotter
  Serial.println("Branch_A,Branch_B");
}

void loop() {
  // Read the raw analog values (0 to 1023)
  int rawA = analogRead(PIN_SENSOR_A);
  int rawB = analogRead(PIN_SENSOR_B);

  // Print the values separated by a comma
  Serial.print(rawA);
  Serial.print(",");
  Serial.println(rawB);

  // A 20ms delay prevents flooding the serial buffer 
  // while remaining fast enough to catch a passing 3mm bead
  delay(20);
}