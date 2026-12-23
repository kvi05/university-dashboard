# -*- coding: utf-8 -*-
"""Train a Keras convolutional network on the provided MNIST train split."""

import os

os.environ.setdefault("KERAS_BACKEND", "jax")

import keras

from mnist_data import BASE_DIR, load_split

MODEL_FILE = BASE_DIR / "mnist_cnn.keras"
EPOCHS = 5
BATCH_SIZE = 128


def build_model():
    model = keras.Sequential(
        [
            keras.Input(shape=(28, 28, 1)),
            keras.layers.Conv2D(16, kernel_size=3, activation="relu"),
            keras.layers.MaxPooling2D(pool_size=2),
            keras.layers.Conv2D(32, kernel_size=3, activation="relu"),
            keras.layers.MaxPooling2D(pool_size=2),
            keras.layers.Flatten(),
            keras.layers.Dense(32, activation="relu"),
            keras.layers.Dropout(0.3),
            keras.layers.Dense(10, activation="softmax"),
        ],
        name="mnist_cnn",
    )
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def main():
    print("Загрузка обучающей выборки train...")
    x_train, y_train = load_split("train")
    print(f"train: {len(x_train)} изображений; test не используется для обучения.")

    model = build_model()
    model.summary()
    model.fit(
        x_train,
        y_train,
        batch_size=BATCH_SIZE,
        epochs=EPOCHS,
        shuffle=True,
    )
    model.save(MODEL_FILE)
    print(f"Модель сохранена: {MODEL_FILE}")

    print("Итоговая оценка на отдельной тестовой выборке test...")
    x_test, y_test = load_split("test")
    loss, accuracy = model.evaluate(x_test, y_test, batch_size=BATCH_SIZE, verbose=0)
    print(f"test loss: {loss:.4f}")
    print(f"test accuracy: {accuracy:.4%}")


if __name__ == "__main__":
    main()
