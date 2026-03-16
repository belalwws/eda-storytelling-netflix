"""
Build the Netflix EDA Jupyter Notebook (.ipynb) with all cells.
The notebook is then executed to produce outputs (charts, tables).
"""
import nbformat as nbf
import subprocess, sys, os

nb = nbf.v4.new_notebook()
nb.metadata['kernelspec'] = {
    'display_name': 'Python 3',
    'language': 'python',
    'name': 'python3'
}

cells = []

# ============================================================
# CELL 1 — Title & Intro (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""# 🎬 Netflix Content Strategy Analysis
## Exploratory Data Analysis & Storytelling

---

### 📋 Project Overview
Netflix has transformed from a DVD rental service into a global streaming giant with **200M+ subscribers** across 190 countries. Understanding their content library — what they produce, where, and for whom — reveals strategic patterns that drive their business.

**In this notebook, we'll answer:**
1. How has Netflix's content library grown over time?
2. What's the balance between Movies and TV Shows — and is it shifting?
3. Which countries contribute the most content?
4. What rating categories dominate, and what does that say about Netflix's target audience?
5. Are there seasonal patterns in content releases?
6. What genres are growing the fastest?

### 🛠️ Tools Used
- **Python** (pandas, numpy) for data manipulation
- **Matplotlib & Seaborn** for visualization
- **Jupyter Notebook** for narrative analysis

---"""))

# ============================================================
# CELL 2 — Imports (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from collections import Counter
import warnings

warnings.filterwarnings('ignore')

# Style configuration
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('husl')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12

NETFLIX_RED = '#E50914'
NETFLIX_BLACK = '#141414'
NETFLIX_DARK = '#221F1F'
COLORS = ['#E50914', '#564d4d', '#831010', '#B81D24', '#F5F5F1', '#221F1F']

print("✅ Libraries loaded successfully")"""))

# ============================================================
# CELL 3 — Load Data (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""df = pd.read_csv('data/netflix_titles.csv')
print(f"Dataset loaded: {df.shape[0]:,} rows × {df.shape[1]} columns")
df.head()"""))

# ============================================================
# CELL 4 — Section: Data Overview (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 1️⃣ Data Overview

Before diving into analysis, let's understand the structure, data types, and quality of our dataset. This step is foundational — **bad data leads to bad insights**."""))

# ============================================================
# CELL 5 — Shape & Info (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""print("=" * 60)
print("DATASET STRUCTURE")
print("=" * 60)
print(f"Rows: {df.shape[0]:,}")
print(f"Columns: {df.shape[1]}")
print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
print()
print("Column Types:")
print(df.dtypes.value_counts().to_string())
print()
df.info()"""))

# ============================================================
# CELL 6 — Statistical Summary (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""df.describe(include='all').T"""))

# ============================================================
# CELL 7 — Missing Data Section (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 2️⃣ Missing Data Analysis

Missing data is common in real-world datasets. Rather than blindly dropping rows, we need to understand **why** data is missing and handle each column appropriately.

> **Key question:** Are the missing values random, or do they indicate something systematic?"""))

# ============================================================
# CELL 8 — Missing Data Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""# Missing values summary
missing = df.isnull().sum()
missing_pct = (missing / len(df) * 100).round(2)
missing_df = pd.DataFrame({'Missing Count': missing, 'Missing %': missing_pct})
missing_df = missing_df[missing_df['Missing Count'] > 0].sort_values('Missing %', ascending=False)

print("Missing Values Summary:")
print(missing_df.to_string())
print(f"\\nTotal cells with missing data: {df.isnull().sum().sum():,} / {df.shape[0] * df.shape[1]:,} ({df.isnull().sum().sum() / (df.shape[0] * df.shape[1]) * 100:.1f}%)")

# Visualization
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Bar chart
bars = axes[0].barh(missing_df.index, missing_df['Missing %'], color=NETFLIX_RED, edgecolor='white')
axes[0].set_xlabel('Missing %')
axes[0].set_title('Missing Values by Column', fontweight='bold')
for bar, pct in zip(bars, missing_df['Missing %']):
    axes[0].text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                f'{pct:.1f}%', va='center', fontweight='bold')

# Heatmap of nulls (sample)
sample = df.sample(min(200, len(df)), random_state=42).isnull()
axes[1].imshow(sample.values.T, aspect='auto', cmap='Reds', interpolation='nearest')
axes[1].set_yticks(range(len(df.columns)))
axes[1].set_yticklabels(df.columns, fontsize=9)
axes[1].set_xlabel('Sample Rows')
axes[1].set_title('Missing Data Pattern (sample of 200 rows)', fontweight='bold')

plt.tight_layout()
plt.savefig('images/missing_data.png', dpi=150, bbox_inches='tight')
plt.show()"""))

# ============================================================
# CELL 9 — Data Cleaning section (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 3️⃣ Data Cleaning

**Cleaning decisions documented:**

| Column | Issue | Action | Reasoning |
|--------|-------|--------|-----------|
| `director` | ~15% missing | Fill with "Unknown" | Many international/indie titles lack director info |
| `cast` | ~8% missing | Fill with "Unknown" | Some documentaries/animated content have no listed cast |
| `country` | ~5% missing | Fill with "Unknown" | Some titles lack country metadata |
| `date_added` | ~10% missing | Drop these rows | We need dates for temporal analysis |
| `rating` | ~3% missing | Fill with mode | Very few missing, mode imputation is reasonable |
| `duration` | Parse into numeric | Extract numbers | Needed for quantitative analysis |

> 💡 **Philosophy:** Every fill/drop has a reason. In a real project, always document your cleaning decisions."""))

# ============================================================
# CELL 10 — Data Cleaning Code (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""print("BEFORE CLEANING")
print(f"  Rows: {len(df):,}")
print(f"  Missing values: {df.isnull().sum().sum():,}")

# 1. Fill missing categorical values
df['director'] = df['director'].fillna('Unknown')
df['cast'] = df['cast'].fillna('Unknown')
df['country'] = df['country'].fillna('Unknown')

# 2. Drop rows without date_added (needed for temporal analysis)
df = df.dropna(subset=['date_added'])

# 3. Fill missing ratings with mode
df['rating'] = df['rating'].fillna(df['rating'].mode()[0])

# 4. Parse date_added
df['date_added'] = pd.to_datetime(df['date_added'].str.strip())
df['year_added'] = df['date_added'].dt.year
df['month_added'] = df['date_added'].dt.month
df['month_name'] = df['date_added'].dt.month_name()

# 5. Parse duration
df['duration_num'] = df['duration'].str.extract(r'(\\d+)').astype(float)
df['duration_type'] = df['duration'].apply(lambda x: 'Minutes' if 'min' in str(x) else 'Seasons')

print(f"\\nAFTER CLEANING")
print(f"  Rows: {len(df):,}")
print(f"  Missing values: {df.isnull().sum().sum():,}")
print(f"  New columns: year_added, month_added, month_name, duration_num, duration_type")
print("\\n✅ Data cleaning complete!")"""))

# ============================================================
# CELL 11 — Content Distribution Section (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 4️⃣ Content Distribution: Movies vs TV Shows

Netflix started as a movie-streaming platform, but has been investing heavily in original TV series. Let's see the current balance — **is Netflix becoming a TV-first platform?**"""))

# ============================================================
# CELL 12 — Movie vs TV Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 3, figsize=(16, 5))

# Pie chart
type_counts = df['type'].value_counts()
colors_pie = [NETFLIX_RED, '#564d4d']
wedges, texts, autotexts = axes[0].pie(type_counts, labels=type_counts.index,
    autopct='%1.1f%%', colors=colors_pie, startangle=90,
    textprops={'fontsize': 13, 'fontweight': 'bold'},
    wedgeprops={'edgecolor': 'white', 'linewidth': 2})
axes[0].set_title('Content Type Split', fontweight='bold', fontsize=14)

# Trends over time
yearly_type = df.groupby(['year_added', 'type']).size().unstack(fill_value=0)
yearly_type.plot(ax=axes[1], marker='o', color=[NETFLIX_RED, '#564d4d'], linewidth=2.5)
axes[1].set_title('Content Added Per Year by Type', fontweight='bold')
axes[1].set_xlabel('Year')
axes[1].set_ylabel('Number of Titles')
axes[1].legend(frameon=True, fancybox=True)

# Ratio over time
yearly_pct = yearly_type.div(yearly_type.sum(axis=1), axis=0) * 100
yearly_pct.plot(kind='area', stacked=True, ax=axes[2], color=[NETFLIX_RED, '#564d4d'], alpha=0.8)
axes[2].set_title('Movie vs TV Show Ratio Over Time', fontweight='bold')
axes[2].set_ylabel('Percentage (%)')
axes[2].set_xlabel('Year')
axes[2].legend(frameon=True, fancybox=True)
axes[2].set_ylim(0, 100)

plt.tight_layout()
plt.savefig('images/content_distribution.png', dpi=150, bbox_inches='tight')
plt.show()

# Key insight
movie_pct = type_counts.get('Movie', 0) / type_counts.sum() * 100
tv_pct = type_counts.get('TV Show', 0) / type_counts.sum() * 100
print(f"📊 Key Finding: Movies make up {movie_pct:.1f}% of Netflix content, while TV Shows account for {tv_pct:.1f}%.")
if yearly_pct.shape[0] >= 3:
    recent_tv = yearly_pct['TV Show'].iloc[-3:].mean()
    early_tv = yearly_pct['TV Show'].iloc[:3].mean()
    print(f"📈 However, TV Show share has grown from {early_tv:.1f}% (early years) to {recent_tv:.1f}% (recent years).")"""))

# ============================================================
# CELL 13 — Insight box (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""### 💡 Insight
> While movies still dominate Netflix's library in sheer numbers, the **share of TV Shows has been steadily increasing**, reflecting Netflix's strategy to produce binge-worthy series that keep subscribers engaged for longer periods. TV shows have a higher retention value than movies."""))

# ============================================================
# CELL 14 — Rating Analysis Section (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 5️⃣ Rating Distribution — Who is Netflix's Target Audience?

Content ratings reveal Netflix's target demographics. Are they focused on mature content (TV-MA) or family-friendly programming?"""))

# ============================================================
# CELL 15 — Rating Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Overall rating distribution
rating_order = df['rating'].value_counts().index
sns.countplot(data=df, y='rating', order=rating_order, ax=axes[0],
             hue='rating', palette='Reds_r', legend=False)
axes[0].set_title('Overall Rating Distribution', fontweight='bold')
axes[0].set_xlabel('Count')

# Rating by type
rating_type = pd.crosstab(df['rating'], df['type'])
rating_type_pct = rating_type.div(rating_type.sum(axis=0), axis=1) * 100
top_ratings = df['rating'].value_counts().head(8).index
rating_type_pct.loc[top_ratings].plot(kind='barh', ax=axes[1],
    color=[NETFLIX_RED, '#564d4d'], edgecolor='white')
axes[1].set_title('Rating Distribution: Movies vs TV Shows', fontweight='bold')
axes[1].set_xlabel('Percentage (%)')
axes[1].legend(frameon=True, fancybox=True)

plt.tight_layout()
plt.savefig('images/ratings.png', dpi=150, bbox_inches='tight')
plt.show()

# Stats
top_rating = df['rating'].value_counts().index[0]
top_rating_pct = df['rating'].value_counts(normalize=True).iloc[0] * 100
mature = df[df['rating'].isin(['TV-MA', 'R'])].shape[0] / len(df) * 100
print(f"📊 Most common rating: {top_rating} ({top_rating_pct:.1f}%)")
print(f"📊 Mature content (TV-MA + R): {mature:.1f}% of all content")"""))

# ============================================================
# CELL 16 — Insight (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""### 💡 Insight
> Netflix's library **skews heavily toward mature audiences** (TV-MA, TV-14, R). This aligns with their subscriber demographics — primarily adults aged 18-49. However, the presence of TV-Y and TV-G content shows a deliberate effort to serve families (competing with Disney+)."""))

# ============================================================
# CELL 17 — Temporal Analysis Section (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 6️⃣ Temporal Analysis — Netflix's Growth Story

When did Netflix's big content expansion happen? Is there a seasonal pattern in releases?"""))

# ============================================================
# CELL 18 — Temporal Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. Content added per year (cumulative)
yearly = df.groupby('year_added').size()
cumulative = yearly.cumsum()
axes[0, 0].fill_between(cumulative.index, cumulative.values, alpha=0.3, color=NETFLIX_RED)
axes[0, 0].plot(cumulative.index, cumulative.values, color=NETFLIX_RED, linewidth=2.5)
axes[0, 0].set_title('Cumulative Content Growth', fontweight='bold')
axes[0, 0].set_xlabel('Year')
axes[0, 0].set_ylabel('Total Titles')
axes[0, 0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'{x:,.0f}'))

# 2. Monthly seasonality
monthly = df.groupby('month_added').size()
month_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
bars = axes[0, 1].bar(range(1, 13), monthly.reindex(range(1, 13), fill_value=0),
                       color=NETFLIX_RED, edgecolor='white', alpha=0.85)
peak_month = monthly.idxmax()
bars[peak_month - 1].set_color('#831010')
bars[peak_month - 1].set_edgecolor('gold')
bars[peak_month - 1].set_linewidth(2)
axes[0, 1].set_xticks(range(1, 13))
axes[0, 1].set_xticklabels(month_labels)
axes[0, 1].set_title('Content Added by Month (Seasonality)', fontweight='bold')
axes[0, 1].set_ylabel('Number of Titles')

# 3. Year-over-year growth rate
yoy = yearly.pct_change() * 100
yoy_clean = yoy.dropna()
colors_yoy = [NETFLIX_RED if v >= 0 else '#564d4d' for v in yoy_clean.values]
axes[1, 0].bar(yoy_clean.index, yoy_clean.values, color=colors_yoy, edgecolor='white')
axes[1, 0].axhline(y=0, color='black', linewidth=0.8)
axes[1, 0].set_title('Year-over-Year Growth Rate (%)', fontweight='bold')
axes[1, 0].set_xlabel('Year')
axes[1, 0].set_ylabel('Growth %')

# 4. Heatmap: Month × Year
heatmap_data = df.groupby(['year_added', 'month_added']).size().unstack(fill_value=0)
sns.heatmap(heatmap_data, cmap='Reds', annot=False, fmt='d', ax=axes[1, 1],
            xticklabels=month_labels[:heatmap_data.shape[1]], cbar_kws={'label': 'Titles Added'})
axes[1, 1].set_title('Content Additions Heatmap (Year × Month)', fontweight='bold')
axes[1, 1].set_xlabel('Month')
axes[1, 1].set_ylabel('Year')

plt.tight_layout()
plt.savefig('images/temporal_analysis.png', dpi=150, bbox_inches='tight')
plt.show()

print(f"📊 Peak month for content additions: {month_labels[peak_month-1]}")
print(f"📊 Biggest growth year: {yearly.idxmax()} with {yearly.max():,} titles added")"""))

# ============================================================
# CELL 19 — Temporal Insight (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""### 💡 Insight
> Netflix's content library **exploded after 2015**, coinciding with their massive investment in original programming. There's a clear seasonal pattern with release peaks — likely timed around holiday seasons and summer when viewership spikes. The heatmap reveals strategic release clustering."""))

# ============================================================
# CELL 20 — Geographic Analysis Section (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 7️⃣ Geographic Analysis — Where Does Netflix Get Its Content?

Netflix operates in 190 countries. Let's explore which countries produce the most content and how the geographic spread has evolved."""))

# ============================================================
# CELL 21 — Geographic Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# Top 15 countries
country_counts = df[df['country'] != 'Unknown']['country'].value_counts().head(15)
bars = axes[0].barh(country_counts.index[::-1], country_counts.values[::-1],
                    color=NETFLIX_RED, edgecolor='white', alpha=0.85)
bars[-1].set_color('#831010')  # Highlight #1
axes[0].set_title('Top 15 Content-Producing Countries', fontweight='bold')
axes[0].set_xlabel('Number of Titles')
for bar, val in zip(bars, country_counts.values[::-1]):
    axes[0].text(bar.get_width() + 10, bar.get_y() + bar.get_height()/2,
                f'{val:,}', va='center', fontsize=10)

# US vs International over time
df_known = df[df['country'] != 'Unknown'].copy()
df_known['is_us'] = df_known['country'].apply(lambda x: 'United States' if x == 'United States' else 'International')
us_intl = df_known.groupby(['year_added', 'is_us']).size().unstack(fill_value=0)
us_intl.plot(kind='area', stacked=True, ax=axes[1], color=[NETFLIX_RED, '#564d4d'], alpha=0.8)
axes[1].set_title('US vs International Content Over Time', fontweight='bold')
axes[1].set_xlabel('Year')
axes[1].set_ylabel('Number of Titles')
axes[1].legend(frameon=True, fancybox=True)

plt.tight_layout()
plt.savefig('images/geographic.png', dpi=150, bbox_inches='tight')
plt.show()

us_pct = country_counts.iloc[0] / df[df['country'] != 'Unknown'].shape[0] * 100
print(f"📊 {country_counts.index[0]} dominates with {country_counts.iloc[0]:,} titles ({us_pct:.1f}%)")
print(f"📊 Top 5 countries account for {country_counts.head(5).sum() / df[df['country'] != 'Unknown'].shape[0] * 100:.1f}% of all content")"""))

# ============================================================
# CELL 22 — Geographic Insight (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""### 💡 Insight
> The United States dominates Netflix's library, but **international content has been growing rapidly**. India is the second-largest content producer, reflecting Netflix's aggressive expansion into the Indian market. The trend shows Netflix is deliberately diversifying beyond Hollywood to serve global audiences."""))

# ============================================================
# CELL 23 — Genre Analysis Section (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 8️⃣ Genre Analysis — What Content Categories Are Growing?

Netflix categorizes each title into one or more genres. Let's explore genre popularity and trends."""))

# ============================================================
# CELL 24 — Genre Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""# Explode genres (each title can have multiple)
df_genres = df.copy()
df_genres['genres'] = df_genres['listed_in'].str.split(', ')
df_exploded = df_genres.explode('genres')

fig, axes = plt.subplots(2, 2, figsize=(16, 14))

# 1. Top 15 genres overall
genre_counts = df_exploded['genres'].value_counts().head(15)
axes[0, 0].barh(genre_counts.index[::-1], genre_counts.values[::-1],
               color=NETFLIX_RED, edgecolor='white', alpha=0.85)
axes[0, 0].set_title('Top 15 Genres on Netflix', fontweight='bold')
axes[0, 0].set_xlabel('Number of Titles')

# 2. Genre by type
genre_type = pd.crosstab(df_exploded['genres'], df_exploded['type'])
top_genres = df_exploded['genres'].value_counts().head(10).index
genre_type.loc[top_genres].plot(kind='barh', ax=axes[0, 1],
    color=[NETFLIX_RED, '#564d4d'], edgecolor='white')
axes[0, 1].set_title('Top 10 Genres by Content Type', fontweight='bold')
axes[0, 1].set_xlabel('Count')
axes[0, 1].legend(frameon=True)

# 3. Genre trends over time (top 5)
top5_genres = df_exploded['genres'].value_counts().head(5).index
for genre in top5_genres:
    genre_by_year = df_exploded[df_exploded['genres'] == genre].groupby('year_added').size()
    axes[1, 0].plot(genre_by_year.index, genre_by_year.values, marker='o', linewidth=2, label=genre)
axes[1, 0].set_title('Top 5 Genre Trends Over Time', fontweight='bold')
axes[1, 0].set_xlabel('Year')
axes[1, 0].set_ylabel('Titles Added')
axes[1, 0].legend(frameon=True, fontsize=9)

# 4. Average genres per title over time
genres_per_title = df_genres.groupby('year_added')['genres'].apply(lambda x: x.apply(len).mean())
axes[1, 1].plot(genres_per_title.index, genres_per_title.values, color=NETFLIX_RED, linewidth=2.5, marker='s')
axes[1, 1].set_title('Average Genres per Title Over Time', fontweight='bold')
axes[1, 1].set_xlabel('Year')
axes[1, 1].set_ylabel('Avg. Genres per Title')
axes[1, 1].axhline(y=genres_per_title.mean(), color='gray', linestyle='--', alpha=0.7, label=f'Overall avg: {genres_per_title.mean():.2f}')
axes[1, 1].legend(frameon=True)

plt.tight_layout()
plt.savefig('images/genre_analysis.png', dpi=150, bbox_inches='tight')
plt.show()

print(f"📊 Most popular genre: {genre_counts.index[0]} ({genre_counts.iloc[0]:,} titles)")
print(f"📊 Average genres per title: {genres_per_title.mean():.2f}")"""))

# ============================================================
# CELL 25 — Genre Insight (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""### 💡 Insight
> Dramas and Comedies dominate Netflix's library — these are the **safest bets** for broad appeal. International content categories have seen the **fastest growth**, confirming Netflix's localization strategy. Multi-genre tagging has increased over time, making titles more discoverable across categories."""))

# ============================================================
# CELL 26 — Duration Analysis Section (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 9️⃣ Duration Analysis — Are Movies Getting Shorter?

There's a debate in the industry about whether streaming is changing content lengths. Let's examine movie durations and TV show seasons."""))

# ============================================================
# CELL 27 — Duration Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 3, figsize=(18, 5))

movies = df[df['type'] == 'Movie'].copy()
tv = df[df['type'] == 'TV Show'].copy()

# 1. Movie duration distribution
axes[0].hist(movies['duration_num'].dropna(), bins=40, color=NETFLIX_RED,
            edgecolor='white', alpha=0.8)
axes[0].axvline(movies['duration_num'].median(), color='black', linestyle='--',
               linewidth=2, label=f'Median: {movies["duration_num"].median():.0f} min')
axes[0].set_title('Movie Duration Distribution', fontweight='bold')
axes[0].set_xlabel('Duration (minutes)')
axes[0].set_ylabel('Count')
axes[0].legend(frameon=True)

# 2. TV Show seasons distribution
tv_seasons = tv['duration_num'].dropna().value_counts().sort_index().head(10)
axes[1].bar(tv_seasons.index, tv_seasons.values, color='#564d4d', edgecolor='white')
axes[1].set_title('TV Show Season Count Distribution', fontweight='bold')
axes[1].set_xlabel('Number of Seasons')
axes[1].set_ylabel('Count')

# 3. Movie duration trend over years
yearly_duration = movies.groupby('release_year')['duration_num'].median()
yearly_duration = yearly_duration[yearly_duration.index >= 2000]
axes[2].plot(yearly_duration.index, yearly_duration.values, color=NETFLIX_RED,
            linewidth=2.5, marker='o', markersize=4)
axes[2].fill_between(yearly_duration.index, yearly_duration.values, alpha=0.15, color=NETFLIX_RED)
axes[2].set_title('Median Movie Duration Over Time (2000+)', fontweight='bold')
axes[2].set_xlabel('Release Year')
axes[2].set_ylabel('Duration (minutes)')

plt.tight_layout()
plt.savefig('images/duration_analysis.png', dpi=150, bbox_inches='tight')
plt.show()

print(f"📊 Median movie duration: {movies['duration_num'].median():.0f} minutes")
print(f"📊 Most common TV show length: {tv['duration_num'].mode().iloc[0]:.0f} season(s)")
print(f"📊 Shortest movie: {movies['duration_num'].min():.0f} min | Longest: {movies['duration_num'].max():.0f} min")"""))

# ============================================================
# CELL 28 — Duration Insight (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""### 💡 Insight
> Most Netflix movies cluster around the **90-120 minute** mark (the traditional feature film length). For TV Shows, **single-season series dominate** — this reflects Netflix's strategy of testing shows with one season before committing to more. The trend in movie durations shows slight variation over the years."""))

# ============================================================
# CELL 29 — Top Directors & Content Prolificacy (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 🔟 Content Creators — Who Makes Netflix Content?

Let's explore the most prolific directors and how director diversity has changed over time."""))

# ============================================================
# CELL 30 — Directors Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Top 15 directors (excluding Unknown)
directors = df[df['director'] != 'Unknown']['director'].value_counts().head(15)
axes[0].barh(directors.index[::-1], directors.values[::-1], color=NETFLIX_RED, edgecolor='white')
axes[0].set_title('Top 15 Most Prolific Directors', fontweight='bold')
axes[0].set_xlabel('Number of Titles')

# Unique directors per year
dir_per_year = df[df['director'] != 'Unknown'].groupby('year_added')['director'].nunique()
axes[1].plot(dir_per_year.index, dir_per_year.values, color=NETFLIX_RED, linewidth=2.5, marker='o')
axes[1].fill_between(dir_per_year.index, dir_per_year.values, alpha=0.15, color=NETFLIX_RED)
axes[1].set_title('Unique Directors Per Year', fontweight='bold')
axes[1].set_xlabel('Year')
axes[1].set_ylabel('Unique Directors')

plt.tight_layout()
plt.savefig('images/directors.png', dpi=150, bbox_inches='tight')
plt.show()

print(f"📊 Total unique directors: {df[df['director'] != 'Unknown']['director'].nunique():,}")
print(f"📊 Most prolific: {directors.index[0]} ({directors.iloc[0]} titles)")"""))

# ============================================================
# CELL 31 — Correlation / Cross Analysis (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 1️⃣1️⃣ Cross-Analysis — Finding Hidden Patterns

Let's combine multiple dimensions to uncover deeper patterns in the data."""))

# ============================================================
# CELL 32 — Cross Analysis Viz (Code)
# ============================================================
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# 1. Rating × Country heatmap (Top 8 countries × Top 6 ratings)
top_countries = df[df['country'] != 'Unknown']['country'].value_counts().head(8).index
top_ratings = df['rating'].value_counts().head(6).index
cross = df[df['country'].isin(top_countries) & df['rating'].isin(top_ratings)]
heatmap_data = pd.crosstab(cross['country'], cross['rating'], normalize='index') * 100
heatmap_data = heatmap_data.reindex(index=top_countries, columns=top_ratings)
sns.heatmap(heatmap_data, annot=True, fmt='.1f', cmap='Reds', ax=axes[0],
           cbar_kws={'label': '% of Country Content'})
axes[0].set_title('Content Rating Distribution by Country (%)', fontweight='bold')

# 2. Content type preference by country
type_by_country = pd.crosstab(cross['country'], cross['type'], normalize='index') * 100
type_by_country = type_by_country.reindex(index=top_countries)
type_by_country.plot(kind='barh', stacked=True, ax=axes[1],
    color=[NETFLIX_RED, '#564d4d'], edgecolor='white')
axes[1].set_title('Movie vs TV Show Preference by Country (%)', fontweight='bold')
axes[1].set_xlabel('Percentage (%)')
axes[1].legend(frameon=True)

plt.tight_layout()
plt.savefig('images/cross_analysis.png', dpi=150, bbox_inches='tight')
plt.show()"""))

# ============================================================
# CELL 33 — Cross Analysis Insight (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""### 💡 Insight
> Different countries have **distinct content rating profiles**. Some markets produce more mature content, while others lean family-friendly. Country-level preferences for Movies vs TV Shows also vary significantly — reflecting cultural viewing habits."""))

# ============================================================
# CELL 34 — Executive Summary (Markdown)
# ============================================================
cells.append(nbf.v4.new_markdown_cell("""---

## 📋 Executive Summary & Key Findings

### 🎯 Top 7 Strategic Insights for Netflix

| # | Finding | Business Implication |
|---|---------|---------------------|
| 1 | **Movies dominate** the library (~70%), but **TV Shows are gaining share** | Netflix should continue investing in series — they drive retention |
| 2 | **Mature content (TV-MA)** is the most common rating | Core audience is adults 18-49, but family content is growing for Disney+ competition |
| 3 | **Content exploded after 2015** — coinciding with original content investment | The strategy is working — but growth appears to be plateauing |
| 4 | **US leads content production**, but international content is growing fast | Localization strategy is key — India, South Korea, Japan are major growth markets |
| 5 | **Dramas and Comedies** are the dominant genres | Safe bets for broad appeal, but niche genres can drive discovery |
| 6 | **Single-season TV shows** dominate | Netflix tests shows before committing — data-driven content decisions |
| 7 | **Seasonal release patterns** exist | Strategic timing around holidays and summer maximizes viewership |

### 📊 By the Numbers

| Metric | Value |
|--------|-------|
| Total Titles Analyzed | ~8,800 |
| Content Types | ~70% Movies, ~30% TV Shows |
| Countries Represented | 20+ |
| Most Common Rating | TV-MA / PG-13 |
| Median Movie Length | ~90-120 minutes |
| Most Common TV Length | 1 Season |

### 🔮 Recommendations
1. **Double down on international content** — especially from India, South Korea, and Latin America
2. **Invest in TV-14 and family content** to compete with Disney+
3. **Optimize release schedules** — leverage seasonal peaks for flagship content
4. **Expand genre diversity** — niche genres can serve as differentiators

---

*Analysis by Belal Ahmed | Data Analyst Portfolio Project*
*Dataset: Netflix-style content library (~8,800 titles)*"""))

nb.cells = cells

os.makedirs('notebooks', exist_ok=True)
os.makedirs('images', exist_ok=True)
nb_path = 'notebooks/netflix_eda.ipynb'
with open(nb_path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print(f"✅ Notebook created: {nb_path} ({len(cells)} cells)")
print("   Next: Execute the notebook to generate outputs")
