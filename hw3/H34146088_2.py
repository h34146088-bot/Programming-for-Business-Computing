from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

driver.get("https://biggo.com.tw/s/switch%E4%B8%BB%E6%A9%9F")

time.sleep(3)
cards = driver.find_elements("class name", "ProductItemListPC_product-content-wrap__fi0kl")
data = []
for card in cards[:20]:
    data.append([
        card.find_element("class name", "ProductItemListPC_product-title__XZPbn").text.strip(),
        card.find_element("class name", "ProductItemListPC_product-price__ETFme").text.strip(),
        card.find_element("class name", "StoreName_store__BpLbL").text.strip(),
    ])
if data:
    df = pd.DataFrame(data, columns=["商品標題", "價格", "來源商家"])
    df.to_excel("switch.xlsx", index=False)
    print(f"抓取{len(data)}筆至switch.xlsx")
else:
    print("未抓取到資料")

driver.quit()
