import pytest
from langchain_core.runnables import RunnableLambda

from prompt_automation.runner import (
    ComparisonRow,
    PromptError,
    agreement,
    compare_classifiers,
    format_table,
    friendly_error,
    load_prompt_files,
    run_all,
)


def make_prompts(tmp_path, **files):
    folder = tmp_path / "prompts"
    folder.mkdir()
    for name, text in files.items():
        (folder / f"{name}.txt").write_text(text, encoding="utf-8")
    return folder


def test_run_all_saves_answers(tmp_path):
    prompts = make_prompts(tmp_path, a="Task A", b="Task B")
    out = tmp_path / "out"
    summary = run_all(RunnableLambda(lambda x: "answer"), prompts, out, "test-model")
    assert summary.ok and summary.saved == ["a.md", "b.md"]
    assert "Generated with test-model" in (out / "a.md").read_text(encoding="utf-8")


def test_one_failure_does_not_stop_the_others(tmp_path):
    prompts = make_prompts(tmp_path, bad="boom", good="fine")

    def flaky(inputs):
        if inputs["task"] == "boom":
            raise RuntimeError("429 RESOURCE_EXHAUSTED")
        return "ok"

    summary = run_all(RunnableLambda(flaky), prompts, tmp_path / "out", "m")
    assert summary.saved == ["good.md"]
    assert "Rate limit" in summary.failed["bad"]
    assert not (tmp_path / "out" / "bad.md").exists()


def test_empty_answer_is_a_failure(tmp_path):
    prompts = make_prompts(tmp_path, a="Task")
    summary = run_all(RunnableLambda(lambda x: "  "), prompts, tmp_path / "out", "m")
    assert "empty answer" in summary.failed["a"]


def test_empty_prompt_file_is_a_failure(tmp_path):
    prompts = make_prompts(tmp_path, a="   ")
    summary = run_all(RunnableLambda(lambda x: "ok"), prompts, tmp_path / "out", "m")
    assert "empty" in summary.failed["a"]


def test_missing_prompt_folder_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_prompt_files(tmp_path / "nope")


def test_folder_without_prompts_raises(tmp_path):
    (tmp_path / "prompts").mkdir()
    with pytest.raises(FileNotFoundError):
        load_prompt_files(tmp_path / "prompts")


@pytest.mark.parametrize(
    "message, expected",
    [
        ("404 NOT_FOUND model gone", "Model not found"),
        ("429 quota exceeded", "Rate limit"),
        ("API key not valid", "API key was rejected"),
        ("request timed out", "timed out"),
        ("Connection refused", "Could not reach"),
        ("weird", "Unexpected"),
    ],
)
def test_friendly_error_messages(message, expected):
    assert expected in friendly_error(RuntimeError(message))


def test_friendly_error_uses_prompt_error_text():
    assert friendly_error(PromptError("custom")) == "custom"


def test_compare_marks_failed_calls_as_error():
    def fail(_):
        raise RuntimeError("404 NOT_FOUND")

    rows = compare_classifiers(RunnableLambda(fail), ["Where is my order?"])
    assert rows[0].rules == "track_order"
    assert rows[0].llm == "error" and "Model not found" in rows[0].error
    assert agreement(rows) == (0, 0)


def test_agreement_and_table():
    rows = [ComparisonRow("a | b", "refund", "refund"), ComparisonRow("c", "unknown", "greeting")]
    assert agreement(rows) == (1, 2)
    assert "a \\| b" in format_table(rows)


def test_connect_error_detected_from_class_name_when_message_is_empty():
    class ConnectError(Exception):
        pass

    assert "Could not reach" in friendly_error(ConnectError())


def test_clean_model_text_removes_unsafe_characters():
    from prompt_automation.runner import clean_model_text

    dirty = "Say \u201chi\u201d \u2014 ok\u2026\r\nTab\there\x00\x1f end"
    assert clean_model_text(dirty) == 'Say "hi" - ok...\nTab    here end'
