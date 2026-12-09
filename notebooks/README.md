# Notebooks

The models were trained on Google Colab (NVIDIA Tesla T4) with the official
[ultralytics/yolov5](https://github.com/ultralytics/yolov5) training script.

The training notebook will be added here. Until then, the commands used were:

```bash
# Model 1 - container ID plate detector (weights shipped in src/backend/app_port/ml_model/best.pt)
python train.py --img 640 --batch 16 --epochs 67 --data Final_Container_Project-7/data.yaml --weights yolov5s.pt

# Model 2 - per-character detector (experiment, not used by the app)
python train.py --img 640 --batch 16 --epochs 200 --data Container-OCR-5/data.yaml --weights yolov5s.pt
```
