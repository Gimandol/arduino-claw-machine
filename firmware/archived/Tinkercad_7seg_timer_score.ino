// Arduino Uno; two single-digit COMMON CATHODE 7-segment displays
// Each a-g segment MUST use its own 220-330 ohm resistor.
const int timePins[7] = {2,3,4,5,6,7,8};          // a,b,c,d,e,f,g
const int scorePins[7] = {9,10,11,12,13,A0,A1};   // a,b,c,d,e,f,g
const int buzzerPin=A2, startPin=A3, scoreButtonPin=A4;
const byte patterns[10][7] = {
 {1,1,1,1,1,1,0},{0,1,1,0,0,0,0},{1,1,0,1,1,0,1},
 {1,1,1,1,0,0,1},{0,1,1,0,0,1,1},{1,0,1,1,0,1,1},
 {1,0,1,1,1,1,1},{1,1,1,0,0,0,0},{1,1,1,1,1,1,1},
 {1,1,1,1,0,1,1}
};
int secondsLeft=9, score=0;
bool running=false;
unsigned long lastTick=0;
int prevStart=HIGH, prevScore=HIGH;

void showDigit(int value, const int pins[7]) {
  value=constrain(value,0,9);
  for(int i=0;i<7;i++) digitalWrite(pins[i], patterns[value][i] ? HIGH : LOW);
}
void showAll(){ showDigit(secondsLeft,timePins); showDigit(score,scorePins); }

void setup(){
  for(int i=0;i<7;i++){ pinMode(timePins[i],OUTPUT); pinMode(scorePins[i],OUTPUT); }
  pinMode(buzzerPin,OUTPUT);
  pinMode(startPin,INPUT_PULLUP);
  pinMode(scoreButtonPin,INPUT_PULLUP);
  showAll();
}
void loop(){
  int s=digitalRead(startPin), p=digitalRead(scoreButtonPin);
  if(prevStart==HIGH && s==LOW && !running){
    secondsLeft=9; score=0; running=true; lastTick=millis(); showAll();
    tone(buzzerPin,1200,80);
  }
  prevStart=s;
  if(prevScore==HIGH && p==LOW && running){
    score=(score+1)%10; showDigit(score,scorePins); tone(buzzerPin,1800,120);
  }
  prevScore=p;
  if(running && millis()-lastTick>=1000UL){
    lastTick+=1000UL;
    if(secondsLeft>0){ secondsLeft--; showDigit(secondsLeft,timePins); }
    if(secondsLeft==0){ running=false; tone(buzzerPin,700,500); }
  }
}
