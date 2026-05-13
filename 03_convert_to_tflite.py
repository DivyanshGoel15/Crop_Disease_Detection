import tensorflow as tf

# 1. Load the trained model
model = tf.keras.models.load_model('potato_model.keras')

# 2. Set up the converter
converter = tf.lite.TFLiteConverter.from_keras_model(model)

# 3. Apply basic optimization (shrinks the model size)
converter.optimizations = [tf.lite.Optimize.DEFAULT]

# 4. Convert the model
tflite_model = converter.convert()

# 5. Save the TFLite file
with open('potato_model.tflite', 'wb') as f:
    f.write(tflite_model)

print("✅ Success! Your model is now converted to potato_model.tflite")