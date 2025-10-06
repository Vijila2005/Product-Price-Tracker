import requests
from bs4 import BeautifulSoup
import csv
import time

# --- Headers to mimic a real browser ---
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept-Language": "en-US,en;q=0.9"
}

# ------------------------------------------------------------
# SCRAPE AMAZON PRICE
# ------------------------------------------------------------
def get_price_amazon(url):
    response = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(response.content, "lxml")

    # Try multiple selectors because Amazon changes often
    price_tag = soup.find("span", {"class": "a-price-whole"})
    if not price_tag:
        price_tag = soup.find("span", {"class": "a-offscreen"})  # fallback

    if price_tag:
        price_text = price_tag.get_text().replace("₹", "").replace(",", "").strip()
        try:
            return float(price_text)
        except ValueError:
            return None
    return None

# ------------------------------------------------------------
# SCRAPE FLIPKART PRICE
# ------------------------------------------------------------
def get_price_flipkart(url):
    response = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(response.content, "lxml")

    price_tag = soup.find("div", {"class": "_30jeq3"})
    if price_tag:
        price_text = price_tag.get_text().replace("₹", "").replace(",", "").strip()
        try:
            return float(price_text)
        except ValueError:
            return None
    return None

# ------------------------------------------------------------
# CHECK PRICE FUNCTION
# ------------------------------------------------------------
def check_price(url, threshold):
    """Check price based on site and print alert if needed."""
    if "amazon" in url:
        price = get_price_amazon(url)
    elif "flipkart" in url:
        price = get_price_flipkart(url)
    else:
        print(f"⚠️ Unsupported site: {url}")
        return

    if price:
        print(f"Current Price: ₹{price} | Threshold: ₹{threshold}")
        if price <= threshold:
            print(f"✅ Price dropped below threshold! 🔔\nProduct: {url}")
        else:
            print("❌ No price drop yet.")
    else:
        print(f"❌ Could not retrieve price for {url} (Page structure may have changed)")

# ------------------------------------------------------------
# MAIN RUN FUNCTION
# ------------------------------------------------------------
def run_tracker():
    """Read CSV file and track prices of all products."""
    try:
        with open("products.csv", newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                url = row['url']
                threshold = float(row['threshold'])
                print(f"\n🔍 Checking: {url}")
                check_price(url, threshold)
                time.sleep(3)  # Pause to avoid blocking
    except FileNotFoundError:
        print("❌ 'products.csv' file not found. Please create it in the same folder.")

# ------------------------------------------------------------
# ENTRY POINT
# ------------------------------------------------------------
if __name__ == "__main__":
    run_tracker()
