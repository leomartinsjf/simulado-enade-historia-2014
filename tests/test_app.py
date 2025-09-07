import json
import os


def test_parse_table_pipe_format():
    from app import _parse_table_data

    text = "Col1|Col2\n1|2"
    df = _parse_table_data(text)
    assert df is not None and not df.empty
    assert set(df.columns) == {"Col1", "Col2"}
    assert df.shape == (1, 2)


def test_parse_table_key_value_format():
    from app import _parse_table_data

    text = "Name: Alice, Age: 20\nName: Bob, Age: 21"
    df = _parse_table_data(text)
    assert df is not None and not df.empty
    assert set(df.columns) == {"Name", "Age"}
    assert df.iloc[0]["Name"] == "Alice"


def test_parse_table_invalid_returns_none():
    from app import _parse_table_data

    assert _parse_table_data("") is None
    assert _parse_table_data(None) is None


def test_load_questions_prefers_2014_file(tmp_path, monkeypatch):
    # Arrange: two JSON files, the preferred one contains the special token
    generic = [
        {
            "questions": [
                {
                    "question_number": "01",
                    "question_text": "Q1",
                    "options": {"A": "x", "B": "y"},
                }
            ]
        }
    ]
    preferred = [
        {
            "questions": [
                {
                    # No explicit question_number -> should fallback to sequence "01"
                    "question_text": "Q2",
                    "options": {"A": "a", "B": ""},
                }
            ]
        }
    ]

    (tmp_path / "generic.json").write_text(json.dumps(generic), encoding="utf-8")
    (tmp_path / "data-2014_historia_licenciatura.json").write_text(
        json.dumps(preferred), encoding="utf-8"
    )

    monkeypatch.chdir(tmp_path)

    from app import load_questions

    path, flat = load_questions()
    assert "2014_historia_licenciatura" in os.path.basename(path)
    assert isinstance(flat, list) and len(flat) == 1

    q = flat[0]
    assert q["_qid"] == 0
    assert q["_display_number"] == "01"
    # Only non-empty options should be kept
    assert [lt for lt, _ in q["_options_list"]] == ["A"]

