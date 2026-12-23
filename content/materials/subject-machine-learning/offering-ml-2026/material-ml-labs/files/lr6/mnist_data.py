# -*- coding: utf-8 -*-
"""Loading and preprocessing the MNIST images listed in mnist.ndjson."""

import http.client
import io
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
ANNOTATIONS_FILE = BASE_DIR / "mnist.ndjson"
CACHE_DIR = BASE_DIR / ".cache" / "mnist"
IMAGE_SIZE = (28, 28)
DOWNLOAD_WORKERS = 4
DOWNLOAD_BATCH_SIZE = DOWNLOAD_WORKERS * 16
DOWNLOAD_ATTEMPTS = 4
DOWNLOAD_TIMEOUT = 60


def read_records(split):
    if split not in ("train", "test"):
        raise ValueError("Раздел должен быть 'train' или 'test'.")
    if not ANNOTATIONS_FILE.is_file():
        raise FileNotFoundError(f"Файл датасета не найден: {ANNOTATIONS_FILE}")

    records = []
    with ANNOTATIONS_FILE.open(encoding="utf-8") as dataset:
        for line_number, line in enumerate(dataset, start=1):
            entry = json.loads(line)
            if entry.get("type") != "image" or entry.get("split") != split:
                continue
            labels = entry.get("annotations", {}).get("classification", [])
            if len(labels) != 1 or not 0 <= int(labels[0]) <= 9:
                raise ValueError(
                    f"Некорректная метка в строке {line_number} файла датасета."
                )
            if not entry.get("url") or not entry.get("file"):
                raise ValueError(
                    f"Нет URL или имени файла в строке {line_number}."
                )
            records.append((entry, int(labels[0])))

    if not records:
        raise ValueError(f"В файле датасета нет изображений раздела {split!r}.")
    return records


def _download_image(record, split):
    entry, _ = record
    filename = Path(entry["file"]).name
    if not filename:
        raise ValueError("В записи датасета указано пустое имя изображения.")
    image_path = CACHE_DIR / split / filename
    image_path.parent.mkdir(parents=True, exist_ok=True)

    if image_path.is_file():
        try:
            with Image.open(image_path) as image:
                image.verify()
            return image_path
        except (OSError, ValueError):
            image_path.unlink()

    request = Request(entry["url"], headers={"User-Agent": "MNIST-lab/1.0"})
    retryable_http_codes = {408, 429, 500, 502, 503, 504}
    last_error = None
    for attempt in range(1, DOWNLOAD_ATTEMPTS + 1):
        try:
            with urlopen(request, timeout=DOWNLOAD_TIMEOUT) as response:
                image_bytes = response.read()
            break
        except HTTPError as error:
            status_code = error.code
            error.close()
            if status_code not in retryable_http_codes:
                raise RuntimeError(
                    f"Сервер вернул HTTP {status_code} для {filename}. "
                    "Проверьте срок действия URL в mnist.ndjson."
                ) from error
            last_error = error
        except (URLError, TimeoutError, OSError, http.client.HTTPException) as error:
            last_error = error

        if attempt < DOWNLOAD_ATTEMPTS:
            delay = 2 ** (attempt - 1)
            print(
                f"Временная ошибка загрузки {filename}; "
                f"повтор через {delay} с ({attempt}/{DOWNLOAD_ATTEMPTS - 1})."
            )
            time.sleep(delay)
    else:
        raise RuntimeError(
            f"Не удалось загрузить {filename} после {DOWNLOAD_ATTEMPTS} попыток. "
            "Уже загруженные изображения сохранены в кэше; перезапустите "
            "скрипт после проверки интернет-соединения."
        ) from last_error

    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            image.verify()
    except (OSError, ValueError) as error:
        raise RuntimeError(
            f"Сервер вернул некорректное изображение для {filename}."
        ) from error
    image_path.write_bytes(image_bytes)
    return image_path


def load_split(split):
    """Return all images and labels for the requested predefined split."""
    records = read_records(split)
    images = np.empty((len(records), 28, 28, 1), dtype=np.float32)
    labels = np.empty(len(records), dtype=np.int32)

    with ThreadPoolExecutor(max_workers=DOWNLOAD_WORKERS) as executor:
        for batch_start in range(0, len(records), DOWNLOAD_BATCH_SIZE):
            batch = records[batch_start:batch_start + DOWNLOAD_BATCH_SIZE]
            image_paths = executor.map(
                lambda record: _download_image(record, split),
                batch,
            )
            for offset, ((_, label), image_path) in enumerate(zip(batch, image_paths)):
                index = batch_start + offset
                with Image.open(image_path) as image:
                    image = image.convert("L")
                    if image.size != IMAGE_SIZE:
                        image = image.resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
                    images[index, :, :, 0] = (
                        np.asarray(image, dtype=np.float32) / 255.0
                    )
                labels[index] = label
                if (index + 1) % 5000 == 0 or index + 1 == len(records):
                    print(
                        f"Загружено изображений {split}: "
                        f"{index + 1}/{len(records)}",
                        flush=True,
                    )

    return images, labels


def load_image_file(path):
    """Load one user-provided image using the same preprocessing as the dataset."""
    image_path = Path(path).expanduser()
    if not image_path.is_file():
        raise FileNotFoundError(f"Файл изображения не найден: {image_path}")
    with Image.open(image_path) as image:
        image = image.convert("L")
        if image.size != IMAGE_SIZE:
            image = image.resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
        image_array = np.asarray(image, dtype=np.float32) / 255.0
    return image_array[np.newaxis, :, :, np.newaxis]
