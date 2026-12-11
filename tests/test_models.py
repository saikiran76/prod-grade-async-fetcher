import json
from datetime import datetime, timezone

from prod_async_fetcher.models import Page, Status


def make_page(**updates):
    data = dict(
        url="https://example.test",
        attempts=1,
        fetched_at=datetime.now(timezone.utc),
        status=Status.OK,
        title="Example",
        text="Hello world",
        word_count=2,
        html="<html>secret</html>",
    )
    data.update(updates)
    return Page(**data)


def test_page_model_defaults_optional_fields():
    page = Page(
        url="https://example.test",
        attempts=1,
        fetched_at=datetime.now(timezone.utc),
        status=Status.OK,
    )
    assert page.title is None and page.text is None and page.word_count is None


def test_html_is_excluded_from_json_serialization():
    page = make_page()
    payload = json.loads(page.model_dump_json())
    assert "html" not in payload
    assert payload["status"] == "ok"


def test_model_copy_can_clear_html_and_add_extracted_content():
    page = make_page()
    updated = page.model_copy(update={"title": "New", "html": None})
    assert updated.title == "New"
    assert updated.html is None
    assert page.html == "<html>secret</html>"
