import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from database import init_db, all_tools
from recommender import recommend


def test_video_query_ranks_video_tool_first():
    init_db()
    tools = all_tools()
    results = recommend(tools, "edit video by editing text", top_n=3)
    assert results, "expected recommendations"
    assert results[0][0]["category"] == "Video", results[0]
    assert results[0][2], "expected an XAI explanation (matched terms)"


def test_empty_query_returns_nothing():
    assert recommend(all_tools(), "   ") == []
