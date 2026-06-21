from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

import random
import time
import pyperclip

# from utils.delays import countdown_activity


def ensure_whatsapp_login(
    driver,
    login_required_callback=None
):

    try:
        print("\nOpening WhatsApp Web...")
        driver.get("https://web.whatsapp.com")
        print("Checking login state...")
        WebDriverWait(driver, 30).until(
            lambda d:
            d.find_elements(By.CSS_SELECTOR, 'canvas[aria-label="Scan this QR code to link a device!"]')
            or
            d.find_elements(By.CSS_SELECTOR, 'header[data-testid="chatlist-header"]')
        )

        qr_exists = driver.find_elements(
            By.CSS_SELECTOR,
            'canvas[aria-label="Scan this QR code to link a device!"]'
        )

        if qr_exists:
            print("\nWhatsApp login required.")
            print("Please scan the QR code.")
            # input("\nPress ENTER after scanning QR...")
            if login_required_callback:
                login_required_callback()

            WebDriverWait(driver, 120).until_not(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, 'canvas[aria-label="Scan this QR code to link a device!"]')
                )
            )

            WebDriverWait(driver, 150).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, 'header[data-testid="chatlist-header"]')
                )
            )

            print("Login successful!")
        else:
            print("Already logged in.")

    except Exception as e:
        # driver.quit()
        if login_required_callback:
            login_required_callback()
        # raise Exception("Unable to determine WhatsApp login state.")


def clear_textbox(driver, element):
    ActionChains(driver).key_down(Keys.CONTROL).send_keys("a").key_up(Keys.CONTROL).perform()

    time.sleep(random.uniform(0.2, 0.5))

    element.send_keys(Keys.BACKSPACE)

    time.sleep(random.uniform(0.3, 0.8))


def human_type(driver, element, text, min_pause=0.01, max_pause=0.05):
    current_chunk = ""

    def flush_chunk():
        nonlocal current_chunk

        if not current_chunk:
            return

        element.send_keys(current_chunk)
        # for char in current_chunk:
        #     element.send_keys(char)
            # time.sleep(random.uniform(min_pause, max_pause))
        current_chunk = ""

        time.sleep(random.uniform(min_pause, max_pause))

    for char in text:
        if char == "\n":
            flush_chunk()

            ActionChains(driver).key_down(Keys.SHIFT).send_keys(Keys.ENTER).key_up(Keys.SHIFT).perform()

            time.sleep(random.uniform(min_pause, max_pause))
            continue

        if ord(char) < 128:
            current_chunk += char

            if len(current_chunk) >= random.randint(4, 10):
                flush_chunk()
        else:
            flush_chunk()

            pyperclip.copy(char)

            ActionChains(driver).key_down(Keys.CONTROL).send_keys("v").key_up(Keys.CONTROL).perform()

            time.sleep(random.uniform(min_pause, max_pause))

    flush_chunk()


def wait_until_loading_finishes(driver):
    try:
        print("Detected loading state...")
        print("Waiting for progress bar to disappear...")

        WebDriverWait(driver, 60).until_not(
            EC.presence_of_element_located((By.TAG_NAME, "progress"))
        )

        print("Loading completed")
        return True

    except Exception as e:
        print("Loading wait timeout")
        print(e)
        return False


def open_chat_by_search(driver, chat_name):
    try:
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'header[data-testid="chatlist-header"]'))
        )

        search_box = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[data-tab="3"]'))
        )

        search_box.click()
        clear_textbox(driver, search_box)
        human_type(driver, search_box, chat_name)

        time.sleep(2)

        results = driver.find_elements(By.CSS_SELECTOR, '[data-testid="cell-frame-container"]')

        if not results:
            print(f"Search failed for: {chat_name}")
            return False

        results[0].click()

        time.sleep(2)

        print(f"Found contact: {chat_name}")
        return True

    except Exception as e:
        print(f"Search error: {e}")
        return False

def get_message_textbox(driver):
    return WebDriverWait(driver, 30).until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, 'div[data-testid="conversation-compose-box-input"]')
        )
    )


def type_and_send_message(driver, textbox, message, status_callback=None):
    textbox.click()

    time.sleep(random.uniform(0.5, 1))

    clear_textbox(driver, textbox)
    # Simulate reading previous messages
    # reading_delay = random.randint(5, 10)
    # time.sleep(reading_delay)
    reading_delay = random.randint(5, 10)

    countdown(reading_delay, "Reading Chat", status_callback)
    
    if status_callback:
        status_callback("Typing Message", 0)
    human_type(driver, textbox, message, 0.05, 0.1)

    if status_callback:
        status_callback("Sending Message", 0)
    # time.sleep(random.uniform(1, 2))
    textbox.send_keys(Keys.ENTER)


def send_whatsapp_message(driver, number, message, retries=1, status_callback=None):
    error_trace = None

    for attempt in range(1, retries + 1):
        try:
            print(f"\nOpening chat for: {number}")
            print(f"Attempt {attempt}/{retries}")
            print(f"Searching for: {number}")

            chat_opened = open_chat_by_search(driver, number)

            if not chat_opened:
                print(f"Using URL fallback for: {number}")
                driver.get(f"https://web.whatsapp.com/send?phone=91{number}")

            textbox = get_message_textbox(driver)

            print("Chat loaded successfully")

            type_and_send_message(driver, textbox, message, status_callback)

            if attempt == retries:
                wait_until_loading_finishes(driver)

            time.sleep(random.randint(3, 6))

            textbox.send_keys(Keys.ENTER)

            print(f"Message sent to {number}")
            return True, None

        except Exception as e:
            error_trace = str(e)

            print(f"\nAttempt {attempt} failed")
            print(f"Error: {e}")

            time.sleep(random.randint(3, 6))

    print(f"\nFailed permanently for {number}")
    return False, error_trace


def send_group_message(driver, group_name, message, status_callback=None):
    try:
        if not open_chat_by_search(driver, group_name):
            return False, f"Group not found: {group_name}"

        textbox = get_message_textbox(driver)
        # Simulate reading previous messages
        # reading_delay = random.uniform(5, 10)
        # print(f"Reading chat for {reading_delay:.1f}s...")
        # time.sleep(reading_delay)
        type_and_send_message(driver, textbox, message, status_callback)

        return True, None

    except Exception as e:
        return False, e

def countdown(
    seconds,
    activity,
    callback=None
):
    for remaining in range(seconds, 0, -1):

        if callback:
            callback(
                activity,
                remaining
            )

        time.sleep(1)

    if callback:
        callback(
            activity,
            0
        )