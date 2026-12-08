# Production Grade Asynchronous crawler

## Semaphore commit reference (analyzing coroutine sequence)
![alt text](semaphore_permit_allocation.png)
### reference output testing out semaphore permits for coroutines
```
--bash--
(.venv) PS E:\projects\prod-async-fetcher> python src/prod_async_fetcher/main.py
maximum reqs at this point:  2
maximum reqs at this point:  2
maximum reqs at this point:  2
maximum reqs at this point:  2
maximum reqs at this point:  2
responses:  [<Response [200 OK]>, <Response [200 OK]>, <Response [200 OK]>, <Response [403 Forbidden]>, <Response [301 Moved Permanently]>]
Close inside context:  False
closed after context:  True
fetcher client after context:  None
```

## jitter (contolling the thunder herd problem)
### jitter illustration 
![alt text](image.png)

## A pretentious abstraction of code (not needed)
- the existing context manager already gives us the chance to release the semaphore
- async context manager protocol guarantees that the semaphore's __aexit__ runs when execution leaves the block, including when an exception occurs.
```
async with self.semaphore:
    res = await self.client.get(url)

# Semaphore has already been released here.
``` 
which is already conceptually equal to the below
```
await self.semaphore.acquire()

try:
    res = await self.client.get(url)
finally:
    self.semaphore.release()
```
- So, the additional helper with @asynccontextmanager becomes redundant 


## Part-1 of 3 implemented
- Robot permission checking
- per-host rate-limiting
- concurrency semaphore
- HTTP retries & backoff
- status classification and with page construction

## Resource lifecycle with pool executor
![alt text](image-1.png)

### Note: 
- The two context managers handle cleanup.

- async with Fetcher(...): closes the HTTP client.

- with ProcessPoolExecutor(...): shuts down the worker processes. And asyncio.gather() schedules the crawling tasks together.

| Component | Responsibility |
| :--- | :--- |
| `asyncio.gather()` | Runs multiple coroutines concurrently |
| `ProcessPoolExecutor` | Distributes CPU-bound functions across processes |
| `run_in_executor()` | Submits a function to the executor |

```text
asyncio.gather()
    ├── crawl_one(URL 1)
    │      ├── Fetch HTML
    │      └── Submit parsing to process pool
    │
    ├── crawl_one(URL 2)
    │      ├── Fetch HTML
    │      └── Submit parsing to process pool
    │
    └── crawl_one(URL 3)
           ├── Fetch HTML
           └── Submit parsing to process pool

              ProcessPoolExecutor
                  ├── Worker 1
                  ├── Worker 2
                  ├── Worker 3
                  └── Worker 4
```

- The executor manages the worker processes independently of how many coroutines you create.

## the arrangement
![alt text](image-2.png)
- These are separate operating-system processes.
- Each has its own Python interpreter and memory space.
- The worker processes do not share the main thread. They have their own execution threads, typically a main thread of their own, in which the submitted Python function executes.
- You can also create additional threads inside those worker processes if needed, just as you can in the main process.

## Each process - their own thread
| Process | Execution thread |
| :--- | :--- |
| Main process | Main thread |
| Worker process 1 | Its own main thread |
| Worker process 2 | Its own main thread |
| Worker process 3 | Its own main thread |
| Worker process 4 | Its own main thread |

So, a pool is not itself a process. It is the executor that manages the worker processes.

## the typer CLI pipeline
![alt text](image-3.png)