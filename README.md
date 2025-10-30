# 🚀 Commityze - GitHub Analytics & Insights Platform

**Commityze** is a modern, beautifully designed GitHub analytics platform that helps developers track their coding activity, visualize progress, and receive AI-powered insights about their work. Built with React, TypeScript, FastAPI, and MongoDB.

---

## ✨ Features

### 📊 **Analytics Dashboard**
- Real-time GitHub activity tracking
- Beautiful charts and visualizations
- Commit statistics and trends
- Pull request analytics
- Repository insights
- Code change metrics

### 🤖 **AI-Powered Insights**
- Smart suggestions for code improvements
- Achievement tracking
- Performance recommendations
- Productivity insights

### 📧 **Email Notifications**
- **Weekly Summaries**: Get a weekly digest of your GitHub activity
- **AI Insights**: Receive AI-generated code suggestions
- **PR Updates**: Stay informed about pull request activity
- **Commit Milestones**: Celebrate your achievements (100, 500, 1000+ commits)

### 🔐 **GitHub OAuth Integration**
- Secure authentication via GitHub
- Access to repository data
- User profile management

### ⚙️ **User Settings**
- Profile customization
- Email verification
- Notification preferences
- Email testing (development mode)

---

## 🛠️ Tech Stack

### **Frontend**
- **React 19** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling with custom theme
- **Vite** - Build tool
- **React Router DOM** - Routing
- **Recharts** - Data visualization
- **Lucide React** - Icon system

### **Backend**
- **FastAPI** - Python async web framework
- **MongoDB (Motor)** - NoSQL database
- **PyJWT** - JWT authentication
- **aiosmtplib** - Async email service
- **Jinja2** - Email templates
- **httpx** - Async HTTP client

### **Infrastructure**
- **GitHub OAuth** - Authentication
- **SMTP** - Email delivery
- **JWT** - Session management

---

## 📁 Project Structure

```
Commityze/
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── pages/             # Route pages
│   │   │   ├── Login.tsx          # GitHub OAuth login
│   │   │   ├── AuthCallback.tsx   # OAuth callback handler
│   │   │   ├── Dashboard.tsx      # Main dashboard
│   │   │   ├── Analytics.tsx      # Analytics page
│   │   │   ├── Insights.tsx       # AI insights
│   │   │   ├── Settings.tsx       # User settings
│   │   │   └── ConfirmEmail.tsx   # Email confirmation
│   │   ├── components/        # Reusable components
│   │   │   ├── Sidebar.tsx        # Navigation sidebar
│   │   │   ├── Header.tsx         # Top header
│   │   │   ├── DashboardLayout.tsx
│   │   │   ├── StatCard.tsx       # Stat cards
│   │   │   ├── ActivityChart.tsx  # Activity charts
│   │   │   └── ...
│   │   ├── contexts/          # React contexts
│   │   │   └── AuthContext.tsx    # Auth state management
│   │   ├── services/          # API services
│   │   │   └── api.ts             # API client
│   │   └── types/             # TypeScript types
│   │       └── index.ts
│   └── ...
├── backend/                   # FastAPI backend
│   ├── main.py                # Main FastAPI application
│   ├── app/
│   │   ├── auth.py            # JWT & GitHub OAuth
│   │   ├── models.py          # Pydantic models
│   │   ├── database.py        # MongoDB connection
│   │   ├── config.py          # Settings management
│   │   ├── user_service.py    # User CRUD operations
│   │   └── email_service.py   # Email notifications
│   └── requirements.txt       # Python dependencies
└── README.md                  # This file
```

---

## 🚀 Getting Started

### **Prerequisites**

- **Node.js** 18+ and npm
- **Python** 3.11+
- **MongoDB** instance (local or cloud)
- **GitHub OAuth App** credentials
- **SMTP credentials** (Gmail, SendGrid, etc.)

---

### **1. Clone the Repository**

```bash
git clone https://github.com/yourusername/commityze.git
cd commityze
```

---

### **2. Backend Setup**

#### **Install Python Dependencies**

```bash
cd backend
pip install -r requirements.txt
```

#### **Create `.env` File**

Create a `.env` file in the `backend/` directory:

```env
# GitHub OAuth Configuration
GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_client_secret
GITHUB_REDIRECT_URI=http://localhost:5173/auth/callback

# JWT Secret (generate a secure random string)
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
FRONTEND_URL=http://localhost:5173

# MongoDB Configuration
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DB_NAME=commityze

# SMTP Configuration (Gmail example)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
SMTP_FROM_NAME=Commityze

# Gemini API (optional, for future AI features)
GEMINI_API_KEY=your_gemini_api_key_here
```

#### **Run the Backend**

```bash
cd backend
python main.py
```

The API will be available at `http://localhost:8000`

---

### **3. Frontend Setup**

#### **Install Node Dependencies**

```bash
cd frontend
npm install
```

#### **Create `.env` File**

Create a `.env` file in the `frontend/` directory:

```env
VITE_API_URL=http://localhost:8000
VITE_GITHUB_CLIENT_ID=your_github_client_id
VITE_GITHUB_REDIRECT_URI=http://localhost:5173/auth/callback
```

#### **Run the Frontend**

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

---

## 🔑 GitHub OAuth Setup

1. Go to **GitHub Settings** → **Developer settings** → **OAuth Apps**
2. Click **New OAuth App**
3. Fill in the details:
   - **Application name**: Commityze
   - **Homepage URL**: `http://localhost:5173`
   - **Authorization callback URL**: `http://localhost:5173/auth/callback`
4. Click **Register application**
5. Copy the **Client ID** and **Client Secret**
6. Add them to both frontend and backend `.env` files

---

## 📧 Email Configuration (Gmail Example)

### **Step 1: Enable 2-Factor Authentication**
1. Go to your Google Account settings
2. Navigate to **Security**
3. Enable **2-Step Verification**

### **Step 2: Generate App Password**
1. Go to **Security** → **2-Step Verification**
2. Scroll to **App passwords**
3. Create a new app password for "Mail"
4. Copy the generated password

### **Step 3: Update `.env`**
```env
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-16-character-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

---

## 🗄️ MongoDB Setup

### **Option 1: MongoDB Atlas (Cloud)**

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a free cluster
3. Create a database user
4. Whitelist your IP address (or use `0.0.0.0/0` for development)
5. Get your connection string:
   ```
   mongodb+srv://username:password@cluster.mongodb.net/
   ```
6. Add it to your backend `.env` file

### **Option 2: Local MongoDB**

1. Install MongoDB locally
2. Start MongoDB service
3. Use connection string:
   ```
   mongodb://localhost:27017/
   ```

---

## 📚 API Documentation

Once the backend is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

### **Key Endpoints**

#### **Authentication**
- `POST /auth/github/callback?code={code}` - Exchange OAuth code for JWT
- `GET /auth/me` - Get current authenticated user

#### **Dashboard**
- `GET /api/dashboard` - Get complete dashboard data
- `GET /api/commits` - Get user commits
- `GET /api/pull-requests` - Get user PRs
- `GET /api/repositories` - Get user repositories

#### **Statistics**
- `GET /api/stats/commits` - Get commit statistics
- `GET /api/stats/pull-requests` - Get PR statistics

#### **User Profile**
- `PUT /api/user/profile` - Update username/email
- `PUT /api/user/notifications` - Update notification preferences
- `POST /api/user/send-confirmation` - Send email verification
- `GET /api/user/confirm-email?token={token}` - Confirm email

#### **Email Testing** (Development)
- `POST /api/notifications/test-weekly-summary` - Test weekly email
- `POST /api/notifications/test-custom` - Test custom notification

---

## 🎨 Features In Detail

### **Dashboard**
- 📊 Real-time stats cards (commits, PRs, repos, stars)
- 📈 Activity chart showing commit trends
- 🔀 Pull request status distribution
- 💻 Code changes visualization
- 🤖 AI insights preview

### **Analytics Page**
- 📅 Detailed commit history
- 🔍 Advanced filtering options
- 📊 Multiple chart types
- 💡 Trend analysis

### **Insights Page**
- 🤖 AI-powered code suggestions
- 🏆 Achievement tracking
- 📈 Performance metrics
- 🎯 Goal recommendations

### **Settings Page**
- 👤 Profile management
- ✉️ Email verification status
- 🔔 Notification preferences (4 types)
- 📧 Email testing interface

### **Email Notifications**

1. **Weekly Summary** (Every Monday)
   - Total commits
   - Pull requests created
   - Lines of code added
   - Link to dashboard

2. **AI Insights**
   - Code improvement suggestions
   - Performance tips
   - Best practices

3. **PR Updates**
   - When PRs are reviewed
   - When PRs are merged
   - Comment notifications

4. **Commit Milestones**
   - 100, 500, 1000 commits
   - Celebration emails
   - Achievement badges

---

## 🔧 Development

### **Frontend Development**

```bash
cd frontend
npm run dev          # Start dev server
npm run build        # Build for production
npm run preview      # Preview production build
npm run lint         # Run ESLint
```

### **Backend Development**

```bash
cd backend
python main.py       # Start FastAPI server with auto-reload
```

### **Hot Reload**
- Frontend: Vite provides instant HMR
- Backend: Uvicorn auto-reloads on file changes

---

## 🐛 Troubleshooting

### **OAuth 401 Error**

**Problem**: Getting 401 Unauthorized during GitHub login

**Solutions**:
1. Verify `GITHUB_CLIENT_SECRET` is correct in backend `.env`
2. Check that redirect URI matches exactly in GitHub OAuth app settings
3. Ensure backend is running on port 8000
4. Clear browser cache and try again

### **Email Not Sending**

**Problem**: Emails not being delivered

**Solutions**:
1. Verify SMTP credentials are correct
2. For Gmail, ensure you're using an App Password (not your regular password)
3. Check that 2FA is enabled on your Google account
4. Use the email testing feature in Settings to debug
5. Check backend logs for SMTP errors

### **MongoDB Connection Error**

**Problem**: Cannot connect to MongoDB

**Solutions**:
1. Verify MongoDB is running (local) or cluster is active (Atlas)
2. Check connection string format is correct
3. Ensure IP is whitelisted in MongoDB Atlas
4. Verify username/password are correct
5. Check network firewall settings

### **CORS Errors**

**Problem**: CORS errors in browser console

**Solutions**:
1. Ensure backend CORS settings include frontend URL
2. Check `FRONTEND_URL` in backend `.env` is `http://localhost:5173`
3. Restart both frontend and backend servers

---

## 📦 Deployment

### **Frontend (Vercel/Netlify)**

1. Build the frontend:
   ```bash
   cd frontend
   npm run build
   ```

2. Deploy the `dist` folder

3. Set environment variables:
   - `VITE_API_URL` - Your backend API URL
   - `VITE_GITHUB_CLIENT_ID` - GitHub OAuth Client ID
   - `VITE_GITHUB_REDIRECT_URI` - Your production callback URL

### **Backend (Railway/Render/Fly.io)**

1. Deploy the `backend` directory

2. Set environment variables (all from `.env`)

3. Update GitHub OAuth callback URL to production URL

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **GitHub API** for data access
- **Recharts** for beautiful charts
- **Tailwind CSS** for utility-first styling
- **FastAPI** for modern Python backend
- **MongoDB** for flexible data storage

---

## 📧 Support

For support, email support@commityze.com or open an issue on GitHub.

---

## 🔮 Future Features

- [ ] AI code review integration (Google Gemini)
- [ ] Team analytics and collaboration insights
- [ ] Custom dashboard widgets
- [ ] Export reports to PDF
- [ ] Mobile app (React Native)
- [ ] Slack/Discord integration
- [ ] Advanced filtering and search
- [ ] Code quality metrics
- [ ] Security vulnerability scanning

---

## 📸 Screenshots

### Dashboard
![Dashboard](./docs/images/dashboard.png)

### Analytics
![Analytics](./docs/images/analytics.png)

### Settings
![Settings](./docs/images/settings.png)

---

**Made with ❤️ by the Commityze Team**
