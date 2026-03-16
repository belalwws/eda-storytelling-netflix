# 🎬 Netflix Content Strategy — EDA & Storytelling

## 📋 Project Overview

An in-depth exploratory data analysis of Netflix's content library (~8,800 titles), combining data cleaning, statistical analysis, and visual storytelling to uncover strategic patterns in Netflix's content strategy.

**This is not just charts — it's a data-driven narrative.**

## 🎯 Key Questions Answered

1. How has Netflix's content library grown over time?
2. What's the balance between Movies and TV Shows — is it shifting?
3. Which countries produce the most content?
4. What rating categories dominate — who is Netflix's target audience?
5. Are there seasonal patterns in content releases?
6. What genres are growing the fastest?

## 🔧 Tools & Technologies

| Tool | Purpose |
|------|---------|
| **Python** | Core analysis language |
| **pandas** | Data manipulation & cleaning |
| **matplotlib** | Statistical visualizations |
| **seaborn** | Advanced statistical plots |
| **Jupyter Notebook** | Narrative analysis environment |

## 📁 Project Structure

```
├── notebooks/
│   └── netflix_eda.ipynb       ← Full EDA notebook with visualizations
├── data/
│   └── netflix_titles.csv      ← Dataset (8,807 titles)
├── images/                     ← Saved visualizations
├── scripts/
│   ├── generate_dataset.py     ← Dataset generation
│   └── build_notebook.py       ← Notebook builder
├── requirements.txt
└── README.md
```

## 📊 Key Findings

| # | Finding | Business Implication |
|---|---------|---------------------|
| 1 | Movies dominate (~70%), but **TV Shows are gaining share** | Series drive longer engagement & retention |
| 2 | **Mature content (TV-MA)** is #1 rating | Core demographic: adults 18-49 |
| 3 | Content **exploded after 2015** | Original content strategy is working |
| 4 | **US leads**, but international content growing fast | Localization is key to global growth |
| 5 | **Dramas & Comedies** are top genres | Safe bets, but niche genres differentiate |
| 6 | **Single-season shows** dominate TV | Netflix tests before committing to multi-season |
| 7 | **Seasonal release patterns** exist | Strategic timing maximizes viewership |

## 📈 Sample Visualizations

The notebook includes 15+ visualizations including:
- Content distribution (Movies vs TV Shows)
- Missing data analysis heatmap
- Temporal growth analysis (cumulative & YoY)
- Geographic content distribution
- Genre popularity & trends
- Duration analysis
- Cross-dimensional analysis (Country × Rating)

## 🚀 How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Generate the dataset
cd scripts && python generate_dataset.py

# Build the notebook
python build_notebook.py

# Open in Jupyter
cd ../notebooks && jupyter notebook netflix_eda.ipynb
```

## 📝 What This Demonstrates

- **Data Cleaning**: Documented handling of missing values with reasoning
- **EDA Skills**: Systematic exploration from overview to deep-dives
- **Visualization**: Publication-quality charts with proper labeling
- **Storytelling**: Each section tells a story with context → analysis → insight
- **Business Thinking**: Insights tied to real business implications

---

*Built by Belal Ahmed | Data Analyst Portfolio*
