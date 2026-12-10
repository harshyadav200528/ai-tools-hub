"""AI Tools Hub — discover AI tools, with ML recommendations + XAI.

Run:  streamlit run app.py
Stack: Python, Streamlit, SQLite, scikit-learn (TF-IDF + cosine similarity).
"""
import streamlit as st

from database import all_tools, add_tool, favourite_ids, init_db, toggle_favourite
from recommender import recommend

st.set_page_config(
    page_title="AI Tools Hub",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Responsive layout: CSS Flexbox + Grid, with breakpoints for mobile.
# Streamlit renders the cards; this CSS makes them a responsive grid.
st.markdown(
    """
    <style>
    .tool-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 1rem; }
    .tool-card { background: var(--background-color, #fff); border: 1px solid #e5e7eb;
        border-radius: 14px; padding: 1rem 1.1rem; display: flex; flex-direction: column; gap: .45rem; }
    .tool-card h3 { margin: 0; font-size: 1.05rem; }
    .tool-card p { margin: 0; color: #4b5563; font-size: .92rem; line-height: 1.45; }
    .badge-row { display: flex; flex-wrap: wrap; gap: .4rem; }
    .badge { background: #eef2ff; color: #3730a3; border-radius: 999px; padding: .15rem .6rem; font-size: .78rem; font-weight: 600; }
    .badge.green { background: #ecfdf5; color: #065f46; }
    .badge.amber { background: #fffbeb; color: #92400e; }
    @media (max-width: 640px) { .tool-grid { grid-template-columns: 1fr; } }
    </style>
    """,
    unsafe_allow_html=True,
)

init_db()
tools = all_tools()
favs = favourite_ids()

st.title("🤖 AI Tools Hub")
st.caption(
    "One place to discover AI tools — ChatGPT, Gemini, Claude and more. "
    "Search, filter, compare, and get ML recommendations with an explanation of why each tool fits."
)

# --- Sidebar filters (accessible, keyboard-friendly) ---
st.sidebar.header("Find a tool")
query = st.sidebar.text_input("Search", placeholder="e.g. write a blog post")
categories = sorted({t["category"] for t in tools})
chosen_cats = st.sidebar.multiselect("Category", categories, default=categories)
pricing = st.sidebar.multiselect(
    "Pricing", ["Free", "Freemium", "Paid"], default=["Free", "Freemium", "Paid"]
)
min_rating = st.sidebar.slider("Minimum rating", 0.0, 5.0, 0.0, 0.1)
only_favs = st.sidebar.checkbox("Favourites only")

tab_discover, tab_recommend, tab_add = st.tabs(
    ["🔍 Discover", "✨ AI Recommender (ML + XAI)", "➕ Add a tool"]
)

with tab_discover:
    filtered = [
        t for t in tools
        if t["category"] in chosen_cats
        and t["pricing"] in pricing
        and t["rating"] >= min_rating
        and (not only_favs or t["id"] in favs)
        and (not query or query.lower() in (t["name"] + t["description"] + t["tags"]).lower())
    ]
    st.subheader(f"{len(filtered)} tools")
    col1, col2, col3 = st.columns(3)
    col1.metric("Tools listed", len(tools))
    col2.metric("Categories", len(categories))
    col3.metric("Your favourites", len(favs))

    # Responsive card grid
    cards = []
    for t in filtered:
        star = "⭐" if t["id"] in favs else "☆"
        cards.append(
            f"""<div class="tool-card"><h3>{t['name']}</h3>
            <div class="badge-row"><span class="badge">{t['category']}</span>
            <span class="badge green">{t['pricing']}</span>
            <span class="badge amber">★ {t['rating']}</span></div>
            <p>{t['description']}</p>
            <a href="{t['url']}" target="_blank">Visit {t['name']} →</a></div>"""
        )
    st.markdown(f'<div class="tool-grid">{"".join(cards)}</div>', unsafe_allow_html=True)
    st.divider()
    st.subheader("Favourites")
    for t in filtered:
        if st.button(f"{'⭐' if t['id'] in favs else '☆'} {t['name']}",
                     key=f"fav-{t['id']}"):
            toggle_favourite(t["id"])
            st.rerun()

with tab_recommend:
    st.subheader("Tell me what you need — the model explains its pick")
    need = st.text_input(
        "What do you want to do?",
        placeholder="e.g. edit video by editing text, or write marketing emails",
    )
    if need:
        results = recommend(tools, need, top_n=5)
        if not results or results[0][1] == 0:
            st.info("No strong match — try different words, e.g. 'code', 'image', 'meeting notes'.")
        for tool, score, matched in results:
            st.markdown(
                f"**{tool['name']}** — match {score:.0%} · ★ {tool['rating']} · {tool['pricing']}"
            )
            st.write(tool["description"])
            # XAI: show the exact terms that drove this recommendation.
            st.caption(f"Why this tool: matched your words — {', '.join(matched) or 'related topic'}")
            st.link_button(f"Visit {tool['name']}", tool["url"])
            st.divider()

with tab_add:
    st.subheader("Add a tool to the directory")
    with st.form("add_tool"):
        name = st.text_input("Tool name")
        category = st.selectbox("Category", categories + ["Other"])
        price = st.selectbox("Pricing", ["Free", "Freemium", "Paid"])
        rating = st.slider("Rating", 0.0, 5.0, 4.0, 0.1)
        url = st.text_input("Website URL", placeholder="https://example.com")
        desc = st.text_area("What does it do?")
        tags = st.text_input("Keywords (space separated)", placeholder="writing blog marketing")
        if st.form_submit_button("Save tool"):
            if name and url and desc:
                add_tool(name, category, price, rating, url, desc, tags)
                st.success(f"Added {name} — it now appears in Discover and in recommendations.")
                st.rerun()
            else:
                st.error("Name, URL and description are required.")

st.caption("Built with Python · Streamlit · SQLite · scikit-learn · XAI explanations")
