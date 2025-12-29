# 🏠 HDB Resale Price Explorer

An interactive dashboard for exploring 35 years of Singapore HDB resale transactions (1990-2025).

![Dashboard Preview](https://img.shields.io/badge/Transactions-967%2C969-blue)
![Python](https://img.shields.io/badge/Python-3.11+-green)
![Dash](https://img.shields.io/badge/Dash-2.14+-orange)

## 🚀 Live Demo

[View Live Dashboard](https://your-app-url.onrender.com) *(Update after deployment)*

## ✨ Features

- 📊 **Interactive Charts** - Powered by Plotly
- 🔍 **Multi-Filter Support** - Town, Flat Type, Year, Price, Lease
- 📈 **5 Analysis Tabs** - Overview, Towns, Trends, Lease Analysis, Deep Dive
- 💰 **Million-Dollar Tracker** - Track the rise of million-dollar HDBs
- 📱 **Responsive Design** - Works on desktop and mobile

## 🛠️ Local Development

```bash
# Clone the repo
git clone https://github.com/yourusername/hdb-resale-explorer.git
cd hdb-resale-explorer

# Install dependencies
pip install -r requirements.txt

# Run locally
python hdb_dashboard.py
```

Open http://127.0.0.1:8050 in your browser.

## 🚀 Deployment

### Option 1: Render (Recommended)

1. Push to GitHub
2. Go to [render.com](https://render.com)
3. Create New → Web Service
4. Connect your GitHub repo
5. Settings:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn hdb_dashboard:server --bind 0.0.0.0:$PORT`
6. Deploy!

### Option 2: Railway

1. Push to GitHub
2. Go to [railway.app](https://railway.app)
3. New Project → Deploy from GitHub
4. It auto-detects the Procfile and deploys

### Option 3: Docker

```bash
# Build
docker build -t hdb-dashboard .

# Run
docker run -p 8050:8050 hdb-dashboard
```

## 📁 Project Structure

```
├── hdb_dashboard.py      # Main Dash application
├── hdb_resale_combined.csv  # Preprocessed data (~150MB)
├── requirements.txt      # Python dependencies
├── Procfile             # Heroku/Render deployment
├── Dockerfile           # Container deployment
└── README.md
```

## 📊 Data Source

- [Data.gov.sg - HDB Resale Flat Prices](https://data.gov.sg/dataset/resale-flat-prices)
- Dataset spans 1990-2025 with 967,969 transactions

## 📝 License

MIT License - Feel free to use and modify!

---
Built with ❤️ using [Plotly Dash](https://dash.plotly.com/)
