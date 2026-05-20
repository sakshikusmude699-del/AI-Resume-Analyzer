# ⚡ AI Resume Analyzer & ATS Checker

A full-stack AI-powered resume analysis tool built with **Python + Streamlit** that evaluates your resume against job descriptions using NLP and machine learning techniques.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎯 **ATS Score** | Weighted 5-factor compatibility score (0–100) |
| 📊 **Job Match %** | TF-IDF + Cosine Similarity resume-JD match |
| 🔍 **Skill Gap Detection** | Compare your skills vs job requirements |
| 💡 **Smart Recommendations** | Prioritized, actionable improvement tips |
| 📈 **Visual Analytics** | Interactive Plotly charts and dashboards |
| 📝 **Resume Summary** | Auto-generated professional profile summary |
| 👤 **Contact Extraction** | Name, email, phone, LinkedIn auto-detected |

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 📁 Project Structure

```
AI-Resume-Analyzer/
│
├── app.py                    # Main Streamlit application (UI + routing)
├── requirements.txt          # Python package dependencies
├── README.md                 # This file
├── skills.csv                # Curated skills database (~90+ skills)
│
└── modules/
    ├── __init__.py
    ├── pdf_reader.py         # PDF text extraction & contact parsing
    ├── preprocess.py         # Text cleaning, tokenization, lemmatization
    ├── skill_extractor.py    # Skill matching against skills database
    ├── ats_calculator.py     # Weighted ATS score computation
    ├── matcher.py            # TF-IDF cosine similarity engine
    ├── recommendations.py    # Recommendation generation engine
    └── visualization.py     # Plotly chart builders
```

---

## 🧠 How It Works

### ATS Score Formula

```
ATS Score = (Skill Match × 0.40)
           + (Keyword Density × 0.20)
           + (Experience × 0.20)
           + (Projects × 0.10)
           + (Education × 0.10)
```

| Score Range | Rating |
|---|---|
| 70 – 100 | 🟢 Excellent — ATS-ready |
| 40 – 69 | 🟡 Average — needs improvement |
| 0 – 39 | 🔴 Poor — major gaps detected |

### Processing Pipeline

1. **PDF Extraction** — pdfplumber (primary) → PyPDF2 (fallback)
2. **Text Preprocessing** — lowercase, remove stopwords, lemmatize
3. **Skill Extraction** — regex whole-word matching against skills.csv
4. **Similarity** — TF-IDF vectorization + cosine similarity
5. **ATS Scoring** — weighted formula across 5 dimensions
6. **Recommendations** — priority-sorted actionable suggestions

---

## 🌐 Deploying to Streamlit Community Cloud

1. Push your project to a **public GitHub repository**

2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub

3. Click **"New app"**

4. Configure:
   - **Repository**: `yourusername/AI-Resume-Analyzer`
   - **Branch**: `main`
   - **Main file path**: `app.py`

5. Click **"Deploy"** — your app will be live in ~2 minutes!

> **Note:** The `requirements.txt` is automatically picked up. NLTK data downloads automatically on first run.

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | Web framework & UI |
| `pandas` | Data processing |
| `numpy` | Numerical operations |
| `scikit-learn` | TF-IDF & cosine similarity |
| `nltk` | Text preprocessing & stopwords |
| `pdfplumber` | PDF text extraction (primary) |
| `PyPDF2` | PDF extraction fallback |
| `plotly` | Interactive visualizations |

---

## 🔧 Customizing Skills Database

Edit `skills.csv` to add domain-specific skills:

```csv
skill,category
YourSkill,YourCategory
GraphQL,Backend
Figma,Design
```

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first.

---

## 📄 License

MIT License — feel free to use and modify.

---

**Built with ❤️ using Python & Streamlit**
