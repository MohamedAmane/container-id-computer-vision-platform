# Container ID Recognition — Computer Vision Platform

Reading a shipping-container ID (ISO 6346, e.g. `MSCU1234567`) from a photo, and logging the container's movement in a web app.
A YOLOv5 detector locates the ID region (**mAP@50 = 0.638**), EasyOCR reads it, and a Django + Angular app records who moved which container where.

> Proof of concept built during a 1-month first-year engineering internship at **Marsa Maroc** (Port of Casablanca), June 2025.
> Individual project: data preparation, model training, backend and frontend were all done by me.

## Highlights

- **Two-stage vision pipeline**: YOLOv5s fine-tuned on ~4,300 container images to find the ID region, then OCR on the crop.
- **ID-region detector**: precision 0.80, recall 0.72, mAP@50 0.638, mAP@50-95 0.39 on the validation set (67 epochs).
- **Custom OCR experiment**: a second YOLOv5s trained to detect the 36 characters (A–Z, 0–9) on ~9,500 licence-plate images reached mAP@50 0.913 on its own validation set, but failed on container IDs because of domain gap. It was documented and dropped in favour of EasyOCR.
- **Full-stack integration**: REST API (Django REST Framework, token auth) and an Angular 17 single-page app with manual and image-based check-in.

All figures come from the YOLOv5 training logs (`results.csv`) as reported in my internship report, which is not published here (see [Results](#results)).

## Architecture

```mermaid
flowchart LR
    U[Operator] --> A[Angular SPA]
    A -- "REST + token auth" --> D[Django REST API]
    D --> DB[(SQLite)]
    D -- "uploaded image" --> P

    subgraph P[Vision pipeline - image_processor.py]
        direction TB
        Y["YOLOv5s detector<br/>(best.pt)"] --> S["Keep box with the<br/>widest aspect ratio"]
        S --> C[Crop ROI]
        C --> O["EasyOCR<br/>(English model)"]
        O --> R["Sort fragments left→right,<br/>keep alphanumerics, upper-case"]
        R --> B["Pick candidate whose length<br/>is closest to 11 chars"]
    end

    P -- "container ID" --> D
```

The models are loaded once when Django starts (YOLOv5 through `torch.hub`, EasyOCR on GPU if available), not on every request.

## Method

**1. Data (Roboflow).** Rather than annotating from scratch in a 4-week internship, I started from public, pre-annotated datasets on Roboflow Universe:
- ~4,300 container photos with the ID region boxed (various angles, lighting, rust and dirt);
- ~9,500 licence-plate images with one box per character. This set had 87 classes (symbols like `-`, digit pairs like `23`, lower/upper-case duplicates); I remapped and filtered it to the 36 classes actually needed.

Both were resized to 640×640 with "fit within" padding (keeps the plate's true shape) and converted to grayscale (character colour carries no information). Augmentations (rotation ±10°, brightness ±25 %, noise ≤5 %, blur ≤2 px) simulate misaligned cameras, sun/shade and motion blur.

**2. ID-region detector.** YOLOv5s, starting from COCO weights (transfer learning, so a few thousand images are enough), trained on Colab (Tesla T4), `--img 640 --batch 16 --epochs 67`. YOLOv5 was chosen for its ready-made training scripts and fast iteration, which mattered more than state-of-the-art accuracy for a 4-week PoC.

**3. OCR: a pivot.** Generic OCR (Tesseract) handled the stencil fonts poorly, so I first trained a second YOLOv5s to detect each character as an object, with a post-processing step that groups detections closer than 0.04 (normalised x) and keeps the most confident one. It scored well on licence plates but misread container IDs (see results). For the working prototype I switched to **EasyOCR**, which generalised better.

**4. Post-processing in the app** (`src/backend/app_port/image_processor.py`):
1. among the detected boxes, keep the one with the largest width/height ratio (ID strings are long and flat);
2. run EasyOCR on that crop and sort the text fragments by x-coordinate;
3. join them, keep alphanumeric characters, upper-case;
4. keep the candidate whose length is closest to 11, the length of an ISO 6346 ID.

**5. Web app.** Django was chosen so the Python vision code runs in-process with no cross-language bridge. The Angular app lets an operator log in, pick a ship and destination zone, and either select a container manually or upload a photo. Uploaded images are written to a temporary file, processed, then deleted.

## Results

Source: final values of the YOLOv5 `results.csv` of each training run, as reported in tables 4.1 and 4.2 of my internship report (report and Colab runs not included in this repository).

| Model | Data | Precision | Recall | mAP@50 | mAP@50-95 |
|---|---|---|---|---|---|
| ID-region detector (used by the app) | ~4,300 container images | 0.80 | 0.72 | **0.638** | 0.39 |
| Character detector (experiment, not used) | ~9,500 licence-plate images, 36 classes | 0.976 | 0.963 | **0.913** | 0.636 |

Qualitative OCR tests on container-ID crops from the report:

| OCR | Crops tested | Read exactly | Typical errors |
|---|---|---|---|
| Character detector (Model 2) | 4 | 0 | extra/duplicated characters (`0TFLSU4119250` for `DFSU4119250`), nothing detected on a vertical ID |
| EasyOCR (final choice) | 5 | 2 | one wrong digit; fragments in the wrong order on two-line or rotated IDs (`3569020MNBU` for `MNBU3569020`) |

These OCR tests are a handful of examples, not a benchmark: there is **no end-to-end accuracy measured on a labelled set of container images**.

## Lessons learned and limitations

- **Validation metrics are not real-world accuracy.** The character detector looked excellent (mAP@50 0.913) on plates and failed on containers: different fonts (stencil), corrugated and rusty backgrounds, different character proportions. Fine-tuning it on even a small set of annotated container IDs is the obvious next step.
- **The OCR is the weak link.** EasyOCR confuses similar characters (O/0, S/5, B/8) and mis-orders fragments on IDs written on two lines or vertically.
- **No ISO 6346 validation.** The check digit is not verified and the 4-letters + 7-digits format is not enforced; both would catch many OCR errors.
- **The detector is moderate** (mAP@50 0.638): a missed or loose box directly degrades the OCR, since only one box per image is read.
- **Prototype-level web app**: SQLite, `DEBUG=True` by default, the ship/container creation endpoints do not require authentication, the destination zones are a hard-coded list, and there are no automated tests.
- The first start downloads the YOLOv5 code through `torch.hub` and the EasyOCR weights, so it needs internet access once.

## How to run

Requirements: Python 3.12, Node.js 18+, Git. A CUDA GPU is optional (the code falls back to CPU).

**Backend**

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
# For a CUDA build of PyTorch, see https://pytorch.org/get-started/locally/

cd src/backend
export DJANGO_SECRET_KEY="change-me"   # Windows PowerShell: $env:DJANGO_SECRET_KEY="change-me"
python manage.py migrate
python manage.py runserver             # http://127.0.0.1:8000
```

**Frontend**

```bash
cd src/frontend
npm ci
npx ng serve                           # http://localhost:4200
```

Create an account on the sign-up page, log in, add a ship, then try the image mode with the photos in [`assets/sample_images/`](assets/sample_images).

**API**

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/api/signup/` | – | create a user |
| POST | `/api/login/` | – | get a token |
| GET | `/api/navires/` | – | list ships |
| POST | `/api/navires/creer/` | – | create a ship |
| POST | `/api/conteneurs/creer/` | – | create a container |
| GET | `/api/navires/<id>/conteneurs/` | – | containers of a ship |
| GET | `/api/departements/` | – | destination zones |
| POST | `/api/pointages/` | token | manual check-in |
| GET | `/api/pointages/derniers/` | – | 10 latest check-ins |
| POST | `/api/pointage-par-image/` | token | read the ID from a photo, create the container if new, log it |
| POST | `/api/pointage-de-zone-par-image/` | token | read the ID from a photo and move an existing container to a zone |

The UI and the API field names are in French (`navire` = ship, `conteneur` = container, `pointage` = check-in, `departement` = zone).

## Project structure

```
.
├── src/
│   ├── backend/                  # Django project
│   │   ├── port_backend/         # settings, root URLs
│   │   └── app_port/
│   │       ├── image_processor.py   # YOLOv5 + EasyOCR pipeline
│   │       ├── views.py, urls.py    # REST API
│   │       ├── models.py            # Ship, Container, Check-in
│   │       └── ml_model/best.pt     # trained ID-region detector (14 MB)
│   └── frontend/                 # Angular 17 app (login, sign-up, check-in page)
├── assets/sample_images/         # container photos for trying the app
├── notebooks/                    # training commands (Colab notebook to be added)
├── data/                         # empty; dataset description
├── requirements.txt
└── .env.example
```

## Tech stack

Python · PyTorch · YOLOv5 · EasyOCR · OpenCV · Roboflow · Google Colab · Django · Django REST Framework · Angular · TypeScript · SQLite

## License

MIT, see [LICENSE](LICENSE). The sample images come from public sources (Roboflow Universe dataset exports, Pexels) and remain under their original licences.
