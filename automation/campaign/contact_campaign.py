import random
import time

from automation.browser import create_driver
from automation.whatsapp import (
    ensure_whatsapp_login,
    send_whatsapp_message
)

from messaging.template_engine import (
    CampaignType,
    extract_placeholders,
    validate_placeholders,
    generate_message,
    validate_template_columns
)

from utils.excel_reader import read_contacts
from utils.delays import countdown_activity
from utils.logger import log_result

from utils.runtime_state import (
    clear_runtime_state,
    load_runtime_state,
    update_contact_status
)


# def run_campaign(
#     excel_path,
#     template_text,
#     log_callback=None
# ):
def run_contact_campaign(
    excel_path,
    templates,
    log_callback=None,
    progress_callback=None,
    progress_row_callback=None,
    stop_check=None,
    login_required_callback=None
):
    next_break_after = random.randint(5, 10)
    messages_since_break = 0

    def log(message):

        print(message)

        if log_callback:
            log_callback(message)

    # ==========================================
    # DRIVER
    # ==========================================

    # cleanup_profile_locks()
    driver = create_driver()

    ensure_whatsapp_login(driver, login_required_callback)

    # ==========================================
    # TEMPLATE
    # ==========================================

    # template = template_text

    # ==========================================
    # CONTACTS
    # ==========================================

    contacts = read_contacts(
        excel_path
    )

    # ==========================================
    # PLACEHOLDERS
    # ==========================================

    for template in templates:

        placeholders = extract_placeholders(
            template
        )

        valid, error = validate_template_columns(
            placeholders,
            contacts,
            campaign_type=CampaignType.CONTACT
        )

        if not valid:
            raise Exception(error)

    log("\nPlaceholder validation passed.")

    # ==========================================
    # COUNTERS
    # ==========================================

    success_count = 0
    failed_count = 0
    processed = 0
    pending = 0

    total_contacts = len(contacts)

    # ==========================================
    # LOOP
    # ==========================================
    template_pool = templates.copy()

    random.shuffle(
        template_pool
    )

    for index, row in enumerate(contacts, start=1):

        log("\n===================================")
        log(f"Processing {index}/{len(contacts)}")

        if stop_check and stop_check():
            log("\nAutomation stopped by user.")
            break

        number = str(row["number"])

        runtime_state = load_runtime_state()

        existing = runtime_state.get(number)

        if existing:

            existing_status = existing.get(
                "status"
            )

            if existing_status == "SUCCESS":

                log(
                    f"Skipping {number} "
                    "(already successful)"
                )
                log_result(
                    number,
                    row.get("name", ""),
                    "SKIPPED",
                    "Already Successful"
                )
                if progress_row_callback:

                    progress_row_callback(
                        number,
                        "SKIPPED"
                    )
                success_count += 1
                pending = max(0, total_contacts - (success_count + failed_count))
                continue

        # ==========================================
        # VALIDATE PLACEHOLDERS
        # ==========================================

        missing = validate_placeholders(
            placeholders,
            row
        )

        if missing:

            error_message = (
                f"Missing columns: {missing}"
            )

            log(error_message)

            log_result(
                number,
                row.get("name", ""),
                "FAILED",
                error_message
            )
            if progress_row_callback:

                progress_row_callback(
                    number,
                    "FAILED"
                )

            update_contact_status(
                number,
                "FAILED"
            )

            failed_count += 1

            continue

        # ==========================================
        # PROCESSING
        # ==========================================

        update_contact_status(
            number,
            "PROCESSING"
        )

        # ==========================================
        # MESSAGE
        # ==========================================
        if not template_pool:
            template_pool = templates.copy()

            random.shuffle(
                template_pool
            )

        selected_template = (
            template_pool.pop()
        )

        message = generate_message(
            selected_template,
            row
        )

        log("\nGenerated Message:\n")
        log(message)

        # ==========================================
        # SEND
        # ==========================================

        progress_callback(
            processed,
            total_contacts,
            success_count,
            failed_count,
            pending,
            0,
            "Opening Contact"
        )

        # status, e = send_whatsapp_message(
        #     driver,
        #     number,
        #     message,
        #     # use_search_mode=use_search_mode
        # )
        
        status, e = send_whatsapp_message(
            driver,
            number,
            message,
            status_callback=lambda activity, remaining:
                progress_callback(
                    processed,
                    total_contacts,
                    success_count,
                    failed_count,
                    pending,
                    remaining,
                    activity
                )
            if progress_callback else None
        )

        # ==========================================
        # SUCCESS
        # ==========================================

        if status:

            log_result(
                number,
                row.get("name", ""),
                "SUCCESS"
            )
            if progress_row_callback:
                progress_row_callback(
                    number,
                    "SUCCESS"
                )
            update_contact_status(
                number,
                "SUCCESS"
            )

            success_count += 1

            log(f"SUCCESS -> {number}")

        # ==========================================
        # FAILURE
        # ==========================================

        else:

            log_result(
                number,
                row.get("name", ""),
                "FAILED",
                str(e)
            )

            update_contact_status(
                number,
                "FAILED"
            )
            
            if progress_row_callback:

                progress_row_callback(
                    number,
                    "FAILED"
                )

            failed_count += 1

            log(f"FAILED -> {number}")

        processed = (
            success_count +
            failed_count
        )

        pending = max(
            0,
            total_contacts - processed
        )


        # random_delay()
        # delay_seconds = random.randint(15, 45)

        # sleep_with_countdown(
        #     delay_seconds,
        #     progress_callback,
        #     processed,
        #     total_contacts,
        #     success_count,
        #     failed_count,
        #     pending
        # )
        contact_delay = random.randint(5, 10)

        countdown_activity(
            contact_delay,
            "Waiting",
            progress_callback,
            processed,
            total_contacts,
            success_count,
            failed_count,
            pending
        )

        messages_since_break += 1

        if messages_since_break >= next_break_after:

            break_duration = random.choice([
                random.randint(60, 180),    # quick break
                random.randint(180, 420),   # normal break
                random.randint(420, 900)    # long break
            ])

            countdown_activity(
                break_duration,
                "Taking Break",
                progress_callback,
                processed,
                total_contacts,
                success_count,
                failed_count,
                pending
            )

            messages_since_break = 0
            next_break_after = random.randint(5, 10)

    # ==========================================
    # FINAL REPORT
    # ==========================================

    log("\n===================================")
    log("AUTOMATION FINISHED")
    log("===================================")

    log(f"Successful: {success_count}")
    log(f"Failed: {failed_count}")

    # ==========================================
    # CLEANUP
    # ==========================================

    if failed_count == 0:

        log("\nAll messages successful.")
        log("Clearing runtime state...")

        clear_runtime_state()

    else:

        log("\nSome messages failed.")
        log("Runtime preserved.")
    driver.quit()