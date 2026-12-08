from prod_async_fetcher.models import Page, Status
from concurrent.futures import ProcessPoolExecutor

from prod_async_fetcher.clean import extract_content
import asyncio

'''
responsibilities
1) Submit HTML to a worker process.
2) Update the original Page with the extracted content.
'''

async def process_page(page: Page, pool: ProcessPoolExecutor) -> Page:
    if page.status != Status.OK or page.html is None:
        return page
    
    loop = asyncio.get_running_loop()

    title, text, word_count = await loop.run_in_executor(
        pool,
        extract_content,
        page.html

    )

    return page.model_copy(
        update = {
            "title": title,
            "text": text,
            "word_count": word_count,
            "html" : None
        }
    )