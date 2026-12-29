from functools import lru_cache

from PIL import Image

from backend.ai.base_model import BaseAIModel
from backend.ai.inference import PneumoniaPredictor


@lru_cache(maxsize=1)
def get_predictor():
    return PneumoniaPredictor()


class SimpleClassifier(BaseAIModel):

    def predict(self, file):
        file.file.seek(0)

        with Image.open(file.file) as image:
            result = get_predictor().predict(image)

        return result