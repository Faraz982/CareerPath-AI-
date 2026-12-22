# CareerPath AI — Intelligent Career Recommendation System

CareerPath AI is a Streamlit-based web application that analyzes students' education, skills, proficiency levels, and career interests to recommend suitable career paths.

The system uses **Cosine Similarity** to compare student profiles with career profiles derived from the O*NET occupational dataset.

> **Note:** Similarity scores indicate how closely a student's profile matches a career profile. They are not probabilities of career success.

## 1. Project Structure

```text
CareerPath-AI/
│
├── app.py
├── recommendation.py
├── requirements.txt
├── README.md
│
├── .streamlit/
│   └── config.toml
│
└── data/
    └── career_dataset.csv
```

| File | Description |
|---|---|
| `app.py` | Streamlit interface, profile inputs, navigation and results |
| `recommendation.py` | Cosine Similarity recommendation engine |
| `requirements.txt` | Project dependencies |
| `career_dataset.csv` | Career and skill dataset |
| `config.toml` | Streamlit theme configuration |

## 2. Key Features

- Student profile creation.
- Education level selection.
- Career interest selection.
- Skill selection from the available catalogue.
- Individual skill proficiency ratings (1–5).
- Cosine Similarity-based career matching.
- Top 5 career recommendations.
- Similarity score presentation.
- Matching and missing skill analysis.
- Similarity comparison by category.

## 3. Technologies Used

- **Python** — Core programming language.
- **Streamlit** — Web application interface.
- **Pandas** — Dataset processing.
- **Scikit-learn** — Cosine Similarity calculations.
- **O*NET** — Occupational information and career-related data.

## 4. Installation

**Prerequisites:** Python 3.9 or newer.

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CareerPath-AI
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

For macOS/Linux:

```bash
source venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## 5. Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

## 6. How to Use

1. Open the Home page to understand the system.
2. Navigate to the Assessment page.
3. Select your education level.
4. Choose your career interests.
5. Search and select your current skills.
6. Rate each selected skill from 1 (Beginner) to 5 (Expert).
7. Click **Generate Career Recommendations**.
8. Review the Top 5 career matches, similarity scores, matching skills, and skills to develop.
9. Use **Try Again** to update your profile and generate new recommendations.

## 7. Recommendation Methodology

The system uses Cosine Similarity to measure the similarity between student and career profiles.

### Profile Representation

Student and career profiles are represented using corresponding feature vectors, organized into the following categories:

- Essential Skills
- Transferable Skills
- Knowledge
- Software Skills
- Career Interests
- Education

### Weighted Similarity

The category weights used by the recommendation engine are:

| Category | Weight |
|---|---:|
| Essential Skills | 0.15 |
| Transferable Skills | 0.15 |
| Knowledge | 0.20 |
| Software Skills | 0.20 |
| Interests | 0.15 |
| Education | 0.15 |
| **Total** | **1.00** |

The similarity scores from the available categories are combined using their corresponding weights. Categories that cannot be calculated are skipped, and the remaining weights are adjusted accordingly.

### Skill Matching

A skill is considered a match when the student's proficiency reaches at least 60% of the proficiency level required by the corresponding career.

### Final Ranking

The recommendation engine calculates career similarity scores, ranks the available careers, and returns the five highest-scoring recommendations.

## 8. Project Dataset

The application uses a curated career dataset containing **26 career profiles**.

The dataset provides the career-related skill, knowledge, software, interest, and education information used by the recommendation engine.

Recommendations are limited to the careers available in this dataset.

## 9. Demonstration

The following example can be used to demonstrate the application:

**Example Student Profile: AI/ML**

- Education: Some College
- Career Interest: Investigative
- Skills:
  - Python — 4
  - Mathematics — 4
  - Programming — 3
  - Critical Thinking — 4
  - pandas — 4
  - NumPy — 4
  - Scikit-learn — 3
  - TensorFlow — 3
  - SQL — 2
  - Computers and Electronics — 3

Generate recommendations and demonstrate:

1. Top 5 career matches.
2. Similarity scores.
3. Matching skills.
4. Skills to develop.
5. Similarity by category.

Change the student's skills and interests to demonstrate how different profiles can produce different career rankings.

## 10. Limitations

- Recommendations are restricted to the 26 careers included in the dataset.
- Results depend on the quality and completeness of the available career data.
- A similarity score does not guarantee career suitability or professional success.
- Limited student profile information may affect recommendation quality.

**Framework:** Python and Streamlit

**Recommendation Algorithm:** Cosine Similarity
