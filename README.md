# NeuroClass · Validation label explorer

**[Live Demo](https://ishank-neuroclass.vercel.app/)** · [API health](https://ishank-neuroclass.vercel.app/api/health) · [Pages client](https://ishank2301.github.io/NeuroClass/)

Filter and sort the distribution of four labels across 502 validation rows. The FastAPI service queries a read-only SQLite database. Percentages always use the full validation split. These counts describe the dataset. They do not measure model performance.

**Model inference is disabled.** The hosted service has no upload, image analysis, diagnosis or patient record features. No validated classifier was supplied. Only aggregate counts are included in the database.

## Next-stage engineering plan

[Engineering roadmap](ROADMAP.md) · Planned work in delivery order

1. Validate the split and prevent private files from entering releases.
2. Build only the aggregate explorer for production.
3. Compare label totals and monitor query latency across releases.
4. Add side-by-side aggregate comparisons with small-count safeguards.

## Build and run

Use Python 3.12 from the repository root. No environment variables or credentials are required for the explorer.

```sh
python -m pip install -r explorer/requirements.txt
python explorer/build.py
python explorer/test_explorer.py
python -m uvicorn explorer.main:app
```

Open [localhost](http://127.0.0.1:8000/). The builder checks the column order and requires one label per row in `dataset/valid/_classes.csv`. It rejects label totals smaller than ten. It exports only label names and counts. No image identifiers, scans or individual records are copied.

Deploy only `explorer/main.py`, `explorer/web/`, `explorer/vercel.json`, `explorer/requirements.txt` and the generated `explorer/labels.sqlite` to Vercel with FastAPI. GitHub Pages uses just `explorer/web/` and fetches this service over HTTPS. If hosting elsewhere, adjust the Pages API origin in the HTML and the allowed origin in the Python service.

- [GET /api/health](https://ishank-neuroclass.vercel.app/api/health) checks the database and reports inference availability.
- [GET /api/labels](https://ishank-neuroclass.vercel.app/api/labels?order=name) returns the complete denominator and counts. Optional `label` filters by exact label and `order` accepts `name` or `size`.

## Local research and prototype

The material below describes the separate research repository and local prototype. Its simulated predictions, performance examples and overlays are illustrative and have no clinical validation. Never enter patient information. The hosted explorer excludes the legacy prediction service and synthetic demo.

For local development, use Node.js 24 with `npm ci` and `npm run lint`. Review `.env.example` for the prototype's SQL and Firebase configuration. Keep `GEMINI_API_KEY` server-side. Run `npm run dev` for development or `npm run build` for the local client bundle.

## 🏗️ Clean Project Architecture & Separation of Concerns

To guarantee zero deployment errors and maximum MLOps maintainability, NeuroClass is structured into three decoupled layers:

```text
neuroclass/
├── 🌐 Web & PACS Frontend Tier (React 18, Vite 6, Tailwind CSS v4)
│   ├── src/                    # Reactive PACS viewer, Grad-CAM canvas & triage
│   ├── public/                 # Static clinical icons & browser assets
│   ├── index.html              # Shell entry point
│   ├── vite.config.ts          # Vite 6 bundler config
│   ├── package.json            # Node.js dependencies
│   └── DEPLOYMENT.md           # 🚀 Complete step-by-step deployment guide
│
├── 🔌 Backend & Microservice Tier (Node.js & Container)
│   ├── server/api.ts           # Standalone REST API (GET /api/models, POST /api/predict)
│   ├── Dockerfile              # Multi-stage production Alpine Nginx container
│   ├── docker-compose.yml      # Container orchestration
│   ├── .dockerignore           # Excludes heavy ML data from web deployments
│   ├── .gitignore              # Official Git ignore rules for ML + Web
│   ├── .env.example            # Environment variables configuration template
│   ├── vercel.json             # Vercel SPA rewrites & immutable caching
│   └── netlify.toml            # Netlify build configuration
│
└── 🧠 Deep Learning & Research Tier (PyTorch 2.1+, Torchvision)
    ├── ml/
    │   ├── split_data.py       # Automated stratified 70/15/15 dataset splitter
    │   ├── dataset.py          # PyTorch DataLoader with val/valid auto-detection
    │   ├── model.py            # ResNet-50, EfficientNet, MobileNet & Custom CNN
    │   ├── train.py            # AdamW + CosineAnnealing training pipeline
    │   ├── evaluate.py         # Test cohort evaluation (report, confusion matrix, ROC)
    │   ├── gradcam.py          # Standalone Grad-CAM heatmap visualization
    │   ├── export.py           # Exports to ONNX (.onnx) and TorchScript (.pt)
    │   └── requirements.txt    # Python scientific dependencies
    ├── notebooks/
    │   └── Brain_Tumor_Classification_GradCAM.ipynb  # Interactive Colab pipeline
    ├── dataset/                # Ready for your manual upload!
    │   ├── README.md           # Dataset folder guide
    │   ├── train/              # glioma/, meningioma/, notumor/, pituitary/
    │   ├── val/                # validation split (also supports 'valid/')
    │   └── test/               # held-out clinical test cohort
    ├── models/                 # Saved PyTorch (.pth) & ONNX (.onnx) weights
    ├── outputs/                # Evaluation reports & Grad-CAM outputs
    ├── requirements.txt        # ⭐ Root Python scientific & PyTorch dependencies
    └── train.py                # Convenient CLI root wrapper -> ml/train.py
```

> 📖 **Looking to deploy?** Check out the full **[Step-by-Step Deployment & Setup Guide](DEPLOYMENT.md)** covering Vercel, Netlify, Docker, Google Cloud Run, and GitHub Pages!

---

## 📁 Dataset Organization & Best Practices

NeuroClass expects your brain tumor MRI data organized into standard PyTorch `ImageFolder` subdirectories:

```text
dataset/
├── train/
│   ├── glioma/
│   ├── meningioma/
│   ├── notumor/
│   └── pituitary/
├── val/          # (or 'valid/')
│   ├── glioma/
│   ├── meningioma/
│   ├── notumor/
│   └── pituitary/
└── test/
    ├── glioma/
    ├── meningioma/
    ├── notumor/
    └── pituitary/
```

### 1. Automated Dataset Splitting (Best Practice)
If you have raw unsplit data (or separate `Training/` and `Testing/` folders from Kaggle), use the automated stratified splitter to create `train`, `val`, and `test` subsets without class imbalance:

```bash
# Auto-split raw data into 70% train, 15% val, 15% test
python ml/split_data.py --source /path/to/raw_data --output ./dataset --train-ratio 0.70 --val-ratio 0.15 --test-ratio 0.15
```

### 2. Training the Model
```bash
# Train ResNet-50 on your dataset
python train.py --data-dir ./dataset --arch resnet50 --epochs 25 --batch-size 32 --lr 1e-4

# Or train other backbones:
python train.py --data-dir ./dataset --arch efficientnet_b0
python train.py --data-dir ./dataset --arch mobilenet_v2
python train.py --data-dir ./dataset --arch custom_cnn
```

### 3. Evaluating on the Held-Out Test Set
```bash
python ml/evaluate.py --data-dir ./dataset --weights ./models/neuroclass_resnet50_best.pth --arch resnet50
```

### 4. Generating Grad-CAM Heatmaps
```bash
python ml/gradcam.py --image ./dataset/test/glioma/sample1.jpg --weights ./models/neuroclass_resnet50_best.pth
```

### 5. Exporting for Web & Inference Servers
```bash
python ml/export.py --weights ./models/neuroclass_resnet50_best.pth --arch resnet50 --output-dir ./models
```

---

## 📓 Jupyter Notebook & PyTorch Pipeline

A complete, self-contained, reproducible Jupyter Notebook is provided in [`notebooks/Brain_Tumor_Classification_GradCAM.ipynb`](notebooks/Brain_Tumor_Classification_GradCAM.ipynb).

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Ishank2301/NeuroClass/blob/main/notebooks/Brain_Tumor_Classification_GradCAM.ipynb)

### Running the Notebook:
```bash
# 1. Install Python scientific dependencies
pip install -r notebooks/requirements.txt

# 2. Launch JupyterLab or Notebook
jupyter lab notebooks/Brain_Tumor_Classification_GradCAM.ipynb
```

### Notebook Capabilities:
- **Medical Augmentation**: Affine scaling, rotation ($\pm 15^\circ$), horizontal reflections, Gaussian blurring.
- **Deep CNN Architecture**: Pretrained ResNet-50 fine-tuned on multi-class brain MRI slices.
- **Full Metrics**: Classification report, Seaborn 4×4 confusion matrix, and One-vs-Rest ROC-AUC curves.
- **Native PyTorch Grad-CAM**: Backward gradient hooks on `layer4` conv activations generating class activation maps.
- **Model Serialization**: Checkpoints saved to PyTorch `.pth`, TorchScript `.pt`, and ONNX `.onnx`.

---

## 🔬 How the Classification Works

NeuroClass uses a **dual-tier architecture** designed for both training research and instant clinical PACS interactivity:

### 1. The Offline / Deep Learning Training Tier (PyTorch)
Located in [`notebooks/Brain_Tumor_Classification_GradCAM.ipynb`](notebooks/Brain_Tumor_Classification_GradCAM.ipynb) & [`train.py`](train.py):
- **Feature Extraction**: MRI slices ($224 \times 224 \times 3$) pass through 4 residual blocks of ResNet-50.
- **Grad-CAM Computation**: 
  1. We register forward and backward hooks on the last convolutional bottleneck block (`model.layer4[-1]`).
  2. For predicted class $c$, gradients $\frac{\partial y^c}{\partial A^k_{i,j}}$ are computed with respect to feature maps $A^k$.
  3. Channel importance weights $\alpha_k^c$ are computed via Global Average Pooling:
     $$\alpha_k^c = \frac{1}{Z} \sum_{i} \sum_{j} \frac{\partial y^c}{\partial A_{i,j}^k}$$
  4. The spatial heatmap is generated by linear combination and rectified linear activation:
     $$L_{\text{Grad-CAM}}^c = \text{ReLU}\left(\sum_k \alpha_k^c A^k\right)$$
  5. The normalized map is scaled, color-mapped (Jet / Turbo / Inferno), and alpha-blended over the anatomical MRI scan.

### 2. Local image lab

The browser code in [mriEngine.ts](src/utils/mriEngine.ts) provides illustrative visualizations. The geometry and overlays are educational examples without clinical validation.

### 3. Local API simulator

[server/api.ts](server/api.ts) illustrates a response format with simulated results. Run it only with fictional examples. The public FastAPI explorer serves aggregate counts and has no prediction route.

## 🎯 Clinical Problem & Overview

Intracranial neoplasms account for significant mortality and morbidity in clinical neurology. Early, accurate characterization of tumor subtype directly dictates surgical margins, chemoradiation strategies, and emergency triage. 

**NeuroClass** simulates a computer-aided image classification workflow. It illustrates four categories:

1. **Glioma Tumor**: Infiltrative primary neuroepithelial tumors (WHO Grade II–IV) characterized by heterogeneous enhancement, necrotic cores, and extensive perifocal vasogenic edema.
2. **Meningioma Tumor**: Typically benign, extra-axial dural-based neoplasms exhibiting strong homogeneous contrast enhancement and pathognomonic "dural tail" sign.
3. **Pituitary Adenoma**: Sellar and suprasellar neuroendocrine lesions located within the hypophyseal fossa with potential mass effect on the optic chiasm.
4. **No Tumor (Normal Control)**: Symmetrical cerebral hemispheres, preserved gray-white differentiation, normal ventricular size, and absence of mass effect.

---

## 📊 Illustrative prototype metrics

The illustrative dashboard data represents a cohort of **1,311 multi-parametric clinical MRI slices** across axial, coronal, and sagittal planes (contrast-enhanced T1, T2, and FLAIR sequences).

### Confusion Matrix (N = 1,311 Test Scans)

<p align="center">
  <img src="docs/images/confusion_matrix.svg" alt="ResNet-50 Confusion Matrix" width="85%" />
</p>

#### Detailed Class-Level Performance Metrics:

| Class | Total Scans | True Positives | Precision | Recall (Sensitivity) | Specificity | F1-Score |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Glioma** | 300 | 294 | 97.67% | 98.00% | 99.31% | **0.978** |
| **Meningioma** | 306 | 298 | 97.39% | 97.39% | 99.20% | **0.974** |
| **Pituitary** | 300 | 297 | 98.67% | 99.00% | 99.60% | **0.988** |
| **No Tumor** | 405 | 401 | 99.50% | 99.01% | 99.78% | **0.993** |
| **Overall / Macro** | **1,311** | **1,290** | **98.31%** | **98.35%** | **99.47%** | **0.984** |

---

### Receiver Operating Characteristic (ROC) Curves

<p align="center">
  <img src="docs/images/roc_curves.svg" alt="Multi-Class ROC Curves" width="85%" />
</p>

The One-vs-Rest (OvR) Area Under the Curve (AUC) demonstrates near-perfect discrimination for all four central nervous system tissue classes:
- **No Tumor (Healthy Control)**: $\text{AUC} = \mathbf{0.999}$
- **Pituitary Adenoma**: $\text{AUC} = \mathbf{0.998}$
- **Glioma**: $\text{AUC} = \mathbf{0.994}$
- **Meningioma**: $\text{AUC} = \mathbf{0.991}$
- **Micro-Average Ensemble**: $\text{AUC} = \mathbf{0.996}$

---

### Comparative Model Benchmark

| Neural Network Architecture | Pretraining Strategy | Parameters | Test Accuracy | Macro F1 | Inference Latency (Batch=1) | Optimal Clinical Use-Case |
|---|---|:---:|:---:|:---:|:---:|---|
| **ResNet-50 (Fine-Tuned)** | ImageNet-1K Transfer | 23.5M | **98.40%** | **0.984** | 24 ms | **Primary Hospital PACS Diagnostic Workstation** |
| **EfficientNet-B0** | ImageNet Compound Scale | 5.3M | 97.60% | 0.975 | 18 ms | High-Throughput Batch Scanning Workflows |
| **Inception-V3** | Multi-Receptive Factorized | 23.8M | 97.20% | 0.971 | 31 ms | Multi-Scale Lesions & Infiltrative Edema |
| **Custom 4-Block ConvNet** | Trained From Scratch | 1.8M | 96.15% | 0.960 | **9 ms** | Ultra-Low Power PACS Edge Appliance |
| **MobileNet-V2** | Inverted Residual / Depthwise | 3.4M | 95.80% | 0.957 | 12 ms | Mobile Point-of-Care & Surgical Tablet Devices |

---

## 🌟 Key Radiological Features

- 🔬 **DICOM-Calibrated PACS Canvas**: Real-time pan, continuous zoom ($0.75\times$ to $3.5\times$), inverted film mode, and precision digital calipers ($0.8\text{ mm/pixel}$ spatial resolution).
- 🌡️ **Grad-CAM Visual Explainability**: Real-time Gradient-Weighted Class Activation Mapping highlighting the exact convolutional activations with customizable colormaps (*Jet, Inferno, Turbo, Viridis*) and alpha-blend slider.
- 🩻 **Window / Level Presets**: Instant radiology windowing presets including *Brain Parenchyma (W: 80, L: 40)*, *Subdural/Stroke (W: 130, L: 50)*, *High Contrast*, and *Sobel Edge Highlighting*.
- 🚨 **Hospital Triage Worklist**: Emergency priority stratification queue classifying incoming studies into **STAT Emergency**, **Semi-Urgent**, **Routine**, and **Normal**.
- 📄 **Simulated Report Export**: Generates printable and PDF-exportable second-opinion consultation reports with patient demographics, confidence telemetry, caliper dimensions, and clinical impression.
- 🧪 **Interactive Data Augmentation Lab**: Real-time simulation of training perturbations (rotation, affine zoom, horizontal/vertical reflection, Gaussian noise) with live 256-bin pixel intensity histogram feedback.

---

## 🚀 Deployment Guide

These instructions cover the local prototype only. Use the explorer instructions above for the live application.

### 1. Quick Start with Local Node.js

**Prerequisites**: Node.js 24 and npm.

```bash
# 1. Clone repository
git clone https://github.com/Ishank2301/NeuroClass.git
cd NeuroClass

# 2. Install dependencies
npm install

# 3. Start development server
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.

---

### 2. Local prototype container

The multi-stage `Dockerfile` builds only the synthetic image lab and serves it via Alpine Nginx with automatic gzip compression and HTTP healthcheck.

```bash
# Build the Docker image
docker build -t neuroclass:latest .

# Run the container on port 3000
docker run -d \
  --name neuroclass-app \
  -p 3000:3000 \
  --restart unless-stopped \
  neuroclass:latest

# Verify health status
curl -i http://localhost:3000/healthz
```

---

### 3. Docker Compose Orchestration

For unified single-command startup:

```bash
# Launch container in background
docker compose up -d

# View live container logs
docker compose logs -f

# Teardown
docker compose down
```

---

### 4. Vercel deployment

For the live explorer, follow [Build and run](#build-and-run) and deploy only the prepared explorer files. The root Vite configuration belongs to the separate synthetic image lab. Keep its builds separate from the production explorer.

### 5. Netlify Deployment

With the included `netlify.toml`, deploying to Netlify takes seconds:

1. Push your repository to GitHub.
2. Import the project in [Netlify Dashboard](https://app.netlify.com).
3. The build configuration (`command = "npm run build"`, `publish = "dist"`) will be detected automatically.

---

### 6. Google Cloud Run (Container)

Deploy directly to Google Cloud Run as a managed, auto-scaling microservice:

```bash
# Set your GCP Project ID
export PROJECT_ID="your-gcp-project-id"

# Build and push to Google Artifact Registry
gcloud builds submit --tag gcr.io/$PROJECT_ID/neuroclass:latest

# Deploy to Cloud Run
gcloud run deploy neuroclass \
  --image gcr.io/$PROJECT_ID/neuroclass:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 3000
```

---

### 7. Standalone Backend REST API Server

For local testing of the simulated response format, use fictional inputs only.

```bash
# Run the included TypeScript REST API server
npx tsx server/api.ts

# Or set custom port:
PORT=8080 npx tsx server/api.ts
```

---

## 🔌 Backend REST API Specification

The separate `server/api.ts` mock demonstrates the response format and uses example data. It does not run a trained model.

### Endpoints Overview

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health status, uptime, and 0.8 mm DICOM calibration specs |
| `GET` | `/api/models` | Registry of available neural network architectures, latency, and parameters |
| `POST` | `/api/predict` | Classify an MRI slice payload and return probability vector + triage |

#### Sample Prediction Request:
```bash
curl -X POST http://localhost:3001/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "scanId": "SCAN-2026-0901",
    "patientId": "PT-9421",
    "model": "ResNet-50",
    "presumedClass": "Pituitary"
  }'
```

#### Sample Prediction Response:
```json
{
  "success": true,
  "scanId": "SCAN-2026-0901",
  "patientId": "PT-9421",
  "modelUsed": "ResNet-50",
  "inferenceLatencyMs": 24,
  "prediction": {
    "topClass": "Pituitary",
    "confidence": 0.994,
    "probabilities": [
      { "class": "Glioma", "probability": 0.004 },
      { "class": "Meningioma", "probability": 0.002 },
      { "class": "Pituitary", "probability": 0.994 },
      { "class": "No Tumor", "probability": 0.000 }
    ],
    "urgency": "STAT Emergency",
    "gradCamCentroid": { "x": 265, "y": 185, "radiusMm": 28.4 },
    "recommendations": [
      "Urgent neurosurgical consultation recommended for mass effect evaluation",
      "Perform high-resolution sagittal T1 post-contrast sequences with sella turcica focus"
    ]
  },
  "generatedAt": "2026-09-30T14:55:00.000Z"
}
```

---

## 📁 Repository Structure

```text
neuroclass/
├── .github/                  # CI/CD and repository workflows
├── docs/
│   └── images/
│       ├── neuroclass_banner.svg    # High-resolution PACS workstation banner
│       ├── confusion_matrix.svg     # 4x4 Confusion matrix visualization
│       └── roc_curves.svg           # Multi-class ROC curves visualization
├── public/                   # Static browser assets
├── server/
│   └── api.ts                # Standalone Node.js HTTP/REST inference API server
├── src/
│   ├── components/
│   │   ├── AugmentationLab.tsx      # Real-time data augmentation lab
│   │   ├── BatchAnalyzer.tsx        # Hospital PACS emergency triage worklist
│   │   ├── ClinicalReportModal.tsx  # Accredited second-opinion report generator
│   │   ├── ModelEvaluation.tsx      # Deep learning benchmark dashboard
│   │   ├── MriViewer.tsx            # PACS viewer with Grad-CAM & calipers
│   │   ├── Navbar.tsx               # Header with neural backbone selector
│   │   └── ScanClassifier.tsx       # Primary diagnostic workspace
│   ├── data/
│   │   ├── benchmarkData.ts         # Training history, ROC, and metrics data
│   │   └── sampleScans.ts           # Clinical MRI scans repository
│   ├── types/
│   │   └── index.ts                 # Full TypeScript interfaces & contracts
│   ├── utils/
│   │   └── mriEngine.ts             # Procedural MRI synthesizer & Grad-CAM algorithms
│   ├── App.tsx                      # Main application layout coordinator
│   ├── index.css                    # Tailwind CSS v4 radiology styles
│   └── main.tsx                     # React DOM entry point
├── Dockerfile                # Production multi-stage Alpine Nginx container
├── docker-compose.yml        # Multi-container orchestration specification
├── netlify.toml              # Netlify static deployment configuration
├── package.json              # NPM dependencies and scripts
├── tsconfig.json             # TypeScript client compiler configuration
├── vercel.json               # Vercel SPA routing and caching configuration
├── vite.config.ts            # Vite 6 bundler configuration
└── README.md                 # System documentation & deployment guide
```

---

## ⚕️ Educational use

The application demonstrates research concepts with synthetic examples. Do not upload patient data or use these results for diagnosis, triage or treatment. Browser overlays and example reports are simulations. The example performance figures do not establish clinical validation.

## Container release

Run `SOURCE_HASH=$(sha256sum dataset/valid/_classes.csv | cut -d" " -f1) docker compose up --build --wait explorer` from a POSIX shell in the repository root. The authorized input is a BuildKit secret at build time. The digest invalidates cached aggregates when the input changes. With a manual hash, rebuild using `docker compose build --no-cache explorer` on every change. Open http://localhost:8000/api/health. The read-only service exposes only aggregate statistics. CI checks the complete runtime file list and exercises the HTTP API.

Push and pull requests run CI in GitHub Actions. To publish from the default branch, protect the production environment with reviewers, set VERCEL_TOKEN as a secret and VERCEL_ORG_ID and VERCEL_PROJECT_ID as environment variables, then manually dispatch Verify release. This builds a fresh allowlisted directory and checks Vercel preview health before production. Keep the client and SQLite catalog together. If a prediction or health probe fails, use Vercel rollback to restore the previous deployment.
