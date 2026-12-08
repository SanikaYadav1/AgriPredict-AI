# Also add a folder dataset/PlantVillage/Not_a_plant/ with ~1000+ random non-plant photos (people, rooms, animals, vehicles, soil, sky)
# so the model learns to reject them. Download PlantVillage (folder-per-class) to dataset/PlantVillage/<class_name>/*.jpg, then: python train_plant.py
from pathlib import Path
import tensorflow as tf
Path("models").mkdir(exist_ok=True)
D = "dataset/PlantVillage"; kw = dict(image_size=(224, 224), batch_size=32, validation_split=.2, seed=42, label_mode="categorical")
tr = tf.keras.utils.image_dataset_from_directory(D, subset="training", **kw); va = tf.keras.utils.image_dataset_from_directory(D, subset="validation", **kw)
classes = tr.class_names; open("models/classes.txt", "w").write("\n".join(classes))
aug = tf.keras.Sequential([tf.keras.layers.RandomFlip(), tf.keras.layers.RandomRotation(.1), tf.keras.layers.RandomZoom(.1), tf.keras.layers.RandomBrightness(.2)])
base = tf.keras.applications.MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights="imagenet"); base.trainable = False
i = tf.keras.Input((224, 224, 3)); x = aug(i); x = x * 2 - 1     # app feeds pixels/255 -> map to [-1,1] here
x = base(x, training=False); x = tf.keras.layers.GlobalAveragePooling2D()(x); x = tf.keras.layers.Dropout(.3)(x)
m = tf.keras.Model(i, tf.keras.layers.Dense(len(classes), activation="softmax")(x))
# NOTE: data below is raw 0-255, so rescale first:
tr = tr.map(lambda a, b: (a / 255., b)); va = va.map(lambda a, b: (a / 255., b))
m.compile("adam", "categorical_crossentropy", metrics=["accuracy"]); m.fit(tr, validation_data=va, epochs=5)
m.save("models/plant_model.h5"); print("Saved. Tip: also test on real farm photos - accuracy there is usually lower.")
