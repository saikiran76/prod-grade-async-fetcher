# from pydantic import BaseModel, Field
from bs4 import BeautifulSoup


def extract_content(raw_html: str) -> tuple[str | None, str, int]:
    soup = BeautifulSoup(raw_html, "html.parser")
    # if text != '': # checking out for empty string
    #     title =  soup.title.string
    # else:
    #     title = ''
    # word_count = 0
    # if isinstance(text, str):
    #     word_count = len(text.split())
    """
    Extract the title before removing unwanted elements.

    Why? Because the title itself could technically be inside an element you remove,
     such as <noscript> (though that's uncommon).
    """

    title = soup.title.get_text(strip=True) if soup.title else None
    unwanted_tags = [
        "script",
        "style",
        "noscript",
        "svg",
        "nav",
        "footer",
        "form",
        "iframe",
    ]

    for tag in soup(unwanted_tags):
        tag.decompose()

    body = soup.body or soup

    text = body.get_text(separator=" ", strip=True)
    # exclude_cont = [soup.find_all(tag) for tag in unwanted_tags]
    word_count = len(text.split())

    return title, text, word_count
