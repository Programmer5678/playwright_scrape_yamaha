from playwright.sync_api import sync_playwright
from dotenv import load_dotenv
import os
from io import BytesIO
import img2pdf


def get_session_cookies():
    load_dotenv()
    s1 = "PHPSESSID"
    s2 = "CAKEPHP"
    return { s1 : os.getenv(s1), s2 : os.getenv(s2) }

def cookies_to_add(cookies, url):
    res = []
    for name, value in cookies.items():
        res.append({
            "name": name,
            "value": value,
            "url": url
        })
    return res

# Pages are 1 to 475 — IDs are #animation0-1, #animation0-2, ...
def get_id(page_num):
    return f"#animation0-{page_num}"

def screenshot_selector(page, selector, page_num):
    el = page.locator(selector)
    el.wait_for(state="visible",  timeout=60000)
    
    el.screenshot(path=f"p{page_num}.png")
    
    with open(f"p{page_num}.html", "w", encoding="utf-8") as f:
        f.write(page.evaluate("() => document.documentElement.outerHTML"))
    
    return BytesIO(el.screenshot())

def screenshot_all_pages(page, nextPageButtonEl):
    
    res = []
    
    NUM_PAGES = 475
    for page_num in range(1, NUM_PAGES + 1):
        
        # If page_num is EVEN → click to advance 2 pages
        if page_num % 2 == 0 :
            nextPageButtonEl.click()
            
            
        print(f"Capturing page {page_num}...")
        res.append( screenshot_selector(page, get_id(page_num), page_num ) )
        
    return res
        
def create_manual(images):
    with open("manual.pdf", "wb") as f:
        f.write(img2pdf.convert(images))
    

def main():
    LINK = 'https://yamahapubs.com/ebook/LIT-11616-33-24/'

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            device_scale_factor=3
        )
        context.add_cookies(
            cookies_to_add(get_session_cookies(), "https://yamahapubs.com")
        )

        page = context.new_page()
        
        page.add_style_tag(content="""
            *,
            *::before,
            *::after {
                transition: none !important;
                animation: none !important;
            }
        """)
        
        page.goto(LINK)
        # page.wait_for_timeout(500000)  # wait for viewer to load

        nextPageButtonEl = page.locator(".flip_button_right")

        images = screenshot_all_pages(page, nextPageButtonEl)
        
        create_manual(images)

        page.wait_for_timeout(30000)  # keep window open for inspection

main()
