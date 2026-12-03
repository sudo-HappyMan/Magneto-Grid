// Magneto-Grid IR acquisition v1. Arduino Mega 2560; R1=A0 ... R12=A11.
// Receivers require their individual load resistors. Emitters stay continuously on.
// Binary CRC-protected raw ADC stream at 500 scans/s, 250000 baud.
// Each input is read twice; the first conversion after switching is discarded.
// No bead counting or long refractory delay is performed on the board.
#include <Arduino.h>
#if !defined(__AVR_ATmega2560__)
#error Select Arduino Mega or Mega 2560, ATmega2560.
#endif

const uint32_t SCAN_PERIOD_US = 2000;
const uint8_t pins[12] = {A0,A1,A2,A3,A4,A5,A6,A7,A8,A9,A10,A11};
bool streaming = false;
uint32_t sequence = 0, nextScanUs = 0;
char command[20];
uint8_t commandLength = 0;
bool overflowed = false;

void put16(uint8_t *p, uint16_t n) { p[0]=n; p[1]=n>>8; }
void put32(uint8_t *p, uint32_t n) { for (uint8_t i=0;i<4;++i) p[i]=n>>(8*i); }
uint16_t crc16(const uint8_t *p, uint8_t count) {
  uint16_t crc=0xFFFF;
  while(count--) {
    crc ^= (uint16_t)*p++ << 8;
    for(uint8_t b=0;b<8;++b) crc = crc&0x8000 ? (crc<<1)^0x1021 : crc<<1;
  }
  return crc;
}
// Packet: AA55, version, type, seq:u32, scan_start_us:u32, scan_span_us:u16,
// 12*u16 ADC, CRC16-CCITT of bytes 2..37. Total 40 bytes, little endian.
void sendFrame(uint8_t type, uint32_t seq, uint32_t start, uint16_t span, uint16_t *raw) {
  uint8_t packet[40];
  packet[0]=0xAA; packet[1]=0x55; packet[2]=1; packet[3]=type;
  put32(packet+4,seq); put32(packet+8,start); put16(packet+12,span);
  for(uint8_t i=0;i<12;++i) put16(packet+14+2*i,raw[i]);
  put16(packet+38,crc16(packet+2,36));
  // Never stall acquisition for USB: missing packets are visible in sequence IDs.
  if(Serial.availableForWrite() >= 40) Serial.write(packet,40);
}
void hello() {
  uint16_t info[12]={0x4D47,0x4952,500,2000,2,2,0,0,0,0,0,0};
  sendFrame(2,sequence,micros(),0,info);
}
void execute() {
  if(!strcmp(command,"HELLO")) hello();
  else if(!strcmp(command,"START")) {
    streaming=true; sequence=0; nextScanUs=micros();
  } else if(!strcmp(command,"STOP")) streaming=false;
}
void setup() {
  analogReference(DEFAULT); // AVcc reference; raw 10-bit ADC codes, not calibrated volts.
#if defined(__AVR__)
  // Prototype 1 accelerated its ADC to sample short bead shadows. Prescaler 64
  // gives this 12-channel scan time to finish within 2 ms while retaining more
  // settling time than the prototype's prescaler 16.
  ADCSRA = (ADCSRA & 0xF8) | 0x06;
#endif
  for(uint8_t i=0;i<12;++i) { pinMode(pins[i],INPUT); digitalWrite(pins[i],LOW); }
  Serial.begin(250000);
  hello();
}
void loop() {
  // Bound command work per iteration to keep scan timing predictable.
  for(uint8_t n=0;n<20 && Serial.available();++n) {
    char c=Serial.read();
    if(c=='\r') continue;
    if(c=='\n') {
      command[commandLength]=0;
      if(!overflowed) execute();
      commandLength=0; overflowed=false;
    } else if(commandLength<sizeof(command)-1) command[commandLength++]=c;
    else overflowed=true;
  }
  if(!streaming || (int32_t)(micros()-nextScanUs)<0) return;
  const uint32_t start=micros();
  // Advance over missed scheduling slots instead of manufacturing catch-up samples.
  uint32_t missed=(start-nextScanUs)/SCAN_PERIOD_US;
  sequence+=missed;
  nextScanUs+=(missed+1)*SCAN_PERIOD_US;
  uint16_t raw[12];
  for(uint8_t i=0;i<12;++i) { analogRead(pins[i]); raw[i]=analogRead(pins[i]); }
  uint16_t span=(uint16_t)(micros()-start);
  sendFrame(1,sequence++,start,span,raw);
}
