import cv2
import numpy as np
import tensorflow as tf
import time # Added to handle timestamps for alerts
import os

# --- CONFIGURATION ---
# Replace this with the IP address printed in your Arduino Serial Monitor
ESP32_CAM_URL = "http://192.168.137.243:81/stream" 

# 1. Load the TFLite model
interpreter = tf.lite.Interpreter(model_path="potato_model.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Create output folder for detected disease images
output_folder = "detected_diseases"
if not os.path.exists(output_folder):
    os.makedirs(output_folder)
    print(f"Created folder: {output_folder}")

# 2. Define classes
class_names = ['Early Blight', 'Late Blight', 'Healthy']    

# 3. Connect to the Rover's Camera instead of laptop webcam
print(f"Connecting to Rover at {ESP32_CAM_URL}...")
cap = cv2.VideoCapture(ESP32_CAM_URL)

if not cap.isOpened():
    print("Error: Could not connect to the ESP32-CAM. Check the IP address and Wi-Fi.")
    exit()

print("Connection Successful! Starting AI Analysis... Press 'q' to quit.")

# Timer variable so we don't spam alerts every single frame
last_alert_time = 0 

while True:
    ret, frame = cap.read()
    if not ret:
        print("Lost connection to the stream.")
        break

    # 4. Pre-process the frame
    img = cv2.resize(frame, (96, 96))
    img = img.astype(np.float32) 
    img = np.expand_dims(img, axis=0)

    # 5. Run Inference
    interpreter.set_tensor(input_details[0]['index'], img)
    interpreter.invoke()
    output_data = interpreter.get_tensor(output_details[0]['index'])[0]
    
    # 6. Get results
    idx = np.argmax(output_data)
    label = class_names[idx]
    confidence = output_data[idx] * 100

    # 7. SENDING UPDATES / ALERTS
    # If it's a disease, and we are highly confident (>85%), and 5 seconds have passed since the last alert
    if label != 'Healthy' and confidence > 85.0:
        current_time = time.time()
        if current_time - last_alert_time > 5.0:
            print(f"🚨 ALERT: {label} detected on crop! Confidence: {confidence:.1f}%")
            
            # Save a picture of the diseased leaf for the project report
            timestamp = time.strftime("%Y%m%d-%H%M%S")
            filename = os.path.join(output_folder, f"disease_detected_{timestamp}.jpg")
            cv2.imwrite(filename, frame)
            print(f"📸 Saved image as {filename}\n")
            
            last_alert_time = current_time

    # 8. Display results on the screen
    color = (0, 255, 0) if label == 'Healthy' else (0, 0, 255)
    text = f"Potato {label}: {confidence:.1f}%"
    cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
    
    cv2.imshow('Rover Vision System (Press q to exit)', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()