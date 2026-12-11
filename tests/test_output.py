import json
from datetime import datetime, timezone

# from pathlib import Path
from typer.testing import CliRunner

from prod_async_fetcher.main import app, write_jsonl
from prod_async_fetcher.models import Page, Status


def sample_page(url):
    return Page(
        url=url,
        attempts=1,
        fetched_at=datetime.now(timezone.utc),
        status=Status.OK,
        title="Example",
        text="Hello",
        word_count=1,
        html="<html>not serialized</html>",
    )


def test_write_jsonl_writes_one_json_object_per_line(tmp_path):
    output = tmp_path / "pages.jsonl"
    pages = [sample_page("https://a.test"), sample_page("https://b.test")]
    write_jsonl(pages, output)
    lines = output.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["url"] == "https://a.test"
    assert json.loads(lines[1])["url"] == "https://b.test"
    assert "html" not in json.loads(lines[0])


def test_cli_help_is_available():
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "concurrency" in result.stdout
    assert "output" in result.stdout
