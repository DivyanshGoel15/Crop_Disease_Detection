import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing import image
import os

# 1. Load the TFLite model and allocate tensors
interpreter = tf.lite.Interpreter(model_path="potato_model.tflite")
interpreter.allocate_tensors()

# Get input and output details
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# 2. Define the classes (Must match your training order)
# 0: Early Blight, 1: Late Blight, 2: Healthy
class_names = ['Potato Early Blight', 'Potato Late Blight', 'Potato Healthy']

def predict_image(img_path):
    # Load and preprocess image to 96x96
    img = image.load_img(img_path, target_size=(96, 96))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = img_array / 255.0  # Normalize

    # Set the tensor to the image data
    interpreter.set_tensor(input_details[0]['index'], img_array)

    # Run the "brain"
    interpreter.invoke()

    # Get the result
    output_data = interpreter.get_tensor(output_details[0]['index'])
    prediction = np.argmax(output_data)
    
    return class_names[prediction], output_data[0][prediction]

# 3. Test it on a few images from your data folder
test_dir = "./data/potato/Potato___healthy"
test_file = os.listdir(test_dir)[0] # Grab the first image
path = os.path.join(test_dir, test_file)

result, confidence = predict_image(path)
print(f"Prediction: {result}")
print(f"Confidence: {confidence * 100:.2f}%")