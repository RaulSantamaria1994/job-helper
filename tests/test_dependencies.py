from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_keeps_deterministic_scoring_and_mem0() -> None:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    lowered = text.lower()
    assert "mem0ai" in text
    assert "playwright" in text
    assert "langchain" not in lowered
    assert "langgraph" not in lowered
    assert "ollama" not in lowered
    assert "langchain-openai" not in lowered
