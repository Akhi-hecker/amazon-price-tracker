from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import csv
from datetime import datetime
import requests
import os
import json
import random
from dotenv import load_dotenv

# Load secrets from .env
load_dotenv()

# List of User-Agents to rotate
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:90.0) Gecko/20100101 Firefox/90.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36"
]

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email_alert(subject, body):
    sender_email = os.getenv('EMAIL_SENDER')
    sender_password = os.getenv('EMAIL_PASSWORD')
    receiver_email = os.getenv('EMAIL_RECEIVER')

    if not sender_email or not sender_password or not receiver_email:
        print("Error: Email credentials not found in .env file.")
        return

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))

    try:
        # Connect to Gmail's SMTP server
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print(f"Email notification sent to {receiver_email}!")
    except Exception as e:
        print(f"Failed to send email: {e}")

def get_product_price(url):
    options = webdriver.ChromeOptions()
    options.add_argument('--headless') 
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    # Rotate User-Agent
    user_agent = random.choice(USER_AGENTS)
    options.add_argument(f"user-agent={user_agent}")
    
    # Anti-detection
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
    
    # Anti-detection script
    driver.execute_cdp_cmd('Network.setUserAgentOverride', {"userAgent": user_agent})
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    price = None
    try:
        driver.get(url)
        
        # Wait for any of the common price selectors to appear
        selectors = [
            '.a-price .a-offscreen',
            '#priceblock_ourprice',
            '#priceblock_dealprice',
            '#corePriceDisplay_desktop_feature_div .a-offscreen',
            'span.a-offscreen'
        ]
        
        # Helper to find first matching element
        def find_price():
            for selector in selectors:
                try:
                    element = driver.find_element(By.CSS_SELECTOR, selector)
                    if element.is_displayed() or element.get_attribute("textContent"): # Some are hidden but have text
                        return element.get_attribute("textContent")
                except:
                    continue
            return None

        # Wait up to 10 seconds for the body to be loaded, then look for price
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        
        # Give it a moment for dynamic content (sometimes waits on body isn't enough for React/JS rendered prices)
        # But we will use a polling approach with the selectors
        
        # Try to find the price directly
        price_text = find_price()
        
        if not price_text:
            # If not found immediately, wait specifically for the most common one
            try:
                WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".a-offscreen"))
                )
                price_text = find_price()
            except:
                pass # Still not found
                
        price = price_text

    except Exception as e:
        print(f"An error occurred during scraping: {e}")
    finally:
        driver.quit()
        
    return price

def save_price_to_csv(price, url):
    file_exists = os.path.isfile('prices.csv')
    with open('prices.csv', mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(['Timestamp', 'URL', 'Price']) # Add header if new file
        writer.writerow([datetime.now(), url, price])

def clean_price(price_str):
    """Converts a string like '₹1,299.00' to a float 1299.0"""
    try:
        # Remove currency symbol, commas, and whitespace
        clean = price_str.replace('₹', '').replace(',', '').replace('$', '').strip()
        return float(clean)
    except:
        return 0.0

if __name__ == "__main__":
    # 1. Load settings from config.json
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        url = config['url']
        target_price = config['target_price']
    except FileNotFoundError:
        print("Error: config.json file not found.")
        exit()
    except json.JSONDecodeError:
        print("Error: Your config.json has a syntax error (check for extra commas).")
        exit()

    print(f"Checking price for: {url}")
    price_str = get_product_price(url)

    if price_str:
        print(f"Current Price on Site: {price_str}")
        save_price_to_csv(price_str, url)
        
        # 2. Compare Price Logic
        current_price_num = clean_price(price_str)
        
        if current_price_num <= target_price:
            print("Price is within target! Sending alert.")
            subject = f"🚨 Price Drop Alert: ₹{current_price_num}"
            body = (
                f"Target Price: ₹{target_price}\n"
                f"Current Price: {price_str}\n"
                f"Link: {url}\n\n"
                f"Grab it now!"
            )
            send_email_alert(subject, body)
        else:
            print(f"Price is too high (Target: {target_price}). No alert sent.")
            
    else:
        print("Could not retrieve the price.")