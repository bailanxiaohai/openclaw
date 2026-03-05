# -*- coding: utf-8 -*-
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re
from datetime import datetime
import pandas as pd

def generate_custom_period_urls(start_date, end_date, city="shenyang"):
    urls = []
    current_date = start_date
    while current_date <= end_date:
        yyyymm = current_date.strftime("%Y%m")
        urls.append(f"https://lishi.tianqi.com/{city}/{yyyymm}.html")
        if current_date.month == 12:
            current_date = current_date.replace(year=current_date.year + 1, month=1)
        else:
            current_date = current_date.replace(month=current_date.month + 1)
    return urls

def scrape_month_data(driver, wait, url):
    driver.get(url)
    time.sleep(1.5)

    try:
        thrui = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "ul.thrui")))
    except:
        return []

    try:
        more_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".lishidesc2")))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_btn)
        time.sleep(0.5)
        more_btn.click()
        time.sleep(1.5)
    except:
        pass

    thrui = driver.find_element(By.CSS_SELECTOR, "ul.thrui")
    all_lis = thrui.find_elements(By.TAG_NAME, "li")
    data = []
    for li in all_lis:
        divs = li.find_elements(By.TAG_NAME, "div")
        if len(divs) >= 4:
            date_match = re.search(r"(\d{4}-\d{2}-\d{2})", divs[0].text)
            if not date_match:
                continue
            date = date_match.group(1)
            max_temp = divs[1].text.replace('℃', '').strip()
            min_temp = divs[2].text.replace('℃', '').strip()
            weather = divs[3].text.strip()
            data.append({'日期': date, '最高气温': max_temp, '最低气温': min_temp, '天气': weather})
    return data

if __name__ == "__main__":
    start_date = datetime(2023, 10, 1)
    end_date = datetime(2024, 10, 1)
    urls = generate_custom_period_urls(start_date, end_date, "shenyang")

    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 10)
    all_data = []

    try:
        for url in urls:
            month_data = scrape_month_data(driver, wait, url)
            all_data.extend(month_data)
    finally:
        driver.quit()

    if not all_data:
        exit()

    df = pd.DataFrame(all_data)
    df['日期'] = pd.to_datetime(df['日期'])
    df = df.drop_duplicates(subset=['日期']).sort_values('日期').reset_index(drop=True)
    df.to_csv("shenyang_weather.csv", index=False, encoding="utf-8-sig")

    print("执行完毕：已成功爬取沈阳2023.10-2024.10天气数据并保存至 shenyang_weather.csv 文件")
    
