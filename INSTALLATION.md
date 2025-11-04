# 🚀 VisionCraft Studio - Installation Guide

## 📋 Prerequisites

- **Python 3.8+** (for backend)
- **Node.js 16+** (for frontend)
- **Google Gemini API Key** ([Get it here](https://makersuite.google.com/app/apikey))

---

## ⚡ Quick Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/visioncraft-studio.git
cd visioncraft-studio
```

---

### 2️⃣ Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your Google API key
# GOOGLE_API_KEY=your_actual_api_key_here
```

---

### 3️⃣ Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Return to root
cd ..
```

---

### 4️⃣ Run the Application

**Terminal 1 - Backend:**
```bash
python backend/app.py
```
Backend runs on: `http://localhost:5000`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```
Frontend runs on: `http://localhost:5173`

---

## 📦 Dependencies Explained

### Backend (Python)
- **google-generativeai** - Google Gemini API for AI caption generation
- **pillow** - Image processing and manipulation
- **flask** - Web framework for REST API
- **flask-cors** - Cross-Origin Resource Sharing support
- **python-dotenv** - Environment variable management

### Frontend (React)
- **React** - UI framework
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Styling
- **Lucide React** - Icon library

---

## 🔑 Getting Your Google Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key
5. Paste it in your `.env` file

---

## ✅ Verify Installation

```bash
# Check Python version
python --version

# Check Node version
node --version

# Check if dependencies installed
pip list | grep google-generativeai
```

---

## 🎯 Project Structure

```
visioncraft-studio/
├── backend/
│   ├── app.py                 # Flask server
│   ├── services/              # AI services
│   │   ├── instagram_caption_gemini.py
│   │   ├── video_caption.py
│   │   ├── surveillance_caption.py
│   │   └── medical_caption.py
│   └── uploads/               # Temporary uploads
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── App.jsx           # Main app
│   │   └── index.css         # Styles
│   └── package.json
├── .env                       # Your API keys (DO NOT COMMIT!)
├── .env.example              # Template for .env
├── requirements.txt          # Python dependencies
└── README.md
```

---

## 🐛 Troubleshooting

### "Module not found: google.generativeai"
```bash
pip install google-generativeai
```

### "Port 5000 already in use"
Change the port in `.env`:
```
PORT=5001
```

### "CORS error"
Make sure both backend and frontend are running on the correct ports.

### "API key not configured"
Check that your `.env` file has:
```
GOOGLE_API_KEY=your_actual_key_here
```

---

## 🎉 You're Ready!

Open `http://localhost:5173` in your browser and start generating captions!
