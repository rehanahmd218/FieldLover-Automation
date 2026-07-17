from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep
import json
import smtplib
import sys
from selenium.webdriver import ActionChains
import logging
import os
import random


log_file = "script_log.txt"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)


# Override the print function
def print(*args, **kwargs):
    logging.info(" ".join(map(str, args)))


ALL_DONE_FIELDS = []
# Load configuration from JSON file
with open('config.json', 'r') as file:
    config = json.load(file)


def write_to_txt_fields_done(field_name):
    with open("Done_Fields.txt", 'a', encoding="utf-8") as file:
        file.write(field_name.strip())
        file.write('\n')


if not os.path.exists("Done_Fields.txt"):
    write_to_txt_fields_done("")

with open("Done_Fields.txt", 'r', encoding="utf-8") as file:
    ALL_DONE_FIELDS = file.readlines()
    ALL_DONE_FIELDS = [item.strip() for item in ALL_DONE_FIELDS]


LOGIN_EMAIL = config['Login_Email']
LOGIN_PASSWORD = config['Login_Password']
SENDER_EMAIL = config['Sender_Email']
SENDER_PASSWORD = config['Sender_Password']
RECIEVER_EMAIL = config['Reciver_Email']
WAIT_TIME_BETWEEN_MSG = config['Time_To_Wait_After_Each_Msg']
WAIT_TIME_AFTER_BATCH = config['Time_To_Wait_After_Each_Page']
START_DATE = config['Start_Date']
END_DATE = config['End_Date']
SEARCH_KEYWORD = config['Search_Keyword']
MESSAGE = config['Message']
RETRIES = 3


def send_email(msg):
    try:
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(from_addr=SENDER_EMAIL,
                        to_addrs=RECIEVER_EMAIL, msg=msg)
        server.quit()
        print(f"Email sent")
    except Exception as e:
        print(f"Failed to send email: {e}")


def wait_for_element(driver, by, value, timeout=6, element_name="Element"):
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
        print(f"{element_name} found: {value}")
        return element
    except Exception as e:
        print(f'{element_name} not Found')
        return None


def click_element(driver, element, element_name='Element'):
    if not element:
        print(f"{element_name} Not Found")
        return False
    try:
        element.click()
        print(f"{element_name} clicked using Selenium")
        return True
    except Exception as e:
        print(f"{element_name} Not Clickable by Selenium")
    try:

        element.send_keys(Keys.ENTER)
        print(f"{element_name} clicked using ENTER key")
        return True

    except Exception as e:
        print(f"{element_name} Not Clickable by Enter Key")
    try:
        ActionChains(driver).click(element).perform()
        print(f"{element_name} clicked using Action Chains")
        return True
    except Exception as e:
        print(f"{element_name} Not Clickable by Action Chains")
    try:
        driver.execute_script("arguments[0].click();", element)
        print(f"{element_name} clicked using Javascript")
        return True
    except Exception as e:
        print(f"{element_name} Not Clickable by Javascript")
    return False


def wait_for_document_ready(driver, timeout=30):
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script('return document.readyState') == 'complete'
    )


def get_all_elements(driver, by, value, timeout=5, elements_name="Outer Divs"):
    try:
        elements = WebDriverWait(driver, timeout).until(
            EC.presence_of_all_elements_located((by, value))
        )
        print(f"Elements Found: {elements_name}")
        return elements
    except Exception as e:
        print(f"All Elements Not Found")
        return None


def send_text_to_element(driver, element, text_value, element_name="Element"):
    if not element:
        print(f"{element_name} Not Found")
        return False
    click_element(driver, element, element_name)
    try:
        element.send_keys(text_value)
        print("Text Sent to Element")
        return True
    except Exception as e:
        print("Text Not Sent to Element")

    try:
        driver.execute_script(f'arguments[0].value={text_value}', element)
        print("Text Sent to Element using Javascript")
        return True
    except Exception as e:
        print("Text Not Sent to Element using Javascript")

    try:
        click_element(driver, element)
        import pyperclip
        pyperclip.copy(text_value)
        action = ActionChains(driver)
        action.key_down(Keys.CONTROL).send_keys(
            'v').key_up(Keys.CONTROL).perform()
        print("Text Sent to Element using Action Chains")
        return True

    except Exception as e:
        print("Text Not Sent to Element using Action Chains")

    try:
        driver.execute_script(f'arguments[0].innerText={text_value}', element)
        print("Text Sent to Element using Javascript")
        return True
    except Exception as e:
        print("Text Not Sent to Element using Javascript")

    return False


def login_account(driver):
    # Find the username and password fields
    username_field = wait_for_element(
        driver, By.CSS_SELECTOR, 'input[id="Email"]', element_name='Username Field')
    password_field = wait_for_element(
        driver, By.CSS_SELECTOR, 'input[id="Password"]', element_name='Password Field')
    login_button = wait_for_element(
        driver, By.CSS_SELECTOR, 'input[value="Log in"]', element_name='Login Button')
    if not username_field or not password_field or not login_button:
        print("Fields Not Found")
        return False

    # Aggregate all steps into a single logical operation
    steps = [
        send_text_to_element(driver, username_field, LOGIN_EMAIL),
        sleep(2) or send_text_to_element(
            driver, password_field, LOGIN_PASSWORD),
        sleep(2) or click_element(
            driver, login_button, element_name='Login Button'),
    ]
    # Use all() to check if all steps returned True
    if all(steps):
        print("Login process completed successfully")
        return True
    else:
        print("Login process failed")
        return False


def search_on_site(driver):
    search_bars = get_all_elements(
        driver, By.CSS_SELECTOR, 'input[id="GoogleTypeaheadBasicSearchFormField"]', elements_name='Search Bars')
    if not search_bars:
        print("Search Bars Not Found")
        return False
    if len(search_bars) > 1:
        search_bar = search_bars[1]
    else:
        search_bar = search_bars[0]

    if send_text_to_element(driver, search_bar, element_name='Search Bar', text_value=SEARCH_KEYWORD):
        print("Search Keyword Sent")
        ActionChains(driver).send_keys(Keys.ENTER).perform()
        return True
    else:
        print("Search Keyword Not Sent")
        return False


def send_message(driver):
    driver.switch_to.window(driver.window_handles[-1])

    start_date_element = wait_for_element(
        driver, By.CSS_SELECTOR, 'input[ng-model="BookinngDates.From"]', element_name='Start Date Element')
    end_date_element = wait_for_element(
        driver, By.CSS_SELECTOR, 'input[ng-model="BookinngDates.To"]', element_name='End Date Element')
    comment_element = wait_for_element(
        driver, By.CSS_SELECTOR, 'textarea[id="FieldBookingComment"]', element_name='Comment Element')
    book_button = wait_for_element(
        driver, By.CSS_SELECTOR, 'button[class="btn pink-background-color booking-form-button-border"]', element_name='Book Button')

    if not start_date_element or not end_date_element or not comment_element or not book_button:
        print("Fields Not Found")
        return False

    steps = [
        send_text_to_element(driver, start_date_element,
                             element_name='Start Date Element', text_value=START_DATE),
        sleep(1.5) or send_text_to_element(driver, end_date_element,
                                           element_name='End Date Element', text_value=END_DATE),
        sleep(1.5) or send_text_to_element(driver, comment_element,
                                           element_name='Comment Element', text_value=MESSAGE),
        sleep(2) or click_element(
            driver, book_button, element_name='Book Button')
    ]

    if all(steps):
        print("Message Sent")
        sleep(4)
        wait_for_document_ready(driver)
        return True


def monitor_and_close_external_links(driver):
    # Get all window handles
    window_handles = driver.window_handles
    main_window_url = window_handles[0]
    for handle in window_handles:
        driver.switch_to.window(handle)
        current_url = driver.current_url
        # Check if the current URL is not part of the expected domain
        if "field/details/" in current_url or "field-booking/list-messages" in current_url:
            print(f"External link detected: {current_url}")
            driver.close()

        # Switch back to the main window
    driver.switch_to.window(main_window_url)


def perform_action_on_single_field(driver, field_anchor):
    try:
        field_name = field_anchor.text
    except Exception as e:
        field_name = ""
        print("Field Name Not Found")
        return False  # False == Continue Loop
    print(f"Field Name: {field_name}")
    if field_name.strip() in ALL_DONE_FIELDS:
        print(f"Field {field_name} Already Done")
        return False
    is_field_clicked = False
    sleep(2)
    try:
        driver.execute_script(
            "window.open(arguments[0].href, '_blank');", field_anchor)
        print(f"Field {field_name} Clicked by Javascript")
        is_field_clicked = True
    except Exception as e:
        print("Field Not Clicked by Javascript")

    if not is_field_clicked:
        try:
            ActionChains(driver).key_down(Keys.CONTROL).click(
                field_name).key_up(Keys.CONTROL).perform()
            print(f"Field {field_name} Clicked by Action Chains")
            is_field_clicked = True
        except Exception as e:
            print("Field Not Clicked by Action Chains")
            return False

    wait_for_document_ready(driver)
    print("Document Ready")
    if send_message(driver):
        print("Message Sent")
        write_to_txt_fields_done(field_name)
        time_to_wait = random.randint(
            int(WAIT_TIME_BETWEEN_MSG//1.1), int(WAIT_TIME_BETWEEN_MSG*1.1))
        print(f"Waiting for {time_to_wait} secs After Sending Message")
        sleep(time_to_wait)
        return True
    return True


def start_main_process(driver):
    # Wait for the document to be ready
    wait_for_document_ready(driver)
    # Check if the user is already logged in
    retries = RETRIES
    while (not login_account(driver) and retries > 0):
        print("Login failed")
        retries -= 1
    if retries == 0:
        print(f"Login Failed After {RETRIES} retries")
        send_email("Login Failed")
        sys.exit(1)

    print("Login Successful")
    print("Waiting For 3 Seconds")
    sleep(3)

    if len(SEARCH_KEYWORD) > 0:
        if not search_on_site(driver):
            send_email("Search Keyword Not Sent")
            sys.exit(1)
    else:
        all_fields_anchor_element = wait_for_element(
            driver, By.CSS_SELECTOR, 'div.footer-content a[href="/field/list"]', element_name='All Fields Anchor Element')
        if all_fields_anchor_element and all_fields_anchor_element.text.lower() == 'all fields for rent':
            if not click_element(driver, all_fields_anchor_element, element_name='All Fields Anchor Element'):
                print("All Fields Anchor Element Not Clicked")
                send_email("All Fields Rent Element Not Clicked")
                sys.exit(1)
        else:
            print("All Fields Anchor Element Not Found")
            send_email("All Fields Anchor Element Not Found")
            sys.exit(1)
    print("Waiting for Document to be Ready")
    wait_for_document_ready(driver)
    sleep(2)
    print("Document Ready")
    is_fields_ended = True
    page_to_start = 1
    while is_fields_ended:
        was_msg_sent = False
        page_url = driver.current_url
        # Get all the Elements
        all_field_anchors = get_all_elements(
            driver, By.CSS_SELECTOR, 'a.private-color', elements_name='Field Anchors')
        if not all_field_anchors:
            print("Field Anchors Not Found")
            send_email("Field Anchors Not Found")
            sys.exit(1)

        print("Field Anchors Found")
        print(f"Number of Fields {len(all_field_anchors)}")

        for field_anchor in all_field_anchors:
            if perform_action_on_single_field(driver, field_anchor):
                was_msg_sent = True
                monitor_and_close_external_links(driver)
            else:
                continue
        if was_msg_sent:
            time_to_wait = random.randint(
                int(WAIT_TIME_AFTER_BATCH//1.1), int(WAIT_TIME_AFTER_BATCH*1.1))
            print(f"Waiting for {time_to_wait} secs After Batch")
            sleep(time_to_wait)
        sleep(5)
        driver.get(page_url.replace(
            f"Page={page_to_start}", f"Page={page_to_start+1}"))
        page_to_start += 1
        wait_for_document_ready(driver)
        alert_text = wait_for_element(
            driver, By.CSS_SELECTOR, 'div[class="alert alert-info"] p', element_name='Alert Button')
        if alert_text:
            alert_text = alert_text.text
            if "There are currently no fields that match this search term" in alert_text:
                is_fields_ended = False
                print("All Fields Ended")
                send_email("All Fields Ended")
                break
        print("Fields Not Ended")


if __name__ == "__main__":
    # Initialize the Chrome driver
    print('Bot Started')
    options = webdriver.ChromeOptions()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    driver.get('https://fieldlover.com/login')
    print("Opened Chrome and Searched for The Site")
    start_main_process(driver)
