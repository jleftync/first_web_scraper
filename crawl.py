import aiohttp
import asyncio
import requests
from bs4 import BeautifulSoup, Tag
from urllib.parse import urlsplit, urlunsplit, urljoin, urlparse
from typing import TypedDict

class AsyncCrawler:
    def __init__(self, base_url, max_concurrency, max_pages):
        self.base_url = base_url
        self.base_domain = urlsplit(base_url).netloc
        self.page_data = {}
        self.visited = set()
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None
        self.max_pages = max_pages
        self.should_stop = bool()
        self.all_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop == True:
                return False
            if normalized_url in self.visited:
                return False
            if len(self.visited) >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl")
                return False
            self.visited.add(normalized_url)
            return True

    async def get_html(self, url):
        async with self.session.get(url, headers={"User-Agent": "BootCrawler/1.0"}) as response:        
            if response.status >= 400:
                raise Exception("Error status returned")
            if "text/html" not in response.headers.get("content-type", ""):
                raise Exception("Content type incorrect")
            
            return await response.text() 
    
    async def crawl_page(self, current_url):
        
        if self.should_stop == True:
                return
        if self.base_domain != urlparse(current_url).netloc:
            return
        normalized_url = normalize_url(current_url)
        if not await self.add_page_visit(normalized_url):
            return
        try:
            async with self.semaphore:
                 page_html = await self.get_html(current_url)
        except Exception as e:
            print(f"Error fetching{current_url}")
            return 
        print(f"Trying {current_url}")
        page_data = extract_page_data(page_html, current_url)
        async with self.lock:
            self.page_data[normalized_url] = page_data
        tasks = [asyncio.create_task(self.crawl_page(link)) for link in page_data["outgoing_links"]]
        self.all_tasks.update(tasks)
        try:
            await asyncio.gather(*tasks)
        finally:
            for task in tasks:
                if task.done():
                    self.all_tasks.discard(task)
    
    async def crawl(self, base_url):
        await self.crawl_page(self.base_url)
        return self.page_data

class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]

def normalize_url(full_url):
    split_url = urlsplit(full_url)
    return split_url.netloc + split_url.path

def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    h1 = soup.find("h1")
    h2 = soup.find("h2")
    if h1:
        return soup.find("h1").get_text(strip=True)
    elif h2:
        return soup.find("h2").get_text(strip=True)
    else:
        return ""

def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    p = soup.find("p")
    if p:
        return soup.find("p").get_text(strip=True)
    else:
        return ""


def get_urls_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    href_list  = soup.find_all("a")
    url_list = []
    for href in href_list:
        if not href.get("href"):
            continue  
        url_list.append(urljoin(base_url, href.get("href")))
    return url_list

def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    href_list  = soup.find_all("img")
    url_list = []
    for href in href_list:
        if not href.get("src"):
            continue
        url_list.append(urljoin(base_url, href.get("src")))
    return url_list 
   
def extract_page_data(html: str, page_url: str):
    page_data = PageData(url=page_url, heading=get_heading_from_html(html), first_paragraph=get_first_paragraph_from_html(html), outgoing_links=get_urls_from_html(html, page_url), image_urls=get_images_from_html(html,page_url))
    return page_data

def get_html(url):
    response = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
    if response.status_code >= 400:
        raise Exception("Error status returned")
    if "text/html" not in response.headers.get("content-type"):
        raise Exception("Content type incorrect")
    return response.text

async def crawl_site_async(base_url, max_concurrency, max_pages):
    async with AsyncCrawler(base_url, max_concurrency, max_pages) as crawler:
        return await crawler.crawl(base_url)
