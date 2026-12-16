import json
from types import SimpleNamespace

from csvclean import clean, profile
from csvclean.cli import main
from csvclean.report import build_report, to_markdown
from csvclean.summary import MODEL, offline_summary, summarise


def make_report(raw):
    return build_report("messy_orders.csv", profile(raw), clean(raw))


def test_offline_summary_mentions_key_facts(raw):
    text = offline_summary(make_report(raw))
    assert "17 rows" in text and "15 rows" in text
    assert "Next steps:" in text


def test_summarise_without_key_is_offline(raw, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    _, mode = summarise(make_report(raw))
    assert mode == "offline"


class FakeClient:
    def __init__(self, reply=None, error=None):
        self.calls = []
        self.messages = self
        self.reply, self.error = reply, error

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.reply)])


def test_ai_summary_uses_claude_with_report_facts(raw):
    client = FakeClient(reply="The data is mostly clean.")
    text, mode = summarise(make_report(raw), client=client)
    assert (text, mode) == ("The data is mostly clean.", "claude")
    call = client.calls[0]
    assert call["model"] == MODEL == "claude-sonnet-5-5"
    sent = json.loads(call["messages"][0]["content"])
    assert sent["rows_after"] == 15 and sent["warnings"]


def test_ai_failure_falls_back_to_offline(raw):
    text, mode = summarise(make_report(raw), client=FakeClient(error=TimeoutError()))
    assert mode == "offline"
    assert "AI summary unavailable: TimeoutError" in text


def test_markdown_report_sections(raw):
    report = make_report(raw)
    report["summary"], report["summary_mode"] = "Short summary.", "offline"
    md = to_markdown(report)
    for heading in ("## Overview", "## Column profile", "## Changes made", "## Worth checking by hand", "## Summary"):
        assert heading in md
    assert "| `qty` | integer |" in md


def test_cli_writes_all_outputs(sample_path, tmp_path, capsys):
    out, md, js = tmp_path / "clean.csv", tmp_path / "report.md", tmp_path / "report.json"
    code = main([str(sample_path), "-o", str(out), "--report", str(md), "--json", str(js), "--offline"])
    assert code == 0
    lines = out.read_text().splitlines()
    assert lines[0] == "order_id,order_date,customer_id,city,product,qty,unit_price,status,delivered_on"
    assert lines[1] == "1001,2026-11-02,C-104,Kuala Lumpur,USB-C Cable,2,15.9,Delivered,2026-11-05"
    assert len(lines) == 16
    assert json.loads(js.read_text())["rows_after"] == 15
    assert "Cleaned file" in capsys.readouterr().out


def test_cli_profile_only_writes_no_csv(sample_path, tmp_path):
    assert main([str(sample_path), "--profile-only", "-o", str(tmp_path / "x.csv"), "--offline"]) == 0
    assert not (tmp_path / "x.csv").exists()


def test_cli_missing_file(tmp_path):
    assert main([str(tmp_path / "nope.csv")]) == 1
