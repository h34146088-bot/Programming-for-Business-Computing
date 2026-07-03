from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.expected_conditions import none_of
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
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
    if len(cols) > 0:
        if (cols[1].text == minPrice.text):
            minDate = cols[0].text
        if (cols[1].text == maxPrice.text):
            maxDate = cols[0].text

print("標題:", title_text)
print("目前售價:", price_text)
print("歷史最低價日期:", minDate)
print("歷史最低價價格:", minPrice.text)
print("歷史最高價日期:", maxDate)
print("歷史最高價價格:", maxPrice.text)
