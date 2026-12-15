"""L'architecture du modèle, pour TorchServe : un ResNet18 à 37 sorties, comme à l'entraînement."""
from torchvision.models.resnet import BasicBlock, ResNet


class ResNet18Races(ResNet):
    def __init__(self):
        super().__init__(BasicBlock, [2, 2, 2, 2], num_classes=37)
