from prod_async_fetcher.clean import extract_content


def test_title_extract():
    html = """
    <html>
        <head>
            <title>Everything Good?</title>
        </head>
        <body>
            <p>All good to go?</p>
        </body>
    </html>
    """
    title, text, word_count = extract_content(html)

    assert title == "Everything Good?"


def test_extract_body_text():
    html = """
    <html>
        <body>
            <h1>Hello</h1>
            <p>Python is interesting.</p>
        </body>
    </html>
    """

    title, text, word_count = extract_content(html)

    assert "Hello" in text
    assert "Python is interesting." in text


def test_word_count():
    html = """
    <html>
        <body>
            <p>Python sometimes makes programming enjoyable.</p>
        </body>
    </html>
    """

    title, text, word_count = extract_content(html)

    assert word_count == 5


def test_unwanted_elements_removed():
    html = """
    <html>
        <body>
            <p>Visible content</p>
            <script>alert('bad')</script>
            <style>.hidden { display: none; }</style>
            <nav>Navigation content</nav>
            <footer>Footer content</footer>
        </body>
    </html>
    """

    title, text, word_count = extract_content(html)

    assert "Visible content" in text
    assert "alert" not in text
    assert "Navigation content" not in text
    assert "Footer content" not in text


def test_missing_title():
    html = """
    <html>
        <body><p>No title here.</p></body>
    </html>
    """

    title, text, word_count = extract_content(html)

    assert title is None
    assert text == "No title here."
    assert word_count == 3
