# Multi-Feature Captioning System

## Setup

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
pip install -r ../requirements.txt
python app.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Access
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000
