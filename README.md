# Project Sentinel - Authenticity Analyzer

A modern web application for detecting fake social media accounts using machine learning analysis. Built with Python Flask backend and a sleek, responsive frontend.

## 🚀 Features

- **Real-time Analysis**: Analyze social media profiles for authenticity
- **Beautiful UI**: Modern dark theme with glowing effects and smooth animations
- **Radial Progress Bar**: Visual representation of authenticity scores
- **Detailed Breakdown**: Comprehensive analysis of multiple factors
- **Export Reports**: Download analysis results as text files
- **Responsive Design**: Works perfectly on desktop and mobile devices

## 📁 Project Structure

```
project-sentinel/
├── app.py                 # Flask backend application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── index.html        # Main HTML template
└── static/
    ├── style.css         # Custom CSS styling
    └── script.js         # Frontend JavaScript logic
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation Steps

1. **Clone or download the project**
   ```bash
   cd project-sentinel
   ```

2. **Install Python dependencies**
   ```bash
   python -m pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

## 🎯 How to Use

1. **Enter a Social Media URL**: Paste any social media profile URL (e.g., Twitter, Instagram)
2. **Click "Analyze Account"**: The system will process the profile
3. **View Results**: See the authenticity score and detailed breakdown
4. **Export Report**: Download the analysis as a text file

## 🔧 Technical Details

### Backend (Flask)
- **Framework**: Flask 2.3.3
- **API Endpoint**: `/analyze` (POST)
- **Simulation**: Currently uses mock data with 2-3 second processing delay
- **Response Format**: JSON with authenticity score and analysis breakdown

### Frontend
- **Styling**: Tailwind CSS + Custom CSS
- **Font**: Inter (Google Fonts)
- **Animations**: Smooth transitions and loading effects
- **Progress Bar**: CSS conic-gradient radial progress indicator

### Analysis Factors
- Profile Integrity
- Activity Patterns
- Account Age
- Follower Ratio
- Content Quality
- Engagement Rate

## 🎨 Design Features

- **Dark Theme**: Modern dark background with blue accents
- **Glowing Effects**: Subtle blue glow around the main card
- **Smooth Animations**: Hover effects and loading animations
- **Responsive Layout**: Adapts to different screen sizes
- **Status Indicators**: Color-coded results (Green/Yellow/Red)

## 🔮 Future Enhancements

The current implementation simulates ML analysis. In a production environment, you would integrate:

1. **Real ML Models**: Load trained models for fake account detection
2. **Data Extraction**: APIs to fetch social media profile data
3. **Feature Engineering**: Extract relevant features from profiles
4. **Model Stacking**: Combine multiple ML models for better accuracy
5. **Real-time Processing**: Actual profile analysis instead of simulation

## 📝 API Documentation

### POST /analyze

**Request Body:**
```json
{
  "url": "https://twitter.com/username"
}
```

**Response:**
```json
{
  "success": true,
  "authenticity_score": 85,
  "status": "Authentic",
  "analysis": {
    "Profile Integrity": "OK",
    "Activity Patterns": "Normal",
    "Account Age": "Verified",
    "Follower Ratio": "Balanced",
    "Content Quality": "High",
    "Engagement Rate": "Natural"
  },
  "url": "https://twitter.com/username"
}
```

## 🐛 Troubleshooting

- **Port already in use**: Change the port in `app.py` line 89
- **Dependencies not found**: Run `python -m pip install -r requirements.txt`
- **Page not loading**: Ensure Flask is running and check the console for errors

## 📄 License

This project is for educational and demonstration purposes.

---

**Project Sentinel** - Protecting digital authenticity, one profile at a time. 🔒

