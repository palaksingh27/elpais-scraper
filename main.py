from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import requests, os, re, time
from collections import Counter

def get_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

def scrape_articles(driver):
    print("Opening El Pais Opinion section...")
    driver.get("https://elpais.com/opinion/")
    time.sleep(6)

    # Accept cookies
    try:
        btns = driver.find_elements(By.TAG_NAME, "button")
        for btn in btns:
            if any(word in btn.text.lower() for word in ["aceptar", "accept", "agree"]):
                btn.click()
                print("✅ Cookie popup accepted.")
                time.sleep(3)
                break
    except:
        print("No cookie popup found.")

    # Scroll to load all articles
    print("Scrolling page to load articles...")
    for _ in range(6):
        driver.execute_script("window.scrollBy(0, 500);")
        time.sleep(0.8)

    # Get all articles using correct class found from debug
    articles = driver.find_elements(By.CSS_SELECTOR, "article.c")
    print(f"Found {len(articles)} articles. Taking first 5...\n")

    results = []
    for i, article in enumerate(articles[:5]):
        try:
            driver.execute_script("arguments[0].scrollIntoView();", article)
            time.sleep(0.3)

            # Get title using correct class c_t
            try:
                title = article.find_element(By.CSS_SELECTOR, "h2.c_t").text.strip()
            except:
                try:
                    title = article.find_element(By.CSS_SELECTOR, "h3.c_t").text.strip()
                except:
                    title = article.find_element(By.TAG_NAME, "h2").text.strip()

            # Get content
            try:
                content = article.find_element(By.CSS_SELECTOR, "p").text.strip()
            except:
                content = "No content available"

            # Get image
            img_saved = False
            try:
                img = article.find_element(By.TAG_NAME, "img")
                img_url = img.get_attribute("src") or img.get_attribute("data-src")
                if img_url and img_url.startswith("http"):
                    save_image(img_url, title)
                    img_saved = True
            except:
                pass

            print(f"--- Article {i+1} ---")
            print(f"Title    : {title}")
            print(f"Content  : {content[:200]}")
            print(f"Image    : {'Saved ✅' if img_saved else 'Not available'}")
            print()

            results.append({"title": title, "content": content})

        except Exception as e:
            print(f"Error on article {i+1}: {e}")
            continue

    return results

def save_image(url, title):
    os.makedirs("images", exist_ok=True)
    safe_name = re.sub(r'[\\/*?:"<>|]', "", title[:40]).replace(" ", "_")
    filename = f"images/{safe_name}.jpg"
    try:
        img_data = requests.get(url, timeout=10).content
        with open(filename, "wb") as f:
            f.write(img_data)
    except Exception as e:
        print(f"Image download error: {e}")

def translate_title(title):
    try:
        encoded = requests.utils.quote(title)
        url = f"https://api.mymemory.translated.net/get?q={encoded}&langpair=es|en"
        res = requests.get(url, timeout=10).json()
        return res["responseData"]["translatedText"]
    except Exception as e:
        print(f"Translation error: {e}")
        return title

def analyze_words(titles):
    all_words = []
    # Common filler words to ignore
    stopwords = {"the", "a", "an", "of", "in", "to", "for", "and", "is", "on", "at", "by"}
    for title in titles:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', title.lower())
        words = [w for w in words if w not in stopwords]
        all_words.extend(words)

    count = Counter(all_words)
    repeated = {w: c for w, c in count.items() if c > 1}

    print("\n=============================")
    print("   Repeated Words Analysis   ")
    print("=============================")
    if repeated:
        for word, cnt in sorted(repeated.items(), key=lambda x: -x[1]):
            print(f"  '{word}' → {cnt} times")
    else:
        print("  No repeated words found across titles.")

if __name__ == "__main__":
    driver = get_driver()
    try:
        articles = scrape_articles(driver)
    finally:
        driver.quit()

    if not articles:
        print("\n❌ No articles scraped. Please check errors above.")
    else:
        print(f"✅ Scraped {len(articles)} articles!\n")
        print("=============================")
        print("      Translated Titles      ")
        print("=============================")
        translated = []
        for a in articles:
            t = translate_title(a["title"])
            translated.append(t)
            print(f"  ES: {a['title']}")
            print(f"  EN: {t}\n")

        analyze_words(translated)
