# ST7071CEM: Intelligent Information Retrieval

**Master's of Data Science and Computational Intelligence - Coventry University**

A comprehensive intelligent information retrieval system consisting of two main components:
1. **CU Publications Search Engine** - Vertical search engine for academic publications
2. **BBC Document Classification System** - Automated news article categorization

## 🚀 Features

### CU Publications Search Engine
- **Web Crawling**: Automated extraction of publications from Coventry University's Pure Portal
- **Intelligent Search**: TF-IDF based search with cosine similarity rankings
- **Multi-factor Ranking**: Title matching, author search, recency boost, and keyword relevance
- **Scheduled Updates**: Weekly automated crawling with backup management
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Modern UI**: React.js frontend with responsive design
- **Real-time Results**: Sub-100ms query response times

### BBC Document Classification System
- **Automated Data Collection**: RSS feed crawling from BBC News
- **Dual Algorithm Classification**: Naive Bayes and Logistic Regression
- **Multi-category Support**: Business, Politics, and Health classification
- **Performance Evaluation**: Comprehensive metrics with confusion matrices
- **Web Interface**: Flask-based real-time classification interface
- **Robustness Testing**: Handles ambiguous and mixed-topic content

## 🛠 System Requirements

- **Python**: 3.8 or higher
- **Node.js**: 16.0 or higher (for React frontend)
- **Chrome Browser**: Required for web crawling
- **Memory**: Minimum 4GB RAM
- **Storage**: At least 1GB free space

## 📦 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/tek-raj-bhatt-250069/ST7071CEM-Intelligent-Information-Retrieval.git
cd irs-assignment
```

### 2. CU Publications Search Engine Setup

#### Backend Setup
```bash
cd cu-publications-search/backend
pip install -r requirements.txt
```

#### Frontend Setup
```bash
cd ../frontend
npm install
npm install -g create-react-app
```

#### Download NLTK Data
```python
import nltk
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('omw-1.4')
```

### 3. BBC Document Classification Setup
```bash
cd ../../bbc_document_classification
pip install flask scikit-learn pandas numpy matplotlib seaborn nltk feedparser beautifulsoup4 requests
```

## 🚀 Usage

### CU Publications Search Engine

#### Start Backend Server
```bash
cd cu-publications-search/backend/app
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Start Frontend Development Server
```bash
cd cu-publications-search/frontend
npm start
```

The search engine will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

#### Manual Crawling
```bash
cd cu-publications-search/backend/app
python crawler.py
```

### BBC Document Classification System

#### Train the Model
```bash
cd bbc_document_classification
python bbc_classifier.py
```

#### Start Web Interface
```bash
python flask_web_app.py
```

The classification interface will be available at: http://localhost:5000

## 📚 API Endpoints

### CU Publications Search Engine

| Endpoint | Method | Description | Parameters |
|----------|---------|-------------|------------|
| `/` | GET | Root endpoint with API information | - |
| `/search` | GET | Search publications | `q`, `page`, `per_page` |
| `/publications` | GET | List all publications | `page`, `per_page`, `year`, `author` |
| `/stats` | GET | Database statistics | - |
| `/crawl` | POST | Trigger manual crawl | `limit` (optional) |
| `/rebuild-index` | POST | Rebuild search index | - |
| `/health` | GET | Health check | - |

### Example API Calls

```bash
# Search for publications
curl "http://localhost:8000/search?q=finance&page=1&per_page=5"

# Get statistics
curl "http://localhost:8000/stats"

# Trigger crawl with limit
curl -X POST "http://localhost:8000/crawl?limit=5"
```

## 📁 Project Structure

```
irs-assignment/
├── cu-publications-search/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── crawler.py          # Web crawler implementation
│   │   │   ├── main.py             # FastAPI application
│   │   │   ├── models.py           # Pydantic data models
│   │   │   ├── preprocessor.py     # Text preprocessing
│   │   │   ├── scheduler.py        # Automated scheduling
│   │   │   ├── search_engine.py    # Search functionality
│   │   │   └── data/
│   │   │       └── publications.json  # Publications database
│   │   └── requirements.txt        # Python dependencies
│   └── frontend/                   # React.js application
├── bbc_document_classification/
│   ├── bbc_classifier.py          # Main classification logic
│   ├── flask_web_app.py           # Flask web interface
│   ├── document_classifier.pkl    # Trained model
│   ├── crawled_documents.csv      # Training dataset
│   ├── templates/
│   │   └── index.html             # HTML template
│   ├── static/                    # CSS and JS files
│   └── images/                    # Logo assets
└── README.md
```

## 🔧 Configuration

### Web Crawler Settings
Edit `crawler.py` to modify:
- Crawling delays (default: 1.5 seconds)
- Headless browser mode
- Maximum publications per crawl

### Search Engine Parameters
Modify `search_engine.py` for:
- TF-IDF parameters (max_features, ngram_range)
- Boosting factors (title: +50%, author: +30%, recency: +10%)
- Document frequency filtering

### Classification Model
Update `bbc_classifier.py` for:
- RSS feed URLs
- Model parameters (alpha for Naive Bayes, max_iter for Logistic Regression)
- Feature extraction settings

## 📊 Performance Metrics

### CU Publications Search Engine
- **Data Coverage**: 51 publications from 7 faculty members
- **Response Time**: <100ms average query time
- **Crawling Rate**: 1.5 seconds between requests
- **Update Frequency**: Weekly automated crawls

### BBC Document Classification
- **Overall Accuracy**: 87.5% (both algorithms)
- **Robustness Score**: 94.4% across diverse test cases
- **Training Data**: 120 documents (40 per category)
- **Categories**: Business, Politics, Health

#### Per-Class Performance
| Category | Precision | Recall | F1-Score |
|----------|-----------|--------|----------|
| Business | 0.73      | 1.00   | 0.84     |
| Health   | 1.00      | 0.88   | 0.93     |
| Politics | 1.00      | 0.75   | 0.86     |

## 🧪 Testing

### Unit Tests
```bash
# Test search engine
cd cu-publications-search/backend/app
python -m pytest tests/

# Test classification system  
cd bbc_document_classification
python -m pytest test_classifier.py
```

### Manual Testing
1. **Search Engine**: Try various queries like "finance", "economics", author names
2. **Classification**: Test with sample texts from each category
3. **Edge Cases**: Test with empty queries, very long texts, ambiguous content

## 🚨 Troubleshooting

### Common Issues

#### CU Publications Search Engine
- **Chrome Driver Error**: Update Chrome and reinstall webdriver-manager
- **CORS Issues**: Ensure backend allows frontend origin in CORS middleware
- **Slow Crawling**: Check internet connection and university portal accessibility

#### BBC Document Classification
- **Model Not Found**: Ensure `document_classifier.pkl` exists, run training script
- **RSS Feed Issues**: Check BBC feed URLs are still active
- **Memory Errors**: Reduce feature limit in TF-IDF vectorizer

#### General Issues
- **Port Conflicts**: Change ports in configuration files if 3000, 5000, or 8000 are occupied
- **Dependencies**: Use virtual environments to avoid package conflicts

### Debug Mode
Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`  
5. Submit a Pull Request

### Code Style
- Follow PEP 8 for Python code
- Use ESLint configuration for JavaScript/React
- Add docstrings to all functions
- Include unit tests for new features

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Tek Raj Bhatt** - Student ID: 250069, Coventry ID: 16544288
- **Course**: ST7071CEM - Intelligent Information Retrieval
- **Institution**: Coventry University - Master's in Data Science and AI

## 🙏 Acknowledgments

- **Supervisor**: Siddhartha Neupane
- **Institution**: Coventry University
- **Data Sources**: 
  - Coventry University Pure Portal
  - BBC News RSS Feeds
- **Technologies**: FastAPI, React.js, scikit-learn, NLTK, Selenium

## 🔗 Links

- **GitHub Repository**: [ST7071CEM-Intelligent-Information-Retrieval](https://github.com/tek-raj-bhatt-250069/ST7071CEM-Intelligent-Information-Retrieval)
- **YouTube Demo**: [Project Demonstration](https://www.youtube.com/@techbhatt893)

**Note**: This project is for academic purposes as part of the Master's in Data Science and AI program at Coventry University. All web crawling activities follow ethical guidelines and respect robots.txt policies.
