from pathlib import Path

import torch
from PIL import Image

from backend.ai.dataset_config import DatasetConfig
from backend.ai.data_pipeline import get_transforms
from backend.ai.resnet_model import build_resnet18


class PneumoniaPredictor:

    def __init__(
        self,
        model_path="backend/ai/checkpoints/resnet18_pneumonia.pt"
    ):
        checkpoint = torch.load(
            Path(model_path),
            map_location="cpu",
            weights_only=True
        )

        self.config = DatasetConfig(
            **checkpoint["dataset_config"]
        )

        self.class_names = checkpoint["class_names"]

        self.transform = get_transforms(self.config)

        self.model = build_resnet18(
            num_classes=len(self.class_names),
            pretrained=False
        )

        self.model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        self.model.eval()

    def predict(self, image: Image.Image):
        image = image.convert("RGB")

        input_tensor = self.transform(
            image
        ).unsqueeze(0)

        with torch.inference_mode():
            outputs = self.model(input_tensor)

            probabilities = torch.softmax(
                outputs,
                dim=1
            )[0]

        predicted_index = probabilities.argmax().item()

        return {
            "prediction": self.class_names[predicted_index],
            "confidence": round(
                probabilities[predicted_index].item(),
                4
            )
        }