import cv2
import numpy as np
import tensorflow as tf

# 1. Load the TFLite model
interpreter = tf.lite.Interpreter(model_path="potato_model.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# 2. Define classes (Strictly locked to our training order)
class_names = ['Early Blight', 'Late Blight', 'Healthy']

# 3. Start Webcam
cap = cv2.VideoCapture(0)

print("Starting Live Feed... Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # 4. Pre-process the frame
    img = cv2.resize(frame, (96, 96))
    
    # THE FIX: Just convert to float32. DO NOT divide by 255.0!
    # The AI's internal Rescaling layer handles the math now.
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

    # 7. Display results on the screen
    color = (0, 255, 0) if label == 'Healthy' else (0, 0, 255)
    text = f"Potato {label}: {confidence:.1f}%"
    cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
    
    cv2.imshow('Potato Disease Detector (Press q to exit)', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()