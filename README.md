# Medianova

> **The Operating System for UGC Agencies**  
> A full-stack talent management platform designed for agencies managing TikTok creators in emerging markets.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React 18](https://img.shields.io/badge/react-18.0-blue.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Screenshots](#screenshots)
- [Contributing](#contributing)
- [License](#license)

---

##  Overview

**Medianova** is an agency-first influencer analytics platform built to solve the operational bottleneck faced by content agencies in Tunisia and similar emerging markets. Unlike discovery platforms (HypeAuditor, Upfluence) designed for brands to find influencers, TalentOS helps agencies **manage their existing roster** of 50-200 creators.

### The Problem

Content agencies in Tunisia currently rely on manual data entry:
- ❌ 10+ hours  copying TikTok metrics into Excel
- ❌ No historical performance data (platforms only show recent content)
- ❌ Inability to answer simple questions like "Who's my top beauty creator this month?"
- ❌ 2-3 hours to create pitch decks for brand proposals
- ❌ No automated contract compliance monitoring

### The Solution

Medianova provides:
- ✅ Automated data collection from TikTok (ethical web scraping)
- ✅ Longitudinal performance tracking (own your data forever)
- ✅ AI-powered semantic search (find talent by concept, not keywords)
- ✅ Automated pitch deck generation (PDF export in 3 seconds)
- ✅ Brand collaboration detection (NLP-based compliance monitoring)
- ✅ Real-time video streaming with byte-range support

**Impact**: 97% reduction in reporting time, 123% ROI in year one.

---

## ✨ Features

### Core Functionality

- 📊 **Roster Dashboard**: Aggregate view of all signed creators with real-time metrics
- 🔍 **Semantic Search**: AI-powered talent discovery using sentence transformers (FAISS)
- 📄 **Pitch Deck Generator**: Automated PDF creation with ReportLab
- 🎥 **Video Streaming**: Netflix-style byte-range streaming for instant playback
- 📈 **Performance Analytics**: True engagement rate (ER per view, not per follower)
- 🏷️ **Brand Detection**: NLP-based identification of sponsored content
- 💾 **Data Ownership**: Self-hosted PostgreSQL database (agencies own their data)
- 🌍 **Tunisian Context**: Derja language support, local payment compatibility

### Technical Highlights

- **State Management**: SQLite-based scraper tracker prevents duplicate work
- **Rate Limiting**: Poisson-distributed delays for ethical scraping
- **Authentication**: JWT-based auth with bcrypt password hashing
- **Responsive UI**: Tailwind CSS with mobile-first design
- **API Documentation**: Auto-generated Swagger UI (FastAPI)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│         React 18 + Vite + Tailwind CSS + React Router       │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/JSON
┌────────────────────────▼────────────────────────────────────┐
│                   APPLICATION LAYER                          │
│              FastAPI + SQLAlchemy ORM + Pydantic            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │Influencer│  │  Video   │  │  Search  │  │  Export  │   │
│  │Endpoints │  │Endpoints │  │  Engine  │  │  Engine  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                      DATA LAYER                              │
│  ┌───────────────┐        ┌──────────────────┐             │
│  │  PostgreSQL   │        │  FAISS Vector    │             │
│  │  (Relational) │        │  Index (Search)  │             │
│  └───────────────┘        └──────────────────┘             │
│  ┌────────────────────────────────────────────┐            │
│  │   File System (Videos, Images, PDFs)       │            │
│  └────────────────────────────────────────────┘            │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│            DATA ACQUISITION LAYER (Async)                    │
│          Python Scraper + ObjectTracker (SQLite)            │
│                     ↓                                        │
│              TikTok Public Data                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI 0.104+
- **ORM**: SQLAlchemy 2.0
- **Database**: PostgreSQL 15 (SQLite for dev)
- **Authentication**: JWT (PyJWT) + bcrypt
- **PDF Generation**: ReportLab 4.0
- **Semantic Search**: sentence-transformers, FAISS
- **Web Scraping**: requests, BeautifulSoup4

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite 5
- **Styling**: Tailwind CSS 3
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **State Management**: React Context API

### DevOps
- **Containerization**: Docker + Docker Compose
- **Web Server**: Uvicorn (ASGI)
- **Reverse Proxy**: Nginx (production)

---

## 📦 Installation

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional but recommended)
- PostgreSQL 15 (if not using Docker)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/TalentOS.git
cd TalentOS

# Start services
docker-compose up -d

# Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

#### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your database credentials

# Run database migrations
alembic upgrade head

# Start the API server
uvicorn matchmaker_api:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Access at http://localhost:5173
```

#### Scraper Setup

```bash
# Navigate to scraper directory
cd TT_Content_Scraper

# Add influencer IDs to track
echo "username1\nusername2\nusername3" > user_ids.txt

# Add to tracker
python -m TT_Content_Scraper add user_ids.txt --type user

# Start scraping
python -m TT_Content_Scraper scrape --type user
```

---

## 🚀 Usage

### 1. Register an Account

Navigate to `http://localhost:5173/register` and create an account.

### 2. Add Creators to Your Roster

```bash
# Using the scraper
cd TT_Content_Scraper
python -m TT_Content_Scraper add user_ids.txt --type user
python -m TT_Content_Scraper scrape --type user
```

Or use the API directly:
```bash
curl -X POST http://localhost:8000/api/influencers \
  -H "Content-Type: application/json" \
  -d '{"user": {"id": "123", "uniqueId": "creator_name"}, "stats": {...}}'
```

### 3. View Dashboard

Access the dashboard at `http://localhost:5173/app` to see all your creators.

### 4. Search for Talent

Navigate to "AI Search" and use natural language:
```
"Find creators who post about sustainable fashion and eco-friendly lifestyle"
```

### 5. Generate Pitch Deck

1. Click ❤️ on creator cards to save them
2. Go to "Saved" tab
3. Click "Create Pitch Deck"
4. Fill in brand details
5. Download professional PDF in 3 seconds

### 6. Build Semantic Search Index (Optional)

```bash
# For AI-powered search
cd backend
python app/scripts/build_search_index.py
```

---

## 📁 Project Structure

```
TalentOS/
├── backend/
│   ├── app/
│   │   ├── models.py              # SQLAlchemy models
│   │   ├── db.py                  # Database config
│   │   ├── auth.py                # JWT authentication
│   │   ├── semantic_search.py     # FAISS search engine
│   │   └── scripts/
│   │       ├── build_search_index.py
│   │       └── download_all_avatars.py
│   ├── matchmaker_api.py          # Main FastAPI app
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── InfluencerCard.jsx
│   │   │   ├── InfluencerAvatar.jsx
│   │   │   └── VideoCard.jsx
│   │   ├── pages/
│   │   │   ├── Influencers.jsx
│   │   │   ├── InfluencerDetail.jsx
│   │   │   ├── SemanticSearch.jsx
│   │   │   └── Shortlist.jsx
│   │   ├── api/
│   │   │   └── client.js
│   │   ├── contexts/
│   │   │   └── AuthContext.jsx
│   │   └── App.jsx
│   ├── package.json
│   └── Dockerfile
├── TT_Content_Scraper/
│   ├── src/
│   │   ├── scraper_functions/
│   │   │   └── base_scraper.py
│   │   ├── logger.py
│   │   └── object_tracker_db.py
│   ├── tt_content_scraper.py      # Main scraper class
│   └── requirements.txt
├── data/
│   ├── avatars/
│   ├── content_files/
│   ├── content_metadata/
│   └── user_metadata/
├── docker-compose.yml
├── README.md
└── LICENSE
```

---

## 📚 API Documentation

### Authentication

All protected endpoints require a JWT token in the `Authorization` header:

```bash
Authorization: Bearer <your_jwt_token>
```

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Create new account |
| POST | `/api/auth/login` | Login and receive JWT |
| GET | `/api/influencers` | List all influencers |
| GET | `/api/influencers/{username}` | Get influencer details |
| GET | `/api/videos/{id}/stream` | Stream video with byte-range |
| GET | `/api/search/semantic?q={query}` | Semantic search |
| POST | `/api/export/pitch-deck` | Generate PDF pitch deck |
| POST | `/api/export/csv` | Export data as CSV |

**Full API documentation**: `http://localhost:8000/docs` (Swagger UI)

---

## 📸 Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)
*Aggregate view of all creators with key metrics*

### Semantic Search
![Semantic Search](docs/screenshots/semantic-search.png)
*AI-powered talent discovery using natural language*

### Creator Profile
![Creator Profile](docs/screenshots/creator-profile.png)
*Detailed analytics with video performance tracking*

### Pitch Deck Export
![Pitch Deck](docs/screenshots/pitch-deck.png)
*Automated PDF generation for client proposals*

---

## 🧪 Testing

```bash
# Backend tests (if implemented)
cd backend
pytest

# Frontend tests
cd frontend
npm run test

# E2E tests (if implemented)
npm run test:e2e
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Use ESLint/Prettier for JavaScript
- Write descriptive commit messages
- Add tests for new features
- Update documentation as needed

---

## 🛣️ Roadmap

- [ ] Instagram integration
- [ ] Trending sound prediction (LSTM time-series)
- [ ] Creator burnout detection
- [ ] Tunisian Derja sentiment analysis
- [ ] Visual brand logo detection (YOLO)
- [ ] Multi-tenant architecture
- [ ] Mobile app (React Native)
- [ ] Real-time WebSocket notifications

---



---



---


---

## 🔒 Privacy & Ethics

This platform:
- ✅ Scrapes only PUBLIC data (profiles, public posts)
- ✅ Respects rate limits and implements delays
- ✅ Complies with GDPR and Tunisian INPDP regulations
- ✅ Does not access private messages or personal info
- ✅ Provides opt-out mechanisms for creators

---


</div>