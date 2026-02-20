from bs4 import BeautifulSoup

with open("page_source.html", "r", encoding="utf-8") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

print("=== H2 tags ===")
for tag in soup.find_all("h2")[:10]:
    print("  Class:", tag.get("class"), "| Text:", tag.text.strip()[:80])

print("\n=== H3 tags ===")
for tag in soup.find_all("h3")[:10]:
    print("  Class:", tag.get("class"), "| Text:", tag.text.strip()[:80])

print("\n=== Articles ===")
for tag in soup.find_all("article")[:10]:
    print("  Class:", tag.get("class"), "| Text:", tag.text.strip()[:80])

print("\n=== c_h class ===")
for tag in soup.find_all(class_="c_h")[:10]:
    print("  Tag:", tag.name, "| Text:", tag.text.strip()[:80])

print("\n=== _g class ===")
for tag in soup.find_all(class_="_g")[:10]:
    print("  Tag:", tag.name, "| Text:", tag.text.strip()[:80])