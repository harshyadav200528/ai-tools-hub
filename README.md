# 🤖 AI Tools Hub

**AI Assistant · Responsive Web Design · Python, Scikit-Learn, Streamlit, SQLite, ML, XAI**

A centralized web platform to discover and explore AI-powered tools — ChatGPT, Google Gemini, Claude and other emerging AI applications — in one place, instead of hunting across different sites.

## What it does

- **Discover:** search, filter by category / pricing / rating, and browse 24 AI tools in a responsive card grid (HTML + CSS Flexbox/Grid, mobile-first).
- **ML Recommender:** describe what you need in plain words ("edit video by editing text") and get ranked recommendations using scikit-learn TF-IDF + cosine similarity.
- **XAI explanations:** every recommendation shows *why* it was picked — the matched terms that drove the score — so the result is explainable, not a black box.
- **SQLite storage:** tools, favourites and user-added tools persist in SQLite (`database.py`, seeded from `data/tools.json`).
- **Add a tool:** add a new tool from the UI; it immediately appears in Discover and in recommendations.
- **Responsive & accessible:** grid collapses to one column on phones, keyboard-friendly filters, clear labels.

## Tech stack

Python · Streamlit · SQLite · scikit-learn · pandas · HTML / CSS Flexbox / CSS Grid

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501

## Project structure

```
app.py                  # Streamlit UI, responsive CSS grid, tabs
recommender.py          # TF-IDF + cosine similarity, XAI matched-terms
database.py             # SQLite: schema, seed, favourites, add tool
data/tools.json         # 24 curated AI tools (ChatGPT, Gemini, Claude, …)
tests/test_recommender.py
requirements.txt
```

## Try the recommender

| You type | Top pick |
| --- | --- |
| `edit video by editing text` | Runway / Descript (Video) |
| `write marketing emails` | Jasper / Copy.ai (Writing) |
| `generate images from text` | Midjourney / DALL-E 3 (Image Generation) |
| `transcribe meetings` | Otter.ai / Fireflies.ai (Productivity) |

## Tests

```bash
python -m pytest tests/ -q
```
