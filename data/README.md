# Data

No training data is stored in this repository.

Both models were trained on public, pre-annotated datasets from
[Roboflow Universe](https://universe.roboflow.com), exported in YOLOv5 PyTorch format:

| Model | Dataset | Size |
|---|---|---|
| Plate detector (used by the app) | Shipping-container images with the ID region annotated | ~4,300 images |
| Character detector (experiment) | Vehicle licence plates with one box per character, cleaned from 87 to 36 classes (A–Z, 0–9) | ~9,500 images |

Preprocessing applied in Roboflow: resize to 640×640 ("fit within", grey padding) and grayscale.
Augmentations (up to 3 variants per image): rotation ±10°, brightness ±25 %, noise up to 5 %, blur up to 2 px.

To retrain, export a dataset from Roboflow in YOLOv5 format into this folder and see
[`notebooks/`](../notebooks/README.md).

A few sample images for testing the running app are in [`assets/sample_images/`](../assets/sample_images).
