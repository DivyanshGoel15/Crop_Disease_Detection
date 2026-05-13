import tensorflow as tf
from tensorflow.keras import layers, models

# 1. Configuration
IMG_SIZE = 96 
BATCH_SIZE = 32
DATA_DIR = "./data/potato"

# 2. Lock the Labels
EXPECTED_CLASSES = ['Potato___Early_blight', 'Potato___Late_blight', 'Potato___healthy']

print("Loading data...")
train_ds = tf.keras.utils.image_dataset_from_directory(
    DATA_DIR, validation_split=0.2, subset="training", seed=123,
    image_size=(IMG_SIZE, IMG_SIZE), batch_size=BATCH_SIZE,
    class_names=EXPECTED_CLASSES
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    DATA_DIR, validation_split=0.2, subset="validation", seed=123,
    image_size=(IMG_SIZE, IMG_SIZE), batch_size=BATCH_SIZE,
    class_names=EXPECTED_CLASSES
)

# 3. THE PHONE-SCREEN SIMULATOR (Aggressive Augmentation)
# This mimics you holding the phone at weird angles with screen glare
data_augmentation = tf.keras.Sequential([
    layers.RandomFlip("horizontal_and_vertical"),
    layers.RandomRotation(0.3),    # Simulate holding the phone tilted
    layers.RandomZoom(0.3),        # Simulate holding the phone too close or far
    layers.RandomContrast(0.2),    # Simulate washed-out phone screens
    layers.RandomBrightness(0.2),  # Simulate screen glare and backlight
])

# 4. Build the Model
inputs = tf.keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3))

# Apply the distortions FIRST
x = data_augmentation(inputs)

# Then apply the correct mathematical scaling for MobileNetV2 [-1, 1]
x = layers.Rescaling(1./127.5, offset=-1)(x) 

# Load the ESP32 brain
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False, 
    weights='imagenet', 
    alpha=0.35
)
base_model.trainable = False 

x = base_model(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.4)(x) # Keep high so it doesn't memorize the lab photos
outputs = layers.Dense(3, activation='softmax')(x)

model = tf.keras.Model(inputs, outputs)

# 5. Balance the Dataset
# We still force the AI to value the Healthy images 6.5 times more
class_weights = {0: 1.0, 1: 1.0, 2: 6.5}

model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
              loss='sparse_categorical_crossentropy', 
              metrics=['accuracy'])

# 6. Train
print("\nStarting Heavy-Duty Training for Phone/Webcam Testing...")
model.fit(train_ds, validation_data=val_ds, epochs=15, class_weight=class_weights)

# 7. Save
model.save("potato_model.keras")
print("\n✅ Battle-tested model saved as potato_model.h5")