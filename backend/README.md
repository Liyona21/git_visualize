# Commityze Backend

FastAPI backend for Commityze - GitHub Analytics Platform with OAuth authentication and real-time data fetching.

## 📋 Prerequisites

- **Python 3.11+**
- **UV package manager** (recommended) or pip
- **GitHub OAuth App** credentials

## 🚀 Quick Setup with UV

### 1. Install UV

```powershell
# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```bash
# Linux/macOS/WSL
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Install Dependencies

```bash
cd backend

# Create virtual environment and sync dependencies
uv sync

# Or manually install
uv venv
uv pip install -e .
```

### 3. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
```

Required environment variables:
```env
GITHUB_CLIENT_ID=your_github_client_id_here
GITHUB_CLIENT_SECRET=your_github_client_secret_here
GITHUB_REDIRECT_URI=http://localhost:5173/auth/callback

JWT_SECRET_KEY=your-super-secret-jwt-key-change-this
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

API_HOST=0.0.0.0
API_PORT=8000
FRONTEND_URL=http://localhost:5173

GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Setup GitHub OAuth App

1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Click **"New OAuth App"**
3. Fill in the details:
   - **Application name:** `Commityze (Dev)`
   - **Homepage URL:** `http://localhost:5173`
   - **Authorization callback URL:** `http://localhost:5173/auth/callback`
4. Click **"Register application"**
5. Copy the **Client ID** and generate a **Client Secret**
6. Add them to your `.env` file

### 5. Run the Server

```bash
# Using uv (recommended)
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or activate venv first
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
uvicorn main:app --reload

# Or run directly with Python
uv run python main.py
```

The API will be available at:
- **API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 📁 Project Structure

```
backend/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── auth.py              # JWT & GitHub OAuth authentication
│   ├── config.py            # Settings & environment configuration
│   ├── models.py            # Pydantic models & schemas
│   └── github_service.py    # GitHub API integration
├── main.py                  # FastAPI application entry point
├── pyproject.toml           # UV/pip dependencies
├── .env.example             # Environment variables template
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## 🔌 API Endpoints

### Health & Info
- `GET /` - API information
- `GET /health` - Health check

### Authentication
- `POST /auth/github/callback?code={code}` - Exchange OAuth code for JWT
- `GET /auth/me` - Get current user info (requires auth)

### Dashboard & Analytics (All require authentication)
- `GET /api/dashboard` - Complete dashboard data
- `GET /api/commits` - User's commit history
- `GET /api/pull-requests` - User's pull requests
- `GET /api/repositories` - User's repositories
- `GET /api/stats/commits` - Commit statistics
- `GET /api/stats/pull-requests` - PR statistics

### Advanced Analytics
- `GET /api/analytics/all` - Complete analytics data (all 8 categories)
- `GET /api/analytics/time-metrics` - Time-based metrics (PR trends, review times)
- `GET /api/analytics/code-quality` - Code quality metrics (changes, churn, hotspots)
- `GET /api/analytics/collaboration` - Collaboration metrics (team activity, cross-repo)
- `GET /api/analytics/repository-insights` - Repository insights (health, growth)
- `GET /api/analytics/comparative` - Comparative analytics (benchmarks, trends)
- `GET /api/analytics/visualizations` - Advanced visualizations (heatmaps, graphs)

### Exports & Reports
- `POST /api/exports/generate` - Generate CSV/PDF export
- `GET /api/exports/download/{filename}` - Download exported file
- `POST /api/exports/share` - Create shareable link
- `GET /api/exports/shared/{link_id}` - Access shared analytics (no auth required)
- `POST /api/reports/schedule` - Schedule automated email reports

### 🤖 AI Insights (Gemini Integration - New!)
**Generate AI Insights:**
- `POST /api/gemini/dashboard/generate` - Generate dashboard insights with email notification
- `POST /api/gemini/commits/generate` - Generate commits insights with email notification
- `POST /api/gemini/pull-requests/generate` - Generate PRs insights with email notification
- `POST /api/gemini/analytics/generate` - Generate analytics insights with email notification

**Retrieve AI Insights:**
- `GET /api/gemini/dashboard/insights` - Get dashboard insights history (last 10)
- `GET /api/gemini/commits/insights` - Get commits insights history
- `GET /api/gemini/pull-requests/insights` - Get PRs insights history
- `GET /api/gemini/analytics/insights` - Get analytics insights history
- `GET /api/gemini/insights/overview` - Get complete overview of all AI insights

**Features:**
- 🤖 Powered by Google Gemini AI
- 📧 Automatic email notifications with beautiful HTML templates
- 💾 MongoDB storage with FIFO policy (max 10 per user per type)
- 📊 Actionable recommendations and performance analysis
- 🎯 Personalized insights based on your GitHub activity

See [GEMINI_AI_IMPLEMENTATION.md](GEMINI_AI_IMPLEMENTATION.md) for complete documentation.

## 🔐 Authentication Flow

1. Frontend redirects user to GitHub OAuth
2. GitHub redirects back to frontend with code
3. Frontend sends code to `/auth/github/callback`
4. Backend exchanges code for GitHub token
5. Backend creates JWT with GitHub token embedded
6. Frontend stores JWT and uses for authenticated requests

## 🧪 Testing the API

### Using curl:

```bash
# Health check
curl http://localhost:8000/health

# Get dashboard (requires token)
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:8000/api/dashboard

# Get complete analytics
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:8000/api/analytics/all

# Export analytics to CSV
curl -X POST \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"format":"csv","sections":["time_metrics","code_quality"]}' \
  http://localhost:8000/api/exports/generate

# Download exported file
curl -O http://localhost:8000/api/exports/download/analytics_export_20240127_193930.csv
```

### Using the interactive docs:

Visit http://localhost:8000/docs and use the built-in Swagger UI.

## 📤 Exporting Analytics

The backend supports exporting analytics data in CSV and PDF formats:

### 1. Generate an Export

**Endpoint:** `POST /api/exports/generate`

**Request Body:**
```json
{
  "format": "csv",
  "sections": [
    "time_metrics",
    "code_quality",
    "collaboration",
    "repository_insights"
  ]
}
```

**Response:**
```json
{
  "download_url": "/api/exports/download/analytics_export_20240127_193930.csv",
  "expires_at": "2024-01-28T19:39:30.123456",
  "file_size_bytes": 15420,
  "format": "csv"
}
```

### 2. Download the Export

Use the `download_url` from the response:

```bash
curl -O http://localhost:8000/api/exports/download/analytics_export_20240127_193930.csv
```

Or visit the URL in your browser to download directly.

### 3. Export File Location

Exported files are saved to:
- **Directory:** `./exports/` (relative to backend root)
- **Retention:** 24 hours (configurable)
- **Format:** CSV with UTF-8 encoding

### Available Export Sections

- `time_metrics` - PR trends, review times, commit frequency
- `code_quality` - Code changes, churn analysis, file hotspots
- `collaboration` - Team activity, cross-repository collaboration
- `repository_insights` - Repository health, language distribution, growth metrics
- `comparative` - Benchmark comparisons, historical trends
- `visualizations` - Heatmap data, timeline data, network graphs

### Example CSV Export

```csv
Section,Metric,Value,Details
Time Metrics,Total PRs,42,All pull requests in time range
Time Metrics,Avg Review Time,2.5 hours,Average time to first review
Code Quality,Total Commits,156,All commits in time range
Code Quality,Files Changed,89,Unique files modified
...
```

## 🛠️ Development

### Installing dev dependencies:

```bash
uv pip install -e ".[dev]"
```

### Running tests:

```bash
uv run pytest
```

### Code formatting (optional):

```bash
uv pip install black ruff
uv run black .
uv run ruff check .
```

## 📊 Features

✅ **GitHub OAuth 2.0** authentication  
✅ **JWT-based** session management  
✅ **Real-time data** from GitHub API  
✅ **Commit statistics** and analytics  
✅ **Pull request** tracking  
✅ **Repository** information  
✅ **Activity charts** data  
✅ **Type-safe** with Pydantic models  
✅ **CORS** configured for frontend  
✅ **Auto-generated** API documentation  
✅ **Advanced Analytics** - 8 comprehensive categories  
✅ **CSV/PDF Exports** - Download analytics data  
✅ **Shareable Links** - Share analytics without authentication  
✅ **Email Reports** - Schedule automated reports  
✅ **MongoDB Integration** - User preferences and settings  
✅ **GraphQL + REST** - Optimized data fetching

## 🔮 Future Enhancements

- [ ] Enhanced Gemini AI insights with predictive analytics
- [ ] Redis caching for improved performance
- [ ] Real-time WebSocket updates for live data
- [ ] Advanced rate limiting and request throttling
- [ ] Machine learning for code quality predictions
- [ ] Team collaboration features
- [ ] Custom dashboard widgets
- [ ] API versioning support

## 🐛 Troubleshooting

### Module import errors
Make sure you're running from the backend directory and the virtual environment is activated:
```bash
cd backend
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
```

### GitHub API rate limits
GitHub has rate limits. Authenticated requests get 5000/hour. The service limits repository queries to avoid hitting limits.

### CORS errors
Make sure `FRONTEND_URL` in `.env` matches your frontend URL exactly.

## 📝 License

MIT License - feel free to use this project however you'd like!

---

Built with ❤️ using FastAPI, UV, and GitHub API
