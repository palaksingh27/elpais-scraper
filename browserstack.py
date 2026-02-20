from selenium import webdriver
from selenium.webdriver.common.by import By
from dotenv import load_dotenv
import requests, os, re, time, threading
from collections import Counter

load_dotenv()

BS_USERNAME = os.getenv("BS_USERNAME")
BS_ACCESS_KEY = os.getenv("BS_ACCESS_KEY")
BS_URL = f"https://{BS_USERNAME}:{BS_ACCESS_KEY}@hub.browserstack.com/wd/hub"

# 5 browser combinations (desktop + mobile)
browsers = [
    {
        "browserName": "Chrome",
        "browserVersion": "latest",
        "os": "Windows",
        "osVersion": "11",
        "sessionName": "Chrome Windows 11"
    },
    {
        "browserName": "Firefox",
        "browserVersion": "latest",
        "os": "Windows",
        "osVersion": "10",
        "sessionName": "Firefox Windows 10"
    },
    {
        "browserName": "Safari",
        "browserVersion": "17.0",
        "os": "OS X",
        "osVersion": "Sonoma",
        "sessionName": "Safari MacOS Sonoma"
    },
    {
        "browserName": "Chrome",
        "browserVersion": "latest",
        "os": "OS X",
        "osVersion": "Ventura",
        "sessionName": "Chrome MacOS Ventura"
    },
    {
        # Mobile - Samsung Galaxy
        "browserName": "Chrome",
        "deviceName": "Samsung Galaxy S23",
        "osVersion": "13.0",
        "realMobile": "true",
        "sessionName": "Mobile Samsung Galaxy S23"
    }
]

def get_browserstack_driver(config):
    options = webdriver.ChromeOptions()

    bstack_options = {
        "userName": BS_USERNAME,
        "accessKey": BS_ACCESS_KEY,
        "projectName": "ElPais Scraper",
        "buildName": "Assignment Build 1",
        "sessionName": config.get("sessionName", "Test Session"),
        "debug": True,
        "consoleLogs": "info",
        "networkLogs": True
    }

    # Add OS options if not mobile
    if "deviceName" in config:
        bstack_options["deviceName"] = config["deviceName"]
        bstack_options["osVersion"] = config["osVersion"]
        bstack_options["realMobile"] = config["realMobile"]
    else:
        bstack_options["os"] = config["os"]
        bstack_options["osVersion"] = config["osVersion"]

    options.set_capability("browserName", config["browserName"])

    if "browserVersion" in config and "deviceName" not in config:
        options.set_capability("browserVersion", config["browserVersion"])

    options.set_capability("bstack:options", bstack_options)

    driver = webdriver.Remote(
        command_executor=BS_URL,
        options=options
    )
    return driver

def scrape_articles(driver):
    driver.get("https://elpais.com/opinion/")
    time.sleep(6)

    # Accept cookies
    try:
        btns = driver.find_elements(By.TAG_NAME, "button")
        for btn in btns:
            if any(word in btn.text.lower() for word in ["aceptar", "accept", "agree"]):
                btn.click()
                time.sleep(3)
                break
    except:
        pass

    # Scroll to load articles
    for _ in range(6):
        driver.execute_script("window.scrollBy(0, 500);")
        time.sleep(0.8)

    articles = driver.find_elements(By.CSS_SELECTOR, "article.c")

    results = []
    for i, article in enumerate(articles[:5]):
        try:
            try:
                title = article.find_element(By.CSS_SELECTOR, "h2.c_t").text.strip()
            except:
                try:
                    title = article.find_element(By.CSS_SELECTOR, "h3.c_t").text.strip()
                except:
                    title = article.find_element(By.TAG_NAME, "h2").text.strip()

            try:
                content = article.find_element(By.CSS_SELECTOR, "p").text.strip()
            except:
                content = "No content available"

            results.append({"title": title, "content": content})

        except Exception as e:
            continue

    return results

def translate_title(title):
    try:
        encoded = requests.utils.quote(title)
        url = f"https://api.mymemory.translated.net/get?q={encoded}&langpair=es|en"
        res = requests.get(url, timeout=10).json()
        return res["responseData"]["translatedText"]
    except:
        return title

def analyze_words(titles):
    all_words = []
    stopwords = {"the", "a", "an", "of", "in", "to", "for", "and", "is", "on", "at", "by"}
    for title in titles:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', title.lower())
        words = [w for w in words if w not in stopwords]
        all_words.extend(words)
    count = Counter(all_words)
    return {w: c for w, c in count.items() if c > 1}

def run_test(config):
    session = config["sessionName"]
    print(f"\n🚀 Starting: {session}")
    driver = None
    try:
        driver = get_browserstack_driver(config)
        articles = scrape_articles(driver)

        print(f"\n✅ [{session}] Scraped {len(articles)} articles")
        for i, a in enumerate(articles):
            print(f"  [{session}] Article {i+1}: {a['title']}")

        translated = [translate_title(a["title"]) for a in articles]

        print(f"\n  [{session}] Translated Titles:")
        for es, en in zip([a["title"] for a in articles], translated):
            print(f"    ES: {es}")
            print(f"    EN: {en}")

        repeated = analyze_words(translated)
        print(f"\n  [{session}] Repeated Words: {repeated if repeated else 'None found'}")

        # Mark test as passed on BrowserStack
        driver.execute_script('browserstack_executor: {"action": "setSessionStatus", "arguments": {"status":"passed", "reason": "Articles scraped successfully"}}')

    except Exception as e:
        print(f"❌ [{session}] Error: {e}")
        if driver:
            driver.execute_script(f'browserstack_executor: {{"action": "setSessionStatus", "arguments": {{"status":"failed", "reason": "{str(e)[:50]}"}}}}')
    finally:
        if driver:
            driver.quit()
            print(f"🏁 [{session}] Session closed.")

if __name__ == "__main__":
    print("=" * 50)
    print("  BrowserStack Parallel Test - El Pais Scraper")
    print("=" * 50)
    print(f"Running on 5 browsers in parallel...\n")

    threads = []
    for config in browsers:
        t = threading.Thread(target=run_test, args=(config,))
        threads.append(t)
        t.start()
        time.sleep(2)  # small delay between thread starts

    for t in threads:
        t.join()

    print("\n" + "=" * 50)
    print("  ✅ All BrowserStack tests completed!")
    print("  👉 View results at: https://automate.browserstack.com")
    print("=" * 50)
