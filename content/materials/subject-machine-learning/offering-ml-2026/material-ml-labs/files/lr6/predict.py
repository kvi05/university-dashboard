# -*- coding: utf-8 -*-
"""Evaluate the saved MNIST model or classify a user-provided image."""

import argparse
import os

os.environ.setdefault("KERAS_BACKEND", "jax")

import keras
import numpy as np

from lab06 import MODEL_FILE
from mnist_data import load_image_file, load_split


def parse_args():
    parser = argparse.ArgumentParser(
        description="Проверка сохранённой CNN-модели на MNIST."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--image", help="Путь к одному изображению цифры.")
    mode.add_argument(
        "--test",
        action="store_true",
        help="Оценить точность на всей готовой выборке test.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if not MODEL_FILE.is_file():
        raise FileNotFoundError(
            f"Модель не найдена: {MODEL_FILE}. Сначала запустите lab06.py."
        )
    model = keras.models.load_model(MODEL_FILE)

    if args.image:
        image = load_image_file(args.image)
        probabilities = model.predict(image, verbose=0)[0]
        prediction = int(np.argmax(probabilities))
        print(f"Предсказанная цифра: {prediction}")
        print("Вероятности по цифрам:")
        for digit, probability in enumerate(probabilities):
            print(f"  {digit}: {probability:.2%}")
        return

    print("Загрузка готовой тестовой выборки test...")
    x_test, y_test = load_split("test")
    loss, accuracy = model.evaluate(x_test, y_test, verbose=0)
    predictions = np.argmax(model.predict(x_test, verbose=0), axis=1)
    print(f"test loss: {loss:.4f}")
    print(f"test accuracy: {accuracy:.4%}")
    for digit in range(10):
        mask = y_test == digit
        digit_accuracy = np.mean(predictions[mask] == y_test[mask])
        print(f"Точность для цифры {digit}: {digit_accuracy:.2%}")


if __name__ == "__main__":
    main()
