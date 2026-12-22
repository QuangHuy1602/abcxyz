import albumentations as A
import numpy as np
import torch
from albumentations.pytorch import ToTensorV2


def build_transforms(image_size=256):
    identity_norm = A.Normalize(mean=(0.0,), std=(1.0,), max_pixel_value=1.0)

    geometry = A.Compose([
        A.HorizontalFlip(p=0.5),
        A.VerticalFlip(p=0.5),
        A.Rotate(limit=20, p=0.5),
    ])

    weak = A.Compose([
        A.Resize(image_size, image_size),
        identity_norm,
        ToTensorV2(),
    ])

    strong = A.Compose([
        A.Resize(image_size, image_size),
        A.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3, hue=0.1, p=0.8),
        A.RandomBrightnessContrast(p=0.5),
        A.GaussianBlur(p=0.5),
        identity_norm,
        ToTensorV2(),
    ])

    test = A.Compose([
        A.Resize(image_size, image_size),
        identity_norm,
        ToTensorV2(),
    ])
    return geometry, weak, strong, test


def apply_weak_strong(geometry_transform, weak_transform, strong_transform, images):
    weak_images, strong_images = [], []
    for i in range(images.size(0)):
        image = images[i].detach().cpu().numpy()
        image_geometry = geometry_transform(image=image)["image"]
        weak_images.append(weak_transform(image=image_geometry)["image"])
        strong_images.append(strong_transform(image=image_geometry)["image"])
    return torch.stack(weak_images), torch.stack(strong_images)


def apply_labeled(geometry_transform, weak_transform, images, masks):
    weak_images, labeled_images, transformed_masks = [], [], []
    for i in range(images.size(0)):
        image = images[i].detach().cpu().numpy()
        mask = masks[i].detach().cpu().numpy().astype(np.int32)
        geometry = geometry_transform(image=image, mask=mask)
        transformed = weak_transform(image=geometry["image"], mask=geometry["mask"])
        weak_image = transformed["image"]
        weak_mask = transformed["mask"].long()
        weak_images.append(weak_image)
        labeled_images.append(weak_image.clone())
        transformed_masks.append(weak_mask)
    weak_batch = torch.stack(weak_images)
    mask_batch = torch.stack(transformed_masks)
    return weak_batch, mask_batch, torch.stack(labeled_images), mask_batch.clone()
