import numpy as np
import tensorflow as tf
import os
from tensorflow.keras.preprocessing import image

# 1. Load your compressed ESP32 model
interpreter = tf.lite.Interpreter(model_path="potato_model.tflite")
interpreter.allocate_tensors()
input_idx = interpreter.get_input_details()[0]['index']
output_idx = interpreter.get_output_details()[0]['index']

# 2. Grab the very first HEALTHY image from your local Kaggle data
healthy_dir = "./data/potato/Potato___healthy"
test_img_path = os.path.join(healthy_dir, os.listdir(healthy_dir)[0])

# 3. Process it exactly how the AI was trained
img = image.load_img(test_img_path, target_size=(96, 96))
img_array = image.img_to_array(img) # Crucial normalization step
img_array = np.expand_dims(img_array, axis=0).astype(np.float32)

# 4. Force the AI to make a prediction
interpreter.set_tensor(input_idx, img_array)
interpreter.invoke()
confidence_scores = interpreter.get_tensor(output_idx)[0]

# 5. Print the raw truth
classes = ['Early Blight', 'Late Blight', 'Healthy']
print(f"--- RESULTS FOR A TRULY HEALTHY LEAF ---")
for i in range(3):
    print(f"{classes[i]}: {confidence_scores[i]*100:.2f}%")
print(f"\nAI's Final Answer: {classes[np.argmax(confidence_scores)]}")