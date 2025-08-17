from fastapi import FastAPI
from scrap import scrape_post
from fff import scrape_post_media

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello World"}

@app.get("/items/{item_id}")
def read_item(item_id: int, q: str = None):
    return {"item_id": item_id, "q": q}

@app.get("/scrape")
def scrape_instagram(url: str):
    result = scrape_post(url)
    return result

# @app.get("/scrape/urls")
# def scrape_instagram(url: str):
#     result = scrape_urls_only(url)
#     return result


@app.get("/scrape/fff")
def scrape_instagram(url: str):
    print(url)
    result = scrape_post_media(url)
    return {"urls": result}
