from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

driver.get("https://biggo.com.tw/s/switch%E4%B8%BB%E6%A9%9F")

time.sleep(3)
cards = driver.find_elements("class name", "ProductItemListPC_product-content-wrap__fi0kl")
for card in cards[:5]:
    title = card.find_element("class name", "ProductItemListPC_product-title__XZPbn").text
    price = card.find_element("class name", "ProductItemListPC_product-price__ETFme").text
    print("標題:", title)
    print("價格:", price)
    print("--")

driver.quit()
