from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import time

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)
min = 11000
max = 17000
driver.get(
    "https://biggo.com.tw/s/switch%E4%B8%BB%E6%A9%9F?price=11000-17000 "
)

time.sleep(5)

try:
    for i in range(3):

        # 重新抓 buttons
        buttons = driver.find_elements(
            By.CSS_SELECTOR,
            ".ButtonGroup_button-group-item__pzJrF"
        )

        price_btn = None

        for btn in buttons:

            text = btn.text.strip()

            if (
                    "價格排序" in text
                    or "高到低" in text
                    or "低到高" in text
            ):
                price_btn = btn
                break

        if price_btn is None:
            print("找不到價格排序按鈕")
            break

        current_text = price_btn.text.strip()

        # print("目前排序:", current_text)

        # 已經是高到低
        if current_text == "高到低":
            # print("已切換成 高到低")
            break

        # click 切換
        price_btn.click()

        time.sleep(3)
except:
    pass

price_elements = driver.find_elements(By.CSS_SELECTOR, "div[class*='product-price']")

count = 0
total = 0

for element in price_elements:
    price_str = element.text
    clean_price = price_str.replace('$', '').replace(',', '').strip()

    if clean_price.isdigit():
        price_val = int(clean_price)
        total += price_val
        count += 1

print(f"篩選價格區間：{min} ~ {max}")
print("商品總數:", count)

if count > 0:
    print("平均價格:", round(total / count, 2))
else:
    print("找不到符合區間的商品")

driver.quit()
