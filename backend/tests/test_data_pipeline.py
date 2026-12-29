import numpy as np
import pytest
from PIL import Image

from backend.ai.dataset_config import DatasetConfig
from backend.ai.data_pipeline import (
    get_transforms,
    select_samples
)


class FakeDataset:
    def __init__(self):
        self.labels = np.array(
            [0] * 10 + [1] * 10
        ).reshape(-1, 1)


def test_select_samples_balanced():
    dataset = FakeDataset()

    subset = select_samples(dataset, 8, 42)
    labels = dataset.labels[subset.indices].flatten()

    assert len(subset) == 8
    assert np.sum(labels == 0) == 4
    assert np.sum(labels == 1) == 4


def test_select_samples_reproducible():
    dataset = FakeDataset()

    first = select_samples(dataset, 8, 42)
    second = select_samples(dataset, 8, 42)

    assert first.indices == second.indices


def test_select_samples_invalid_count():
    dataset = FakeDataset()

    with pytest.raises(ValueError):
        select_samples(dataset, 7, 42)


def test_image_preprocessing():
    config = DatasetConfig(input_size=128)

    image = Image.new(
        "RGB",
        (300, 200),
        color="white"
    )

    processed = get_transforms(config)(image)

    assert processed.shape == (3, 128, 128)