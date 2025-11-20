import os
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras import layers, models
from sklearn.model_selection import train_test_split

# ✅ Path to dataset
dataset_path = r"C:\\Users\\LENOVO\\OneDrive\\Desktop\\Dataset\\Dataset"

# ✅ Image settings
img_size = (150, 150)
valid_exts = [".jpg", ".jpeg", ".png", ".bmp", ".gif"]

X = []
y = []
class_names = sorted(os.listdir(dataset_path))

print("🔍 Loading dataset...")

for label, class_name in enumerate(class_names):
    class_dir = os.path.join(dataset_path, class_name)
    if not os.path.isdir(class_dir):
        continue
    
    for file in os.listdir(class_dir):
        file_path = os.path.join(class_dir, file)

        if not any(file.lower().endswith(ext) for ext in valid_exts):
            continue

        try:
            img = Image.open(file_path).convert("RGB")
            img = img.resize(img_size)
            X.append(np.array(img))
            y.append(label)
        except Exception as e:
            print(f"❌ Skipped corrupted image: {file_path}")

X = np.array(X, dtype="float32") / 255.0
y = np.array(y)

print(f"✅ Loaded {len(X)} valid images across {len(class_names)} classes")

# ✅ Train-test split
X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ✅ Build CNN model
model = models.Sequential([
    layers.Input(shape=(150, 150, 3)),
    layers.Conv2D(32, (3,3), activation='relu'),
    layers.MaxPooling2D((2,2)),

    layers.Conv2D(64, (3,3), activation='relu'),
    layers.MaxPooling2D((2,2)),

    layers.Conv2D(128, (3,3), activation='relu'),
    layers.MaxPooling2D((2,2)),

    layers.Flatten(),
    layers.Dense(128, activation='relu'),
    layers.Dense(len(class_names), activation='softmax')  # auto handles #classes
])

model.compile(optimizer='adam',
              loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])

model.summary()

# ✅ Train model
history = model.fit(
    X_train, y_train,
    validation_data=(X_val, y_val),
    epochs=15,
    batch_size=32
)

# ✅ Save model
model.save("diet_cnn_model.h5")
print("🎉 Model training completed and saved as diet_cnn_model.h5")
