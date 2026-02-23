# actions_web.py
from browser_engine import EdgeEngine
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import time

def deep_research(query: str, client) -> str:
    driver = EdgeEngine.get_driver()
    wait = WebDriverWait(driver, 10)
    collected = []

    # Sites that are mostly ads/garbage, skip them
    SKIP_DOMAINS = ["pinterest.com", "quora.com", "reddit.com", "amazon.com"]

    def scrape_page(url):
        try:
            print(f"--- Visiting: {url} ---")
            driver.get(url)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(1)

            # Try to get the main content area first, fall back to full body
            content = ""
            for selector in ["article", "main", ".content", "#content", "body"]:
                try:
                    el = driver.find_element(By.CSS_SELECTOR, selector)
                    content = el.text
                    if len(content) > 300:  # good enough content found
                        break
                except:
                    continue

            if content:
                collected.append(f"Source: {url}\n{content[:3000]}")

        except Exception as e:
            print(f"--- Skipped {url}: {e} ---")

    try:
        # Grab top 6 results from DDG
        driver.get(f"https://duckduckgo.com/html/?q={query}")
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "a.result__a")))

        links = []
        anchors = driver.find_elements(By.CSS_SELECTOR, "a.result__a")
        for a in anchors:
            href = a.get_attribute("href")
            if not href or not href.startswith("http"):
                continue
            if any(skip in href for skip in SKIP_DOMAINS):
                print(f"--- Skipping {href} ---")
                continue
            links.append(href)
            if len(links) >= 6:
                break

        if not links:
            return "No search results found."

        for link in links:
            scrape_page(link)

        if not collected:
            return "Could not extract content from any pages."

        raw_data = "\n\n---\n\n".join(collected)

        synthesis = client.chat.completions.create(
            model="llama3.1",
            messages=[
                {"role": "system", "content": "You are a research assistant. Synthesize the following scraped web content into a clear, helpful, well-organized answer. Be specific and detailed. Cite sources where relevant."},
                {"role": "user", "content": f"Query: {query}\n\nScraped Content:\n{raw_data[:10000]}"}
            ]
        )

        return synthesis.choices[0].message.content

    except Exception as e:
        return f"Error during deep research: {e}"