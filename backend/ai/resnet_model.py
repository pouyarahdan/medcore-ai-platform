from torch import nn
from torchvision.models import resnet18, ResNet18_Weights


def build_resnet18(
    num_classes: int = 2,
    pretrained: bool = False,
    train_head_only: bool = False
):
    weights = ResNet18_Weights.DEFAULT if pretrained else None

    model = resnet18(weights=weights)

    if train_head_only:
        for param in model.parameters():
            param.requires_grad = False

    model.fc = nn.Linear(
        model.fc.in_features,
        num_classes
    )

    return model