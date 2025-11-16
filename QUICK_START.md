# Contact Center AI - Quick Start Guide

Get up and running with the Contact Center AI platform in minutes!

## Prerequisites

- **Python 3.9+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **Git** - [Download](https://git-scm.com/)

## 🚀 5-Minute Setup

### Step 1: Clone & Setup

```bash
# Clone the repository
git clone <repository-url>
cd Contact-Center-AI-Demo

# Run automated setup (installs everything!)
chmod +x setup.sh
./setup.sh
```

This will:
- ✅ Create Python virtual environment
- ✅ Install Python dependencies
- ✅ Install Node.js dependencies
- ✅ Create configuration files
- ✅ Initialize the database

### Step 2: Start the Services

**Terminal 1 - Backend:**
```bash
./start-backend.sh
```

**Terminal 2 - Frontend:**
```bash
./start-frontend.sh
```

### Step 3: Access the Application

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

---

## 🎯 First Steps

### 1. Generate Demo Data

The platform comes with a demo data generator to help you get started:

```bash
cd backend
python demo_data_generator.py
```

This creates:
- 50 sample customers
- 10 sample agents
- 200 sample interactions
- Realistic transcripts and sentiment data

### 2. Explore the API

Visit http://localhost:8000/docs to interact with the API:

**Try these endpoints:**

```bash
# Get customer context
GET /api/context/customer/cust_0001

# Get AI recommendations
GET /api/context/recommendations/cust_0001

# Route an interaction
POST /api/routing/route

# Assess quality
POST /api/quality/assess/int_00001

# Get analytics
GET /api/analytics/executive-dashboard
```

### 3. Test Core Features

#### **A. Sentiment Analysis**

```python
import requests

# Analyze sentiment
response = requests.post(
    "http://localhost:8000/api/sentiment/analyze",
    json={"text": "I'm frustrated with this service!"}
)
print(response.json())
```

#### **B. Intelligent Routing**

```python
# Route to best agent
response = requests.post(
    "http://localhost:8000/api/routing/route",
    params={"interaction_id": "int_00001"},
    json={
        "customer_emotional_state": "frustrated",
        "required_skills": ["technical_support"],
        "priority": 4,
        "channel": "voice"
    }
)
print(response.json())
```

#### **C. Quality Assessment**

```python
# Score interaction quality
response = requests.post(
    "http://localhost:8000/api/quality/assess/int_00001"
)
print(response.json())
```

#### **D. Churn Prediction**

```python
# Predict customer churn
response = requests.get(
    "http://localhost:8000/api/analytics/churn-prediction/cust_0001"
)
print(response.json())
```

---

## 📱 Frontend Components

### Agent Desktop
- **URL**: http://localhost:3000/agent
- **Features**:
  - Multi-channel interface
  - Real-time customer context
  - AI-powered recommendations
  - Live transcription and sentiment

### Supervisor Dashboard
- **URL**: http://localhost:3000/supervisor
- **Features**:
  - Real-time agent monitoring
  - Queue metrics
  - Performance analytics
  - Coaching recommendations

### Customer Portal
- **URL**: http://localhost:3000/customer
- **Features**:
  - Self-service options
  - AI chat assistant
  - Interaction history

---

## 🐳 Docker Quick Start (Alternative)

Prefer Docker? Use this one-liner:

```bash
./deploy.sh up
```

Access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

Stop:
```bash
./deploy.sh down
```

---

## 🔧 Configuration

### Backend Configuration

Edit `backend/.env`:

```bash
# AI Services (Optional - works without API keys)
OPENAI_API_KEY=your-key-here
ANTHROPIC_API_KEY=your-key-here
AZURE_SPEECH_KEY=your-key-here

# Enable features
ENABLE_VOICE_SERVICE=true
ENABLE_SENTIMENT_ANALYSIS=true
ENABLE_AI_RECOMMENDATIONS=true
```

### Frontend Configuration

Edit `frontend/.env.local`:

```bash
# API Endpoints
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Enable features
NEXT_PUBLIC_ENABLE_VOICE=true
NEXT_PUBLIC_ENABLE_AI_ASSISTANT=true
```

---

## 📊 Understanding the Platform

### Architecture

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   Frontend  │◄────►│   Backend   │◄────►│  Database   │
│  (Next.js)  │      │  (FastAPI)  │      │  (SQLite)   │
└─────────────┘      └─────────────┘      └─────────────┘
                            │
                            ▼
                    ┌─────────────┐
                    │ AI Services │
                    │ - Speech    │
                    │ - Sentiment │
                    │ - Routing   │
                    │ - Analytics │
                    └─────────────┘
```

### Core Services

1. **Speech Service** - Real-time transcription
2. **Sentiment Analysis** - Emotional state detection
3. **Intelligent Routing** - Emotion-aware agent matching
4. **Quality Management** - Automated scoring
5. **Workforce Management** - Scheduling optimization
6. **Analytics Engine** - CLV, churn, forecasting

---

## 🧪 Testing Features

### Test Sentiment Analysis

```bash
curl -X POST http://localhost:8000/api/sentiment/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this service! You guys are amazing!"}'
```

Expected response:
```json
{
  "sentiment_score": 0.85,
  "emotion": "satisfied",
  "confidence": 0.92,
  "escalation_risk": 0.05
}
```

### Test Routing

```bash
curl -X POST http://localhost:8000/api/routing/route?interaction_id=test_001 \
  -H "Content-Type: application/json" \
  -d '{
    "customer_emotional_state": "frustrated",
    "required_skills": ["billing"],
    "priority": 4,
    "channel": "voice"
  }'
```

### Test Quality Scoring

```bash
curl -X POST http://localhost:8000/api/quality/assess/int_00001
```

---

## 📚 Next Steps

1. **Read the API Documentation**: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
2. **Review the Architecture Plan**: [CONTACT_CENTER_AI_PLAN.md](CONTACT_CENTER_AI_PLAN.md)
3. **Deploy to Production**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
4. **Integrate with your CRM**: Check API docs for integration endpoints

---

## 🆘 Troubleshooting

### Backend won't start

```bash
# Check if port 8000 is in use
lsof -i :8000

# Restart the backend
cd backend
source venv/bin/activate
python start.py
```

### Frontend build errors

```bash
# Clear cache and reinstall
cd frontend
rm -rf .next node_modules
npm install
npm run dev
```

### Database errors

```bash
# Recreate database
cd backend
rm contactcenter.db
python -c "from database import create_tables; create_tables()"
```

---

## 💡 Tips & Tricks

1. **Use Mock Services**: The platform works without API keys using mock services
2. **Generate Demo Data**: Run `demo_data_generator.py` for realistic test data
3. **WebSocket Testing**: Use the API docs to test real-time features
4. **Monitoring**: Check http://localhost:8000/health for system status

---

## 📞 Support

- **Documentation**: Check the `/docs` folder
- **API Reference**: http://localhost:8000/docs
- **Issues**: Report on GitHub

---

## 🎉 You're Ready!

The Contact Center AI platform is now running. Explore the features, test the APIs, and integrate with your systems!

**Happy coding! 🚀**
