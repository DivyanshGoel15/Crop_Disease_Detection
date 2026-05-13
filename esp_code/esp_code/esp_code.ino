#include <WiFi.h>
#include <ESP32Servo.h>

// --- Hotspot Credentials ---
const char* ssid = "DG";
const char* password = "12345678asdf";

WiFiServer server(80); // Host the control app on standard port 80

// --- L298N Motor Driver Pins ---
const int IN1 = 27; // Left Motors Forward
const int IN2 = 26; // Left Motors Backward
const int IN3 = 33; // Right Motors Forward
const int IN4 = 25; // Right Motors Backward

// --- Servo Pin ---
const int servoPin = 14; 
Servo cameraServo;
int servoPos = 90;

void setup() {
  Serial.begin(115200);

  // Initialize Motors
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  stopMotors();

  // Initialize Servo
  cameraServo.attach(servoPin);
  cameraServo.write(servoPos);

  // Connect to Wi-Fi Hotspot
  Serial.print("Connecting to WiFi...");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi Connected!");
  
  // Start the Control Server
  server.begin();
  Serial.print("Drive Rover using this IP on your phone: http://");
  Serial.println(WiFi.localIP());
}

void loop() {
  WiFiClient client = server.available();
  if (client) {
    String request = client.readStringUntil('\r');
    client.flush();

    // --- 1. TANK MOVEMENT LOGIC ---
    if (request.indexOf("/F") != -1) { moveForward(); }
    else if (request.indexOf("/B") != -1) { moveBackward(); }
    else if (request.indexOf("/R") != -1) { turnRight(); }
    else if (request.indexOf("/L") != -1) { turnLeft(); }
    else if (request.indexOf("/S") != -1) { stopMotors(); }
    
    // --- 2. CAMERA SERVO LOGIC ---
    else if (request.indexOf("/CamL") != -1) {
      servoPos += 20; if(servoPos > 180) servoPos = 180;
      cameraServo.write(servoPos);
    } else if (request.indexOf("/CamR") != -1) {
      servoPos -= 20; if(servoPos < 0) servoPos = 0;
      cameraServo.write(servoPos);
    } else if (request.indexOf("/CamC") != -1) {
      servoPos = 90;
      cameraServo.write(servoPos);
    }

    // --- 3. BUILD THE PHONE UI ---
    client.println("HTTP/1.1 200 OK");
    client.println("Content-type:text/html");
    client.println();
    client.print("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width, initial-scale=1.0, user-scalable=no'>");
    client.print("<style>body{background:#222;color:#fff;text-align:center;font-family:sans-serif;margin-top:20px;}");
    client.print("button{width:80px;height:80px;margin:10px;font-size:24px;border-radius:15px;background:#4CAF50;color:white;border:none;touch-action:manipulation;}");
    client.print(".stop-btn{background:#d9534f;}.cam-btn{background:#008CBA;height:60px;width:90px;}</style></head><body>");
    
    // Motor Controls
    client.print("<h2>Rover Drive</h2>");
    client.print("<button ontouchstart=\"fetch('/F')\" ontouchend=\"fetch('/S')\" onmousedown=\"fetch('/F')\" onmouseup=\"fetch('/S')\">&#8593;</button><br>");
    client.print("<button ontouchstart=\"fetch('/L')\" ontouchend=\"fetch('/S')\" onmousedown=\"fetch('/L')\" onmouseup=\"fetch('/S')\">&#8592;</button>");
    client.print("<button class=\"stop-btn\" ontouchstart=\"fetch('/S')\" onmousedown=\"fetch('/S')\">&#9724;</button>");
    client.print("<button ontouchstart=\"fetch('/R')\" ontouchend=\"fetch('/S')\" onmousedown=\"fetch('/R')\" onmouseup=\"fetch('/S')\">&#8594;</button><br>");
    client.print("<button ontouchstart=\"fetch('/B')\" ontouchend=\"fetch('/S')\" onmousedown=\"fetch('/B')\" onmouseup=\"fetch('/S')\">&#8595;</button>");
    
    // Servo Controls
    client.print("<hr style='margin: 20px; border-color: #444;'><h2>Camera Pan</h2>");
    client.print("<button class='cam-btn' onclick=\"fetch('/CamL')\">Left</button>");
    client.print("<button class='cam-btn' onclick=\"fetch('/CamC')\">Center</button>");
    client.print("<button class='cam-btn' onclick=\"fetch('/CamR')\">Right</button>");
    
    client.print("</body></html>");
    client.stop();
  }
  delay(10);
}

// --- Motor Control Functions ---
void moveForward() {
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW);
}
void moveBackward() {
  digitalWrite(IN1, LOW); digitalWrite(IN2, HIGH);
  digitalWrite(IN3, LOW); digitalWrite(IN4, HIGH);
}
void turnRight() {
  // Right wheels move, Left wheels halt
  digitalWrite(IN1, LOW);  digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW);
}
void turnLeft() {
  // Left wheels move, Right wheels halt
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);  digitalWrite(IN4, LOW);
}
void stopMotors() {
  digitalWrite(IN1, LOW); digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW); digitalWrite(IN4, LOW);
}