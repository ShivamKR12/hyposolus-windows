import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from pathlib import Path


def beepbox_to_wav(url, download_dir=None, name=''):
    if download_dir is None:
        download_dir = str((Path(__file__).parent / 'exported_from_beepbox/').resolve())  # Replace with your desired download folder path
        print('download_dir:', download_dir)

    # Configure options for headless mode (optional)
    print('configuring...')
    chrome_options = Options()
    # chrome_options.add_argument("--headless")  # Use headless mode if needed
    # chrome_options.add_argument("--disable-gpu")
    # chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_experimental_option("prefs", {
        "download.default_directory": download_dir,  # Set the download directory
        "download.prompt_for_download": False,  # Disable download prompts
        "download.directory_upgrade": True,  # Automatically overwrite existing files
        "safebrowsing.enabled": True,  # Disable Chrome's built-in safety checks
    })

    # Initialize the WebDriver
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    try:
        # Open the URL
        driver.get(url)
        print('opened url')
        if name:
            print('setting name...')
            input_element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "#beepboxEditorContainer > div > div.settings-area.noSelection.load > div.version-area > div > input[type=text]")
                )
            )
            input_element.clear()  # Clear any existing value
            input_element.send_keys(name)
            print("Input value updated successfully.")
            time.sleep(.2)
        
        # file menu
        menu_div = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "selectContainer.menu.file"))
        )
        menu_div.click()

        print('opening export menu...')
        export_option = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//option[@value='export']")))
        export_option.click()

        export_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CLASS_NAME, "exportButton")))
        export_button.click()
        print("Export button clicked successfully!")

        # Wait for the file to finish downloading
        timeout = 60  # Set a timeout for the download to complete (in seconds)
        end_time = time.time() + timeout
        downloaded = False

        while time.time() < end_time:
            # Check if any files are still downloading (e.g., with ".crdownload" extension)
            if not any(filename.endswith(f"{name}.crdownload") for filename in os.listdir(download_dir)):
                downloaded = True
                break
            time.sleep(.2)  # Wait a bit before checking again

        if downloaded:
            print("Download completed successfully!", download_dir, name)
            driver.quit()
            return True
        else:
            print("Download timed out.")
    finally:
        driver.quit()
        return None


if __name__ == '__main__':
    url = "https://aurysystem.github.io/goldbox/#g4N07Unnamedn100sbk0l00e00t50a7g00j00r3O_U00i0o5T5v0Oud1f0000q0B1820Ia0d230HXzzrrrqiii9998h0E1bdbwp18Fxpdhfgg"
    beepbox_to_wav(url, name='TEST_NAME')