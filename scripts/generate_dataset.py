"""
Generate a realistic Netflix-style dataset for EDA analysis.
~8,800 titles with realistic distributions and patterns.
"""
import pandas as pd
import numpy as np
import os, random, hashlib

np.random.seed(42)
random.seed(42)

N = 8807

# --- Type distribution (realistic: ~70% movies, ~30% TV) ---
types = np.random.choice(['Movie', 'TV Show'], size=N, p=[0.70, 0.30])

# --- Countries with realistic weights ---
countries_pool = [
    ('United States', 0.30), ('India', 0.15), ('United Kingdom', 0.07),
    ('Japan', 0.05), ('South Korea', 0.05), ('Canada', 0.04),
    ('France', 0.03), ('Spain', 0.03), ('Germany', 0.02), ('Mexico', 0.02),
    ('Turkey', 0.02), ('Australia', 0.02), ('Egypt', 0.015), ('Nigeria', 0.015),
    ('Brazil', 0.02), ('China', 0.015), ('Thailand', 0.01), ('Philippines', 0.01),
    ('Italy', 0.01), ('Argentina', 0.01),
]
c_names = [c[0] for c in countries_pool]
c_weights = np.array([c[1] for c in countries_pool])
c_weights = c_weights / c_weights.sum()

# --- Ratings ---
movie_ratings = ['PG-13', 'TV-MA', 'TV-14', 'R', 'PG', 'TV-PG', 'TV-Y7', 'TV-G', 'G', 'NR', 'TV-Y', 'UR']
movie_rating_w = [0.22, 0.20, 0.18, 0.12, 0.08, 0.06, 0.04, 0.03, 0.03, 0.02, 0.01, 0.01]
tv_ratings = ['TV-MA', 'TV-14', 'TV-PG', 'TV-Y7', 'TV-Y', 'TV-G', 'NR']
tv_rating_w = [0.35, 0.25, 0.15, 0.10, 0.07, 0.05, 0.03]

# --- Genres ---
movie_genres = [
    'Dramas', 'Comedies', 'Action & Adventure', 'Documentaries', 'Thrillers',
    'Horror Movies', 'Romantic Movies', 'Sci-Fi & Fantasy', 'Children & Family Movies',
    'Stand-Up Comedy', 'Music & Musicals', 'Classic Movies', 'International Movies',
    'Independent Movies', 'Sports Movies', 'Faith & Spirituality', 'LGBTQ Movies',
    'Anime Features', 'Cult Movies',
]
tv_genres = [
    'TV Dramas', 'TV Comedies', 'Crime TV Shows', 'Docuseries', 'Reality TV',
    'Kids\' TV', 'Anime Series', 'Romantic TV Shows', 'TV Action & Adventure',
    'International TV Shows', 'TV Mysteries', 'Science & Nature TV',
    'TV Thrillers', 'TV Horror', 'Stand-Up Comedy & Talk Shows', 'Korean TV Shows',
    'Spanish-Language TV Shows', 'British TV Shows', 'Teen TV Shows',
]

# --- Directors (top 30 most prolific + many others) ---
top_directors = [
    'Rajiv Chilaka', 'Raúl Campos', 'Jan Suter', 'Marcus Raboy', 'Jay Karas',
    'Cathy Garcia-Molina', 'Martin Scorsese', 'Youssef Chahine', 'Jay Chapman',
    'Castille Landon', 'Steven Spielberg', 'David Fincher', 'Christopher Nolan',
    'Denis Villeneuve', 'Bong Joon-ho', 'Park Chan-wook', 'Quentin Tarantino',
    'Wes Anderson', 'Greta Gerwig', 'Jordan Peele', 'Spike Lee',
    'Ava DuVernay', 'Ryan Coogler', 'Taika Waititi', 'Alfonso Cuarón',
    'Guillermo del Toro', 'Sofia Coppola', 'Ridley Scott', 'James Cameron',
    'Kathryn Bigelow',
]
other_directors = [f'Director_{i}' for i in range(1, 501)]
all_directors = top_directors + other_directors

# --- Actors ---
top_actors = [
    'Leonardo DiCaprio', 'Meryl Streep', 'Denzel Washington', 'Viola Davis',
    'Tom Hanks', 'Cate Blanchett', 'Brad Pitt', 'Saoirse Ronan',
    'Samuel L. Jackson', 'Lupita Nyong\'o', 'Robert De Niro', 'Nicole Kidman',
    'Morgan Freeman', 'Emma Stone', 'Joaquin Phoenix', 'Scarlett Johansson',
    'Will Smith', 'Charlize Theron', 'Oscar Isaac', 'Margot Robbie',
    'Mahershala Ali', 'Florence Pugh', 'Chris Evans', 'Zendaya',
    'Timothée Chalamet', 'Song Kang-ho', 'Shah Rukh Khan', 'Aamir Khan',
    'Nana Patekar', 'Deepika Padukone', 'Ranbir Kapoor', 'Priyanka Chopra',
    'Akshay Kumar', 'Salman Khan', 'Anushka Sharma',
]
other_actors = [f'Actor_{i}' for i in range(1, 301)]
all_actors = top_actors + other_actors

# --- Title templates ---
adjectives = ['Dark', 'Lost', 'Hidden', 'Last', 'First', 'Secret', 'Broken',
              'Wild', 'Silent', 'Golden', 'Crimson', 'Eternal', 'Rising',
              'Falling', 'Burning', 'Frozen', 'Twisted', 'Shallow', 'Deep',
              'Bright', 'Hollow', 'Sacred', 'Wicked', 'Gentle', 'Fierce']
nouns = ['Night', 'Road', 'Dream', 'Storm', 'River', 'Heart', 'World',
         'Shadow', 'Kingdom', 'City', 'Island', 'Mountain', 'Ocean',
         'Forest', 'Garden', 'Promise', 'Memory', 'Legacy', 'Journey',
         'Horizon', 'Fire', 'Crown', 'Truth', 'Silence', 'Reign']

def _generate_title(idx):
    pattern = idx % 7
    if pattern == 0:
        return f"The {random.choice(adjectives)} {random.choice(nouns)}"
    elif pattern == 1:
        return f"{random.choice(adjectives)} {random.choice(nouns)}s"
    elif pattern == 2:
        return f"{random.choice(nouns)} of {random.choice(nouns)}"
    elif pattern == 3:
        return f"The {random.choice(nouns)}"
    elif pattern == 4:
        return f"{random.choice(adjectives)}"
    elif pattern == 5:
        return f"{random.choice(nouns)} {random.choice(nouns)}"
    else:
        return f"Project {random.choice(nouns)}: {random.choice(adjectives)}"

# --- Release year: heavier in recent years ---
year_weights = []
for y in range(1925, 2026):
    if y < 1980: w = 0.2
    elif y < 2000: w = 0.8
    elif y < 2010: w = 2.0
    elif y < 2015: w = 4.0
    elif y < 2020: w = 8.0
    else: w = 12.0
    year_weights.append((y, w))
yrs = [y[0] for y in year_weights]
yw = np.array([y[1] for y in year_weights])
yw = yw / yw.sum()

# --- Date added: 2015-2024, heavier in recent years ---
add_years = list(range(2015, 2025))
add_weights = np.array([0.02, 0.04, 0.06, 0.08, 0.10, 0.13, 0.15, 0.15, 0.14, 0.13])
add_weights = add_weights / add_weights.sum()

# --- Build records ---
records = []
for i in range(N):
    show_id = f's{i+1}'
    show_type = types[i]
    title = _generate_title(i)

    # Director: 15% missing
    if random.random() < 0.15:
        director = np.nan
    else:
        director = random.choice(all_directors)

    # Cast: 8% missing, 2-6 actors
    if random.random() < 0.08:
        cast = np.nan
    else:
        n_actors = random.randint(2, 6)
        cast = ', '.join(random.sample(all_actors, n_actors))

    country = np.random.choice(c_names, p=c_weights)
    # 5% missing country
    if random.random() < 0.05:
        country = np.nan

    # Date added: 10% missing
    if random.random() < 0.10:
        date_added = np.nan
    else:
        ay = np.random.choice(add_years, p=add_weights)
        am = random.randint(1, 12)
        ad = random.randint(1, 28)
        date_added = f'{["January","February","March","April","May","June","July","August","September","October","November","December"][am-1]} {ad}, {ay}'

    release_year = int(np.random.choice(yrs, p=yw))

    if show_type == 'Movie':
        rating = np.random.choice(movie_ratings, p=movie_rating_w)
        duration = f'{random.randint(45, 200)} min'
        n_genres = random.randint(1, 3)
        listed_in = ', '.join(random.sample(movie_genres, min(n_genres, len(movie_genres))))
    else:
        rating = np.random.choice(tv_ratings, p=tv_rating_w)
        season_probs = [0.40, 0.20, 0.12, 0.08, 0.05, 0.04, 0.03, 0.02, 0.015, 0.01, 0.01, 0.005, 0.005, 0.005, 0.005]
        season_probs = [p / sum(season_probs) for p in season_probs]
        seasons = np.random.choice(range(1, 16), p=season_probs)
        duration = f'{seasons} Season{"s" if seasons > 1 else ""}'
        n_genres = random.randint(1, 3)
        listed_in = ', '.join(random.sample(tv_genres, min(n_genres, len(tv_genres))))

    # Rating: 3% missing
    if random.random() < 0.03:
        rating = np.nan

    desc_words = random.randint(8, 20)
    desc_pool = ['a', 'young', 'man', 'woman', 'discovers', 'secret', 'world', 'must',
                 'save', 'family', 'journey', 'through', 'dark', 'times', 'love',
                 'story', 'set', 'in', 'the', 'heart', 'of', 'city', 'where',
                 'nothing', 'is', 'what', 'it', 'seems', 'group', 'friends',
                 'face', 'challenges', 'that', 'test', 'their', 'bonds',
                 'against', 'backdrop', 'war', 'mystery', 'unfolds']
    description = ' '.join(random.choices(desc_pool, k=desc_words)).capitalize() + '.'

    records.append({
        'show_id': show_id,
        'type': show_type,
        'title': title,
        'director': director,
        'cast': cast,
        'country': country,
        'date_added': date_added,
        'release_year': release_year,
        'rating': rating,
        'duration': duration,
        'listed_in': listed_in,
        'description': description,
    })

df = pd.DataFrame(records)

os.makedirs('data', exist_ok=True)
df.to_csv('data/netflix_titles.csv', index=False)

print(f"✅ Generated {len(df)} Netflix titles")
print(f"   Movies: {(df['type']=='Movie').sum()}, TV Shows: {(df['type']=='TV Show').sum()}")
print(f"   Missing directors: {df['director'].isna().sum()}")
print(f"   Missing dates: {df['date_added'].isna().sum()}")
print(f"   Missing countries: {df['country'].isna().sum()}")
print(f"   Missing ratings: {df['rating'].isna().sum()}")
print(f"   Release year range: {df['release_year'].min()}-{df['release_year'].max()}")
print(f"   Unique countries: {df['country'].nunique()}")
