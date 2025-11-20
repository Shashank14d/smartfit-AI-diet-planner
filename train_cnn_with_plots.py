import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import os

# Set random seed for reproducibility
np.random.seed(42)
tf.random.set_seed(42)

# Define paths for your image data
# Replace these with your actual data directories
data_dir = 'path_to_your_image_data'  # Update this path
train_dir = os.path.join(data_dir, 'train')
validation_dir = os.path.join(data_dir, 'validation')

# Image parameters
img_height = 128
img_width = 128
batch_size = 32

# Data augmentation and generators
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest'
)

validation_datagen = ImageDataGenerator(rescale=1./255)

# Comment out these generators if you don't have the image data directories set up yet
# Uncomment and use them when you have your data ready

'''
train_generator = train_datagen.flow_from_directory(
    train_dir,
    target_size=(img_height, img_width),
    batch_size=batch_size,
    class_mode='categorical'
)

validation_generator = validation_datagen.flow_from_directory(
    validation_dir,
    target_size=(img_height, img_width),
    batch_size=batch_size,
    class_mode='categorical'
)

# Get number of classes from the generator
num_classes = train_generator.num_classes
'''

# For demonstration, we'll set num_classes manually
# Replace this with the actual number of classes in your dataset
num_classes = 3  # Update this based on your classification task

# Build the CNN model (similar to your existing cnn.py)
model = Sequential([
    Conv2D(32, (3, 3), activation='relu', input_shape=(img_height, img_width, 3)),
    MaxPooling2D((2, 2)),
    Conv2D(64, (3, 3), activation='relu'),
    MaxPooling2D((2, 2)),
    Conv2D(128, (3, 3), activation='relu'),
    MaxPooling2D((2, 2)),
    Flatten(),
    Dense(128, activation='relu'),
    Dropout(0.5),
    Dense(num_classes, activation='softmax')
])

# Compile the model
model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Print model summary
model.summary()

# For demonstration, we'll create some dummy data
# Remove this section when you have your actual data generators set up

# Create dummy data for demonstration
x_train = np.random.rand(500, img_height, img_width, 3)
y_train = tf.keras.utils.to_categorical(np.random.randint(0, num_classes, 500), num_classes)
x_val = np.random.rand(100, img_height, img_width, 3)
y_val = tf.keras.utils.to_categorical(np.random.randint(0, num_classes, 100), num_classes)

# Train the model with dummy data
# Replace this with your actual training data when ready
history = model.fit(
    x_train, y_train,
    epochs=40,
    batch_size=batch_size,
    validation_data=(x_val, y_val),
    verbose=1
)

# When you have your data generators ready, use this instead:
'''
history = model.fit(
    train_generator,
    epochs=40,
    validation_data=validation_generator,
    verbose=1
)
'''

# Save the trained model
model.save("cnn_model.h5")
print("Model saved as cnn_model.h5")

# Create plots for accuracy and loss
plt.figure(figsize=(15, 6))

# Plot training & validation accuracy
plt.subplot(1, 2, 1)
plt.plot(history.history['accuracy'], 'b-', label='Training Accuracy')
plt.plot(history.history['val_accuracy'], 'orange', label='Validation Accuracy')
plt.title('Training & Validation Accuracy')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.grid(True)
plt.legend(loc='lower right')

# Plot training & validation loss
plt.subplot(1, 2, 2)
plt.plot(history.history['loss'], 'b-', label='Training Loss')
plt.plot(history.history['val_loss'], 'orange', label='Validation Loss')
plt.title('Training & Validation Loss')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.grid(True)
plt.legend(loc='upper right')

# Save and show the plots
plt.tight_layout()
plt.savefig('cnn_training_history.png', dpi=300)
plt.show()

print("Training history plots have been saved as 'cnn_training_history.png'")