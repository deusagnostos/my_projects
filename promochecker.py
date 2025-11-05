from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import re
from selenium.common.exceptions import TimeoutException, WebDriverException

def validate_promo(url):
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-infobars")

    # Витягуємо промокод із URL
    match = re.search(r"/p/([A-Za-z0-9]+)", url)
    promo_code = match.group(1) if match else "UNKNOWN"
    print(f"🔗 Перевіряю промокод: {promo_code}")

    try:
        driver = webdriver.Chrome(options=options)
        driver.get(url)
        promo = WebDriverWait(driver, 7).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "p.bonus-promocode-modal__get-text"))
        )
        promo_text = promo.text.strip()
        if re.search(r"(7\s*%|%\s*7)", promo_text):
            print(f"✅ Промокод {promo_code} дійсний (7%) — {promo_text}")
            return {"status": "valid", "promo": promo_code, "text": promo_text}
        else:
            print(f"⚠️ Промокод {promo_code} знайдено, але не 7% — {promo_text}")
            return {"status": "not_7_percent", "promo": promo_code, "text": promo_text}

    except TimeoutException:
        print(f"❌ Промокод {promo_code} не знайдено (Timeout)")
        return {"status": "not_found", "promo": promo_code}

    except WebDriverException as e:
        print(f"💥 Помилка драйвера при перевірці {promo_code}: {e}")
        return {"status": "webdriver_error", "promo": promo_code, "error": str(e)}

    except Exception as e:
        print(f"❌ Невідома помилка при перевірці {promo_code}: {e}")
        return {"status": "error", "promo": promo_code, "error": str(e)}

    finally:
        driver.quit()


def process_sheet(spreadsheet_id, sheet_name):
    scope = ['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
    client = gspread.authorize(creds)
    spreadsheet = client.open_by_key(spreadsheet_id)
    sheet = spreadsheet.worksheet(sheet_name)

    urls = sheet.col_values(3)[1:]
    start_row = 2
    batch_size = 100

    for i in range(0, len(urls), batch_size):
        batch_urls = urls[i:i+batch_size]
        updates = []
        for idx, url in enumerate(batch_urls):
            status = "valid" if validate_promo(url) else "invalid"
            updates.append({
                'range': f'D{start_row + i + idx}',
                'values': [[status]]
            })
        sheet.batch_update(updates, value_input_option="RAW")


if __name__ == "__main__":
    process_sheet("1UlXd0uvTPQMocNYGOv5iCSXomymJFq6Yu-j2oBYyRGI", "Check_link")