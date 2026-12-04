from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.runnables import RunnableLambda

import main as cli
from prompt_automation import chains
from prompt_automation.config import ConfigError, Settings


class FakeStructuredLLM:
    def with_structured_output(self, schema):
        return RunnableLambda(lambda _: schema(action="refund"))


def point_cli_at(tmp_path, monkeypatch):
    prompts = tmp_path / "prompts"
    prompts.mkdir()
    (prompts / "task1.txt").write_text("Explain {braces} safely", encoding="utf-8")
    monkeypatch.setattr(cli, "PROMPT_DIR", prompts)
    monkeypatch.setattr(cli, "OUTPUT_DIR", tmp_path / "outputs")
    monkeypatch.setattr(cli, "load_settings", lambda: Settings(api_key="x"))


def test_no_command_prints_help_and_succeeds(capsys):
    assert cli.main([]) == 0
    assert "usage" in capsys.readouterr().out.lower()


def test_missing_key_returns_config_exit_code(monkeypatch, capsys):
    def fail():
        raise ConfigError("No API key found.")

    monkeypatch.setattr(cli, "load_settings", fail)
    assert cli.main(["run"]) == 2
    assert "Configuration error" in capsys.readouterr().err


def test_run_saves_clean_output(tmp_path, monkeypatch):
    point_cli_at(tmp_path, monkeypatch)
    dirty = "It\u2019s fine\tok\r\nnext line\x0b"
    monkeypatch.setattr(chains, "build_llm", lambda s, temperature: FakeListChatModel(responses=[dirty]))

    assert cli.main(["run"]) == 0

    raw = (tmp_path / "outputs" / "task1.md").read_bytes().decode("utf-8")
    assert "It's fine    ok\nnext line" in raw
    assert "\r" not in raw and "\t" not in raw and "\x0b" not in raw


def test_run_reports_failure_with_exit_code_one(tmp_path, monkeypatch):
    point_cli_at(tmp_path, monkeypatch)
    monkeypatch.setattr(chains, "build_llm", lambda s, temperature: FakeListChatModel(responses=[""]))
    assert cli.main(["run"]) == 1


def test_compare_writes_table(tmp_path, monkeypatch, capsys):
    point_cli_at(tmp_path, monkeypatch)
    monkeypatch.setattr(chains, "build_llm", lambda s, temperature: FakeStructuredLLM())

    assert cli.main(["compare"]) == 0

    table = (tmp_path / "outputs" / "comparison.md").read_text(encoding="utf-8")
    assert "| Where is my order? | track_order | refund |" in table
    assert "agreed on" in capsys.readouterr().out
