from dataclasses import asdict
from pathlib import Path

import torch
from torch import nn

from backend.ai.dataset_config import DatasetConfig
from backend.ai.data_pipeline import build_dataloaders
from backend.ai.resnet_model import build_resnet18


MODEL_PATH = Path(
    "backend/ai/checkpoints/resnet18_pneumonia.pt"
)


def evaluate_model(model, data_loader, device):
    model.eval()

    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in data_loader:
            images = images.to(device)
            labels = labels.flatten().long().to(device)

            outputs = model(images)
            predictions = outputs.argmax(dim=1)

            correct += (predictions == labels).sum().item()
            total += labels.size(0)

    return correct / total if total > 0 else 0.0


def train_model():
    config = DatasetConfig()

    torch.manual_seed(config.seed)

    device = torch.device("cpu")

    print("Loading dataset...")

    train_loader, val_loader, _ = build_dataloaders(
        config
    )

    print("Building pretrained ResNet18...")

    model = build_resnet18(
        num_classes=config.num_classes,
        pretrained=True,
        train_head_only=True
    ).to(device)

    criterion = nn.CrossEntropyLoss()

    optimizer = torch.optim.Adam(
        model.fc.parameters(),
        lr=0.001
    )

    for epoch in range(config.epochs):

        # Keep the frozen backbone and BatchNorm
        # statistics unchanged.
        model.eval()

        total_loss = 0.0

        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.flatten().long().to(device)

            optimizer.zero_grad()

            outputs = model(images)
            loss = criterion(outputs, labels)

            loss.backward()
            optimizer.step()

            total_loss += loss.item()

        average_loss = total_loss / len(train_loader)

        val_accuracy = evaluate_model(
            model,
            val_loader,
            device
        )

        print(
            f"Epoch {epoch + 1}/{config.epochs} | "
            f"Loss: {average_loss:.4f} | "
            f"Validation Accuracy: {val_accuracy:.4f}"
        )

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "dataset_config": asdict(config),
            "class_names": ["Normal", "Pneumonia"]
        },
        MODEL_PATH
    )

    print(f"Model saved to: {MODEL_PATH}")


if __name__ == "__main__":
    train_model()