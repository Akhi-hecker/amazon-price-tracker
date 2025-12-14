# 📈 Amazon Price Tracker with Email Alerts

A robust Python script that automatically tracks product prices on Amazon.in. It uses **Selenium** to handle dynamic page loading and sends instant **Email notifications** when the price drops below your target.

## 🚀 Features

* **Selenium Automation:** Uses a real browser instance (Headless Chrome) to bypass basic static scraping protections.
* **Smart Alerts:** Only sends Email messages when the price hits your specific **Target Price**.
* **Secure:** Email credentials are stored safely in environment variables, not in the code.
* **Data Logging:** Automatically appends price history to a `prices.csv` file.
* **Stealth Mode:** Rotates User-Agents to avoid detection.

## 🛠️ Tech Stack

* **Python 3.x**
* **Selenium** (Browser Automation)
* **BeautifulSoup4** (HTML Parsing)
* **smtplib** (Email Notifications)
* **Python-Dotenv** (Security)

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/amazon-price-tracker.git
    cd amazon-price-tracker
    ```

2.  **Install the required Python libraries:**
    ```bash
    pip install selenium beautifulsoup4 python-dotenv webdriver-manager requests
    ```

## ⚙️ Configuration (Important)

This project uses two configuration files. You must set them up before running the script.

### 1. Setup Secrets (.env)
Rename `.env.template` to `.env` and add your Email details:

```ini
EMAIL_SENDER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
EMAIL_RECEIVER=kallabharath2004@gmail.com
```

> **Note**: For Gmail, you need to generate an **App Password** (not your login password). Go to `Google Account > Security > 2-Step Verification > App passwords`.

### 2. Setup Settings (config.json)
Open the `config.json` file to set the product you want to track and your desired buy price:

```json
{
  "url": "https://www.amazon.in/dp/YOUR_PRODUCT_ID",
  "target_price": 850
}
```

## 🏃 Usage
Run the script manually:

```bash
python price_tracker.py
```

If the current price is lower than your `target_price`, you will receive an Email alert immediately.

## ⚠️ Disclaimer
This project is for educational purposes only. Web scraping may violate Amazon's Terms of Service. Use this tool responsibly.