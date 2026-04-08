import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging
import time
from webdriver_manager.chrome import ChromeDriverManager

# --- Configuration ---
# Yahan par apni settings change karein
EXCEL_FILE_PATH = 'data.xlsx'          # Apni Excel file ka naam
WEBSITE_URL = 'file:///D:/Scraping/portal.html' # IMPORTANT: Apne portal.html ka full path yahan daalein
LOGIN_USERNAME = 'testuser'
LOGIN_PASSWORD = 'password123'
LOG_FILE = 'automation.log'

# --- Logging Setup ---
# Logging ko setup karna taaki har cheez record ho
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler() # Console par bhi dikhega
    ]
)

def login(driver, url, username, password):
    """Website par login karta hai."""
    try:
        logging.info(f"Opening website: {url}")
        driver.get(url)

        # Login form ke elements wait karta hai
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, 'username'))
        )
        
        logging.info("Entering login credentials...")
        driver.find_element(By.ID, 'username').send_keys(username)
        driver.find_element(By.ID, 'password').send_keys(password)
        driver.find_element(By.CSS_SELECTOR, '#loginForm button[type="submit"]').click()
        
        # Data entry page ka wait karta hai
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, 'data-entry-page'))
        )
        logging.info("Login successful!")
        return True
    except TimeoutException:
        logging.error("Login failed: Element not found or page took too long to load.")
        return False
    except Exception as e:
        logging.error(f"An unexpected error occurred during login: {e}")
        return False

def fill_and_submit_form(driver, row_data):
    """Form ko data se bharta aur submit karta hai."""
    try:
        logging.info(f"Processing data for: {row_data['FirstName']} {row_data['LastName']}")
        
        # Form fields ko clear karta hai aur naya data fill karta hai
        first_name_field = driver.find_element(By.ID, 'firstName')
        last_name_field = driver.find_element(By.ID, 'lastName')
        email_field = driver.find_element(By.ID, 'email')
        city_field = driver.find_element(By.ID, 'city')

        first_name_field.clear()
        last_name_field.clear()
        email_field.clear()
        city_field.clear()

        first_name_field.send_keys(row_data['FirstName'])
        last_name_field.send_keys(row_data['LastName'])
        email_field.send_keys(row_data['Email'])
        city_field.send_keys(row_data['City'])
        
        # Form submit karta hai
        driver.find_element(By.CSS_SELECTOR, '#dataForm button[type="submit"]').click()
        logging.info(f"Successfully submitted data for {row_data['FirstName']}.")
        
        # Thoda wait karta hai submit message ke liye
        time.sleep(2) 
        
        # Agla entry ke liye form reset karta hai
        driver.find_element(By.ID, 'nextEntryBtn').click()
        
        return True
    except NoSuchElementException as e:
        logging.error(f"Failed to process {row_data['FirstName']}: Form element not found - {e}")
        return False
    except Exception as e:
        logging.error(f"An unexpected error occurred for {row_data['FirstName']}: {e}")
        return False

def main():
    """Main function jo poora process chalata hai."""
    driver = None
    try:
        # Excel file se data padhta hai
        df = pd.read_excel(EXCEL_FILE_PATH)
        logging.info(f"Successfully read {len(df)} rows from {EXCEL_FILE_PATH}")

        # Chrome browser setup karta hai
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service)
        driver.maximize_window()

        # Login karta hai
        if not login(driver, WEBSITE_URL, LOGIN_USERNAME, LOGIN_PASSWORD):
            return # Agar login fail ho jaye toh program ruk jaye

        # Har row ke liye data entry process karta hai
        for index, row in df.iterrows():
            fill_and_submit_form(driver, row)
            time.sleep(3) # Har entry ke beech me thoda delay, server load kam karne ke liye

        logging.info("All data entries have been processed.")

    except FileNotFoundError:
        logging.error(f"Error: The file {EXCEL_FILE_PATH} was not found.")
    except Exception as e:
        logging.error(f"A critical error occurred in the main process: {e}")
    finally:
        # Browser ko band karta hai, chahe process successful ho ya failed
        if driver:
            logging.info("Closing the browser.")
            driver.quit()

if __name__ == "__main__":
    main()