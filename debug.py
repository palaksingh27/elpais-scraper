from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

driver.get("https://elpais.com/opinion/")
time.sleep(8)  # wait longer

# Accept cookies
try:
    btns = driver.find_elements(By.TAG_NAME, "button")
    for btn in btns:
        if "cept" in btn.text:  # catches Accept, Aceptar, ACEPTAR
            btn.click()
            print(f"Clicked button: {btn.text}")
            time.sleep(3)
            break
except Exception as e:
    print(f"Cookie error: {e}")

# Scroll to load content
for _ in range(8):
    driver.execute_script("window.scrollBy(0, 400);")
    time.sleep(0.8)

# Print ALL elements found
tags_to_check = ["article", "h2", "h3", "h4"]
for tag in tags_to_check:
    elements = driver.find_elements(By.TAG_NAME, tag)
    print(f"\nTag <{tag}>: {len(elements)} found")
    for i, el in enumerate(elements[:5]):
        print(f"  [{i+1}] {el.text[:80]}")

# Also check common El Pais classes
classes_to_check = ["c_a", "b-st", "b-t", "_g", "c_h"]
for cls in classes_to_check:
    elements = driver.find_elements(By.CLASS_NAME, cls)
    print(f"\nClass '.{cls}': {len(elements)} found")

# Save page source for inspection
with open("page_source.html", "w", encoding="utf-8") as f:
    f.write(driver.page_source)
print("\n✅ Page source saved to page_source.html")

driver.quit()