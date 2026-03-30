import json
import time
from playwright.sync_api import sync_playwright
import csv
import re

# Load names from JSON
#with open("names.json", "r") as f:
#    names = json.load(f)

# Load people from CSV
names = []
with open('names.csv', newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        names.append(row)

# extract results from page
def extract_offenders(page):
    items = page.query_selector_all("ul.list-group li.list-group-item")
    
    offenders = []
    for item in items:
        link = item.query_selector("a")
        if not link:
            continue
        
        # Extract name and address from text
        text = link.inner_text().strip()
        parts = [p.strip() for p in text.split("\n") if p.strip()]
        name = parts[0] if len(parts) > 0 else ""
        address = parts[1] if len(parts) > 1 else ""
        
        # Extract offender ID from onclick attribute
        onclick = link.get_attribute("onclick") or ""
        match = re.search(r'goToOffender\("([^"]+)"', onclick)
        offender_id = match.group(1) if match else ""
        
        offenders.append({
            "name": name,
            "address": address,
            "offender_id": offender_id
        })
    
    return offenders

# Main function to run the script
def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        #page = browser.new_page()

        for entry in names:
            page = browser.new_page()
            first = entry["first"]
            last = entry["last"]

            print(f"Searching: {first} {last}")

            time.sleep(3)
            # Go to the site
            page.goto("https://www.familywatchdog.us")
            time.sleep(10)  # wait for page to load

            # accept cookies if prompted
            page.click("button.lcc-button.js-lcc-accept")

            # Click the Name Search tab
            page.click('a[data-bs-toggle="tab"][href="#tabs-1-2"]')
            time.sleep(1)

            #input("Press Enter to continue...")
            #print("Continuing execution...")


            page.fill('#feedback-3-first-name', first)
            page.fill('#feedback-3-last-name', last)

            # Submit
            time.sleep(1)
            page.click('form[action="search/name"] button[type="submit"]')

            # Wait for results
            time.sleep(5)

            # Scrape offenders
            offenders = extract_offenders(page)

            # Save to CSV
            filename = f"offenders_{first}_{last}.csv"
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["name", "address", "offender_id"])
                writer.writeheader()
                writer.writerows(offenders)
    
            print(f"Saved {len(offenders)} records to {filename}")
    

            # Pause until user presses Enter
            time.sleep(1)

            page.close()
            #input("Press Enter to continue...")
            #print("Continuing execution...")

            #browser.close()

if __name__ == "__main__":
    run()


