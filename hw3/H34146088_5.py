from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.expected_conditions import none_of
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import matplotlib.pyplot as plt
import time

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

driver.get("https://biggo.com.tw/s/switch%E4%B8%BB%E6%A9%9F")

time.sleep(3)

target_name = "任天堂 NS2 Switch 2 2代主機 Switch2 台灣公司貨"

cards = driver.find_elements(By.CLASS_NAME, "ProductItemListPC_product-row__0UVe5")

title_text = None
price_text = None

for card in cards:
    if target_name in card.text:
        title_text = card.find_element(By.CLASS_NAME, "ProductItemListPC_product-title__XZPbn").text
        price_text = card.find_element(By.CLASS_NAME, "ProductItemListPC_product-price__ETFme").text

        btn = card.find_element(
            By.CSS_SELECTOR,
            ".PriceHistory_price-history-button__rqUDo"
        )
        btn.click()

        break

time.sleep(3)

dropdown = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable(
        (By.XPATH, "//*[contains(text(),'最近')]")
    )
)
dropdown.click()

option = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable(
        (By.XPATH, "//*[contains(text(),'最近1年')]")
    )
)
option.click()

price = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located(
        (By.XPATH, "//*[contains(@class,'MaxMinPrice_max-min-price')]")
    )
)

minPrice = price.find_element(
    By.CSS_SELECTOR,
    ".MaxMinPrice_min__Vkazj"
)

maxPrice = price.find_element(
    By.CSS_SELECTOR,
    ".MaxMinPrice_max__mCNh4"
)
time.sleep(3)
history = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located(
        (By.CLASS_NAME, "PCContent_table-container__ia9Ul")
    )
)
rows = history.find_elements("tag name", "tr")
minDate = None
maxDate = None
for row in rows:
    cols = row.find_elements("tag name", "td")
x = []
y = []

for row in rows:
    cols = row.find_elements("tag name", "td")
    if len(cols) >= 2:
        date_text = cols[0].text.strip()
        price_text = cols[1].text.strip()

        if date_text == "現在":
            continue

        clean_price = price_text.split(' ')[0].replace('$', '').replace(',', '')

        try:
            x.append(date_text)
            y.append(int(clean_price))
        except ValueError:
            continue

x.reverse()
y.reverse()

plt.figure(figsize=(12, 6))

plt.bar(x, y, color='skyblue', alpha=0.5, label='Price Bar')

plt.plot(x, y, color='blue', marker='o', linewidth=2, label='Price Trend')

max_price = max(y)
min_price = min(y)
max_idx = y.index(max_price)
min_idx = y.index(min_price)

plt.annotate(f'Max: {max_price}', xy=(max_idx, max_price), xytext=(max_idx, max_price + 1000),
             arrowprops=dict(facecolor='red', shrink=0.05), color='red')

plt.annotate(f'Min: {min_price}', xy=(min_idx, min_price), xytext=(min_idx, min_price - 1500),
             arrowprops=dict(facecolor='green', shrink=0.05), color='green')

plt.title(f"Product Price History: {target_name[:20]}...", fontproperties="Microsoft JhengHei")
plt.xlabel("Date")
plt.ylabel("Price (TWD)")
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()

plt.show()

driver.quit()
