# ⚡ Multi-Domain AI CV Analyzer

### Intelligent Resume Analysis & Job Matching Platform

An AI-powered application designed to analyze CVs, extract professional skills, and evaluate their compatibility with job descriptions using lexical and semantic similarity techniques.

---

## 🎯 1. Project Overview

The **Multi-Domain AI CV Analyzer** is an intelligent recruitment-support application that automates the comparison between candidates' CVs and job requirements.

The system extracts skills from both documents, compares their content using two different NLP approaches, classifies skills according to their matching level, and provides personalized recommendations to improve CV quality.

It supports multiple professional domains, including IT, Engineering, Finance, Healthcare, Marketing, and Human Resources.

---

## ❓ 2. Problem Statement

**How can we automatically evaluate the compatibility between a CV and the requirements of a specific job position?**

Traditional recruitment processes often require recruiters to manually review and compare multiple CVs, which can be time-consuming.

Our project addresses this challenge by introducing an automated system based on Natural Language Processing (NLP), skill extraction, and similarity techniques.

---

## 🎯 3. Project Objectives

- Automate CV and Job Description text extraction.
- Identify professional skills using a hybrid extraction approach.
- Recognize synonyms, abbreviations, and different skill variations.
- Compare documents using lexical and semantic similarity.
- Classify skills into Strong, Partial, and Missing categories.
- Evaluate candidate-job compatibility.
- Generate personalized CV improvement recommendations.
- Support single and multiple CV analysis.

---

## 🛠️ 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive web application |
| PyMuPDF | PDF text extraction |
| PyPDF | PDF processing |
| Scikit-learn | TF-IDF and cosine similarity |
| Sentence Transformers | Semantic embeddings |
| Pandas | Data handling |
| Plotly | Interactive charts |
| FPDF2 | PDF report generation |

---

## 🧠 5. System Architecture

The application follows a modular architecture in which each component performs a specific task.

```mermaid
flowchart TD
    A["Job Description"] --> C["Text Extraction"]
    B["Candidate CV"] --> C
    C --> D["Hybrid Skill Extraction"]
    D --> E["Dictionary-Based Extraction"]
    D --> F["Dynamic Skill Extraction"]
    E --> G["Extracted Skills"]
    F --> G
    C --> H["TF-IDF Approach"]
    C --> I["Sentence Transformers Approach"]
    G --> J["Skill Classification"]
    H --> K["Similarity Analysis"]
    I --> K
    J --> L["Matching Results"]
    K --> L
    L --> M["Results Dashboard"]
    M --> N["Improvement Tips"]
    M --> O["PDF Report"]
```

---

## 🔄 6. Project Workflow

The system processes the uploaded documents through the following stages:

1. **Document Input:** Upload a Job Description and one or multiple CVs.
2. **Text Extraction:** Extract readable text from PDF and TXT files.
3. **Skill Extraction:** Identify skills using dictionary-based and dynamic extraction.
4. **Text Representation:** Transform document text into numerical representations.
5. **Similarity Calculation:** Apply TF-IDF and Sentence Transformers approaches.
6. **Skill Classification:** Identify Strong, Partial, and Missing skills.
7. **Results Analysis:** Display matching scores, charts, and extracted information.
8. **Recommendations:** Generate suggestions to improve the candidate's CV.
9. **PDF Export:** Generate a downloadable analysis report.

---

## 🔍 7. Hybrid Skill Extraction

One of the main features of our project is its hybrid skill extraction mechanism.

It combines two complementary methods.

### 7.1 Dictionary-Based Extraction

The system uses a structured multi-domain skills dictionary containing:

- Canonical skill names.
- Synonyms and alternative expressions.
- Abbreviations.
- Different skill variations.
- Professional domains.

Examples:

| Canonical Skill | Recognized Variations |
|---|---|
| Python | python3, py |
| Machine Learning | ML |
| SQL | MySQL, PostgreSQL |
| Deep Learning | DL |

### 7.2 Dynamic Skill Extraction

The system can also identify new skill candidates that are not already included in the predefined dictionary.

It processes candidate skills, checks their context, avoids duplicates, identifies their domain, and stores accepted skills in a local expandable file named `learned_skills.json`.

This mechanism allows the skill collection to grow beyond the predefined dictionary.

---

## ⚖️ 8. Similarity Approaches

The project implements two complementary approaches to compare a CV with a Job Description.

### 8.1 Approach A: TF-IDF + Cosine Similarity

TF-IDF (Term Frequency–Inverse Document Frequency) represents text using numerical weights based on word importance.

The implementation uses:

- English stop-word removal.
- Unigrams and bigrams.
- Sublinear term frequency.
- Cosine Similarity to measure lexical similarity.

This approach focuses mainly on shared words and expressions.

### 8.2 Approach B: Sentence Transformers + Cosine Similarity

This approach uses a pretrained Sentence Transformer model:

**Model: `all-MiniLM-L6-v2`**

The model transforms the complete document texts into dense numerical embeddings.

Cosine Similarity is then used to measure the semantic relationship between the two representations.

The implementation also includes domain-context adjustment when the detected professional domains differ.

### 8.3 Comparison Between the Two Approaches

| TF-IDF | Sentence Transformers |
|---|---|
| Lexical comparison | Semantic comparison |
| Based on word importance | Based on contextual embeddings |
| Focuses on shared terms | Can recognize related meanings |
| Uses sparse representations | Uses dense representations |

Both approaches provide complementary information for evaluating document similarity.

---

## 📊 9. Skill Classification & Match Scoring

After skill extraction and similarity analysis, each job-related skill is classified into one of three categories.

### 🟢 Strong Match

Skills with strong matching evidence.

**Coverage Weight: 1.0**

### 🟡 Partial Match

Skills with partial or related matching evidence.

**Coverage Weight: 0.5**

### 🔴 Missing Skills

Required skills that are not sufficiently matched.

**Coverage Weight: 0**

### 9.1 Skill Coverage Formula

The Skill Coverage Score is calculated using:

`Coverage = (Strong + 0.5 × Partial) / Total Job Skills`

### 9.2 Weighted Overall Match Formula

The application also calculates a weighted reference score:

`Overall Match = (0.45 × Coverage) + (0.35 × Transformer) + (0.20 × TF-IDF)`

The weights are design choices, not measured accuracy.

**Important:** The main dashboard headline displays the Skill Coverage Score, while the PDF report includes the weighted value as the Weighted Reference Index.

---

## 📈 10. Results & Analysis

The application provides an interactive dashboard displaying:

- TF-IDF Similarity Score.
- Sentence Transformers Similarity Score.
- Skill Coverage Score.
- Strong, Partial, and Missing skill counts.
- Extracted skills from both documents.
- Shared lexical terms.
- Skill classification details.
- Personalized CV improvement recommendations.

---

## 💡 11. CV Improvement Recommendations

The application analyzes the classification results and generates suggestions to help candidates improve their CVs.

Examples include:

- Identifying missing professional skills.
- Suggesting skills that need further development.
- Recommending clearer descriptions of projects and experience.
- Highlighting areas where the CV can better reflect job requirements.

---

## 📄 12. PDF Report Generation

The application supports exporting an analysis report in PDF format.

The report includes:

- Matching scores.
- Extracted skills.
- Skill classification results.
- Personalized improvement recommendations.

---

## 📁 13. Project Structure

```text
AI-CV-Analyzer/
│
├── app.py
├── classifier.py
├── extractor.py
├── learned_skills.json
├── requirements.txt
├── similarity.py
├── skills_dict.py
└── ui_components.py
```

### Main Components

| File | Responsibility |
|---|---|
| `app.py` | Main application and workflow orchestration |
| `classifier.py` | Skill matching and classification |
| `extractor.py` | Document text extraction and skill extraction |
| `learned_skills.json` | Locally stored dynamically discovered skills |
| `requirements.txt` | Project dependencies |
| `similarity.py` | TF-IDF and Sentence Transformers calculations |
| `skills_dict.py` | Multi-domain skills dictionary |
| `ui_components.py` | Dashboard, charts, recommendations, and PDF reports |

---

## ⚙️ 14. Installation & Execution

### Step 1: Clone the Repository

```bash
git clone https://github.com/kadriyousra1-spec/ai-cv-analyzer.git
```

### Step 2: Navigate to the Project Folder

```bash
cd ai-cv-analyzer
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
streamlit run app.py
```

---

## 🚀 15. Main Application Features

- Multi-domain skill recognition.
- Hybrid dictionary-based and dynamic skill extraction.
- Two complementary similarity approaches.
- Single and batch CV analysis.
- Interactive visualization dashboard.
- Required and preferred skill distinction.
- Personalized improvement recommendations.
- Downloadable PDF reports.

---

## 🌐 16. Live Application

**Try the application:**

[Multi-Domain AI CV Analyzer](https://ai-cv-analyzer-aqr3zvjyinbo62ter3xelu.streamlit.app/)

---

## 🎓 17. Academic Project

**Institution:** Kasdi Merbah University – Ouargla  
**Department:** Computer Science  
**Specialization:** Artificial Intelligence  
**Academic Year:** 2026–2027

**Project Supervisor:** Leila Amrane

---

## 🙏 Acknowledgment

We would like to express our sincere gratitude to our project supervisor for her guidance and support throughout this academic project.

---

# Thank You!
