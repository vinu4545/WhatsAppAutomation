from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pathlib import Path
    
def create_driver():

    profile_path = Path.cwd() / "chrome_profile"

    options = Options()

    options.add_argument(
        f"user-data-dir={profile_path}"
    )

    driver = webdriver.Chrome(options=options)

    driver.maximize_window()

    return driver