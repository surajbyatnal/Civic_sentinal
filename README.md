# Civic Sentinel

Civic Sentinel is an AI-assisted smart-city complaint system for reporting and
managing potholes and garbage piles. Citizens submit a photo and live GPS
location; the backend analyzes the image, calculates severity, stores the
complaint, and provides it to municipal administrators for tracking.

## Features

- Citizen image capture with webcam or file upload
- Live GPS location and reverse-geocoded address
- YOLO-based pothole and garbage detection
- Demo detection fallback when trained weights are unavailable
- Automatic Low, Medium, or High severity assignment
- AI-recommended measures for potholes, garbage, and unclear images
- Citizen complaint tracking by phone number
- Municipal admin dashboard with statistics and filters
- Complaint status, department, and remark management
- SQLite storage and uploaded-image serving

## Project Structure

```text
CIVICSENTINAL/
|-- Frontend/
|   |-- citizen-index.html    Citizen report and tracking interface
|   |-- admin-index.html      Municipal administrator dashboard
|   |-- api.js                API base URL and API key configuration
|   `-- style.css             Shared frontend styles
|-- backend/
|   |-- app.py                Flask API and application entry point
|   |-- database_model.py     SQLAlchemy database models
|   |-- detection_model.py    YOLOv11 inference and demo fallback
|   |-- civic_sentinel.db     SQLite database
|   |-- requirements.txt      Python dependencies
|   `-- uploads/              Complaint images
|-- datasets/
|   |-- data.yaml             YOLO dataset configuration
|   |-- train_yolov11.py      Model training script
|   |-- images/               Training, validation, and test images
|   |-- labels/               YOLO annotations
|   `-- runs/detect/          Training runs and model checkpoints
|-- yolo11n.pt                Downloaded YOLOv11 base model
`-- README.md
```

## Technology Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-CORS
- **Database:** SQLite
- **AI:** Ultralytics YOLOv11, OpenCV, NumPy
- **Map/address data:** Leaflet, OpenStreetMap Nominatim, and Photon fallback

## Requirements

- Windows 10 or 11
- Python 3.10 or newer
- A modern browser with camera and geolocation support
- Internet access for Leaflet/OpenStreetMap resources and address lookup
- Optional: a CUDA-enabled GPU for faster YOLO training and inference

## Installation

Open PowerShell in the project root.

### 1. Create a virtual environment

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Python 3.15 or the newest supported environment, the requirements file
recommends setting the following before installing PyYAML:

```powershell
$env:PYYAML_FORCE_LIBYAML="0"
```

## Running the Application

### Start the backend

From `backend/` with the virtual environment active:

```powershell
python app.py
```

The API will run at `http://localhost:5000`.

Starting the backend for the first time:

1. Creates `backend/civic_sentinel.db` if it does not exist.
2. Creates the complaints and admin database tables.
3. Creates the demo admin account.

### Open the frontend

Flask serves both dashboards from the same host:

- Citizen portal: `http://localhost:5000/`
- Admin dashboard: `http://localhost:5000/admin`

For camera access, use `localhost` or an HTTPS origin. Browser camera access is
normally unavailable on a plain remote HTTP address.

## Admin Credentials

The application no longer has hardcoded admin credentials. Before starting it,
set both environment variables:

```powershell
$env:CIVIC_SENTINEL_ADMIN_USERNAME="your-admin-username"
$env:CIVIC_SENTINEL_ADMIN_PASSWORD="your-long-random-password"
python app.py
```

The application refuses to start when either variable is missing. On startup,
the configured account is created or its password is updated. Use a unique,
long password and keep it out of source control.

For a public deployment, replace this demo login with proper authentication,
session management, and authorization.

## API Key

All `/api/*` requests require the `X-API-Key` header. Set
`CIVIC_SENTINEL_API_KEY` in the deployment environment. Flask injects that
value into `/api.js`, so the frontend automatically uses the same key without
editing source files.

To set a custom backend key in PowerShell:

```powershell
$env:CIVIC_SENTINEL_API_KEY="your-long-random-key"
python app.py
```

The local fallback remains `civic-sentinel-local-key` only when the backend
environment variable is not set.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/geocode?lat=<latitude>&lng=<longitude>` | Reverse-geocode a location |
| `POST` | `/api/analyze` | Analyze an image without saving or creating a complaint |
| `POST` | `/api/complaints` | Submit a complaint with an image and citizen/location data |
| `GET` | `/api/complaints` | List complaints; optional `phone`, `status`, `issue_type`, and `severity` filters |
| `GET` | `/api/complaints/<id>` | Get one complaint |
| `PATCH` | `/api/complaints/<id>` | Update status, department, or admin remarks |
| `GET` | `/api/stats` | Return dashboard statistics and active AI mode |
| `POST` | `/api/admin/login` | Validate demo admin credentials |
| `GET` | `/uploads/<filename>` | Serve an uploaded complaint image |

## Complaint Submission

A complaint submission uses `multipart/form-data` and requires:

```text
image
citizen_name
citizen_phone
latitude
longitude
```

Optional fields are `citizen_email`, `citizen_note`, and `address`.

Supported image formats are PNG, JPG, JPEG, and WebP. The maximum request size
is 10 MB.

Valid workflow statuses are:

- `Pending`
- `In Progress`
- `Resolved`
- `Rejected`

Supported detected issue types are `pothole`, `garbage`, and `none`.

## AI Detection Modes

The backend uses a trained YOLOv11 model when a checkpoint is available at:

```text
weights/best.pt
```

Relative to the project root, this is:

```text
CIVICSENTINAL\weights\best.pt
```

If that file is missing or cannot be loaded, the system automatically uses
demo mode. Demo mode uses OpenCV image heuristics so the complete application
can be demonstrated without GPU hardware or trained weights.

The API exposes the active mode as `mode: "real"` or `mode: "demo"` in analysis
responses and `ai_mode` in dashboard statistics.

The detection response also contains `recommended_measures`, generated locally
from the detected issue type and severity. This feature does not require an
external AI API key.

## Exact Location and Address Lookup

The citizen page requests high-accuracy browser GPS and falls back to standard
location accuracy when high-accuracy GPS is unavailable. It then sends the
coordinates to the backend for reverse geocoding.

The backend first uses OpenStreetMap Nominatim and falls back to Photon if the
first address provider is unavailable. Both providers are accessed without a
third-party API key. Coordinates remain saved even if address lookup fails.

## Training YOLOv11

The included dataset is configured in `datasets/data.yaml` for two classes:

- `pothole`
- `garbage`

Train from the project root:

```powershell
cd datasets
python train_yolov11.py --epochs 100 --imgsz 640 --batch 16 --device cpu
```

Useful device options:

- `--device cpu`
- `--device 0` for a CUDA GPU device
- `--device auto` for automatic GPU/CPU selection

Training outputs are written below `datasets/runs/detect/`. After successful
training, copy the generated checkpoint to the location used by the backend:

```powershell
cd ..
New-Item -ItemType Directory -Force weights
Copy-Item datasets\runs\detect\civic_sentinel-3\weights\best.pt weights\best.pt
```

Restart `python app.py` after copying the checkpoint. The backend will then
switch from demo mode to real YOLOv11 inference.

Adjust the source run name if it differs from `civic_sentinel-3`.

## Database

The SQLite database is `backend/civic_sentinel.db`. It is created
automatically with the Flask application. The main `complaints` table stores:

- Citizen identity and optional feedback
- Uploaded image path
- Detected issue type and AI confidence
- Severity and bounding-box area ratio
- GPS coordinates and address
- Complaint status and assigned department
- Admin remarks and timestamps

## Verification Checklist

1. Start the Flask backend and confirm it prints `Backend running at http://localhost:5000`.
2. Open the citizen portal and allow geolocation.
3. Upload or capture a pothole or garbage image.
4. Submit the complaint and confirm it appears in Tracking.
5. Open the admin dashboard and sign in with the configured admin username and password.
6. Confirm complaint statistics, filters, map, and status updates work.

## Security and Production Notes

This repository is suitable for a local demonstration or prototype. Before
public deployment:

- Replace demo credentials and the shared API key with proper authentication.
- Protect admin endpoints with authorization, not just an API key.
- Restrict CORS to trusted frontend origins.
- Add server-side rate limiting and stronger upload validation.
- Use HTTPS and a production WSGI server.
- Move from SQLite to a managed database if multi-user concurrency is required.
