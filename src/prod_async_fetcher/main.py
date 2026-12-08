import asyncio
from rich.progress import (
    Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
)
import httpx

import typer
from pathlib import Path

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

app = typer.Typer()

'''
"w" creates the file or overwrites an existing one.

encoding="utf-8" supports non-ASCII content.

model_dump_json() serializes your Pydantic Page model.

Each Page gets its own line.

Your html field is excluded because you configured it with Field(exclude=True).
'''
def write_jsonl(pages: list[Page], output: Path) -> None:
     with output.open('w', encoding='utf-8') as file:
          for page in pages:
               print('[debug] inspecting the incoming page type', type(page))
               print('[debug] inpsecting dump: ', page.model_dump_json)
               file.write(page.model_dump_json() + "\n")  

async def crawl_one(fetcher: Fetcher, url: str, pool: ProcessPoolExecutor) -> Page:
    page = await fetcher.fetch_response(url)
    processed_page = await process_page(page, pool)

    return processed_page

async def run_crawl(
        urls: list[str],
        config: Config,
        onComplete = None # progress callback to let the asynchronous crawl report completed pages to Rich without mixing the terminal-display logic into Fetcher
) -> list[Page]:
     with ProcessPoolExecutor(max_workers=config.concurrency) as pool:
          async with Fetcher(config) as fetcher:
               async def crawl_and_report(url: str) -> Page:
                    page = await crawl_one(fetcher, url, pool)

                    if onComplete:
                         onComplete(page)

                    return page
               tasks = [    
                    crawl_and_report(url) for url in urls
               ]
               return await asyncio.gather(*tasks)

@app.command() # registers crawl as a CLI command.
def crawl(
     urls: list[str] = typer.Argument(..., help="urls to crawl"),
     concurrency: int = typer.Option(2, '--concurrency', min=1),
     rps: float = typer.Option(10.0, '--rps', min=0.1),
     timeout: float = typer.Option(10.0, '--timeout', min=0.1),
     max_attempts: int = typer.Option(4, '--max-attempts', min=1),
     output: Path = typer.Option(
          Path("results.jsonl"),
          "--output",
          "-o"

     ),
):
     config = Config(
            concurrency=concurrency,
            requests_per_sec_per_host=rps,
            timeout_secs=timeout,
            max_attempts=max_attempts
     )

     with Progress(
          SpinnerColumn(),
          TextColumn("[progress.description]{task.description}"),
          BarColumn(),
          TextColumn("{task.completed}/{task.total}"),
          TimeElapsedColumn(),

     ) as progress:
          
          task_id = progress.add_task("Crawling..", total=len(urls))

          def onComplete(page: Page):
               progress.advance(task_id)

          res = asyncio.run(run_crawl(urls, config, onComplete))
          print(type(res))
          print('[debug] type of res item: ', type(res[0]))
          print('[debug] contents in res item: ', res[0])
     
     write_jsonl(res, output)

     typer.echo(f"saved {len(res)} pages to {output}")



    
        
        
            

    #  res = asyncio.run(
    #       run_crawl(urls, config)
    #  )

    #  for page in res:
    #       print(page)
            
   
     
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

    # urls = [
    #     "https://example.com",
    #     "https://www.python.org",
    #     "https://www.wikipedia.org",
    # ]

    # with ProcessPoolExecutor(max_workers=4) as pool:

        async with Fetcher(Config()) as fetcher:

            tasks = [
                crawl_one(fetcher, url, pool)
                for url in urls
            ]

            results = await asyncio.gather(*tasks)

            for page in results:
                print(page)


if __name__ == "__main__":
    app()

# asyncio.run(main())