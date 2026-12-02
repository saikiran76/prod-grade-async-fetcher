import asyncio
import httpx

from prod_async_fetcher.config import Config
from prod_async_fetcher.fetcher import Fetcher

from prod_async_fetcher.models import Page

from concurrent.futures import ProcessPoolExecutor
from prod_async_fetcher.processing import process_page
'''
URL
 ↓
Fetcher.fetch_response(url)
 ↓
Raw Page
 ↓
process_page(page, pool)
 ↓
Processed Page

A small orchestration function for this to connect the fetching and processing
'''
async def crawl_one(fetcher: Fetcher, url: str, pool: ProcessPoolExecutor) -> Page:
    page = await fetcher.fetch(url)
    processed_page = await process_page(page, pool)

    return processed_page


# async def main():
#     statuses = iter([{"req":['req-1',503]}, {"req": ['req-2', 200]}, {"req":['req-3', 200]}])
#     # statuses_2 = iter([{"req": ['req-2', 200]}])
#     # order = 1
#     async def handler(req):
#         status = next(statuses)
#         # order+=1
#         print(f'running the simulated server: {status['req'][0]}')
#         await asyncio.sleep(1)
#         return httpx.Response(status['req'][1], request=req)
    
#     transport = httpx.MockTransport(handler)

#     fetcher = Fetcher(Config())
#     client = httpx.AsyncClient(transport=transport)
#     fetcher.client = client

#     try:
#         # async with fetcher:
#         # res = await fetcher.fetch_response_retry(url="https://example.com")
#         # print("Final response:", res.status_code)

#         # cs = [fetcher.fetch_response_retry(url="https://example.com"), fetcher.fetch_response_retry(url="https://example.com")]

#         # tasks = await asyncio.gather(*cs)
#         # print("the request-1:" , tasks[0])
#         # print("the request-2: ", tasks[1])
#         crawl = await crawl_one(fetcher, "https://example.com", )
#     finally:
#         await client.aclose()
#     # async with Fetcher(Config()) as fetcher:
#     #     client = fetcher.client
#     #     # res = await fetcher.fetch_response("https://example.com")
#     #     urls = [
#     #         "https://example.com",
#     #         "https://httpbin.org/get",
#     #         "https://www.python.org",
#     #         "https://www.wikipedia.org",
#     #         "https://www.github.com",
#     #     ]
#     #     cs = [fetcher.fetch_response(url) for url in urls]
 
#     #     res = await asyncio.gather(
#     #         *cs
#     #     )
            
#     #     # print("Status: ", res.status_code)
#     #     print("responses: ", res)
#     #     # print(res.headers.get('content-type'))
#     #     # print(res.text[:200])
#     #     print("Close inside context: ", client.is_closed)
#     # print("closed after context: ", client.is_closed)
#     # print("fetcher client after context: ", fetcher.client)

async def main():

    urls = [
        "https://example.com",
        "https://www.python.org",
        "https://www.wikipedia.org",
    ]

    with ProcessPoolExecutor(max_workers=4) as pool:

        async with Fetcher(Config()) as fetcher:

            tasks = [
                crawl_one(fetcher, url, pool)
                for url in urls
            ]

            results = await asyncio.gather(*tasks)

            for page in results:
                print(page)


if __name__ == "__main__":
    asyncio.run(main())

# asyncio.run(main())