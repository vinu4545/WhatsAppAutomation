# from automation.browser import create_driver

# from automation.whatsapp import (
#     ensure_whatsapp_login,
#     send_group_message
# )

# from messaging.template_engine import (
#     CampaignType,
#     extract_placeholders,
#     validate_template_columns,
#     validate_placeholders,
#     generate_message
# )

# from utils.excel_reader import (
#     read_groups
# )

# from utils.logger import (
#     log_result
# )

# from utils.runtime_state import (
#     clear_runtime_state,
#     load_runtime_state,
#     update_contact_status
# )

# from utils.delays import (
#     countdown_activity
# )

# import random


# def run_group_campaign(
#     excel_path,
#     templates,
#     log_callback=None,
#     progress_callback=None,
#     progress_row_callback=None,
#     stop_check=None

# ):
#     next_break_after = random.randint(5, 10)
#     messages_since_break = 0

#     def log(message):

#         print(message)

#         if log_callback:
#             log_callback(message)

#     # ==========================================
#     # LOAD GROUPS
#     # ==========================================

#     groups = read_groups(
#         excel_path
#     )

#     # ==========================================
#     # PLACEHOLDERS
#     # ==========================================

#     for template in templates:

#         placeholders = extract_placeholders(
#             template
#         )

#         valid, error = validate_template_columns(
#             placeholders,
#             groups,
#             campaign_type=CampaignType.GROUP
#         )

#         if not valid:
#             raise Exception(error)

#         log("\nPlaceholder validation passed.")

#         # ==========================================
#         # REQUIRED COLUMN
#         # ==========================================

#         columns = groups[0].keys()

#         if "group" not in columns:

#             raise Exception(
#                 "Excel must contain a 'group' column."
#             )

#     # ==========================================
#     # COUNTERS
#     # ==========================================

#     total_groups = len(groups)

#     success_count = 0
#     failed_count = 0
#     processed = 0
#     pending = total_groups

#     if progress_callback:

#         progress_callback(
#             0,
#             total_groups,
#             0,
#             0,
#             total_groups,
#             0,
#             "Idle"
#         )

#     # ==========================================
#     # DRIVER
#     # ==========================================

#     driver = None

#     try:

#         driver = create_driver()

#         ensure_whatsapp_login(
#             driver
#         )

#         # ==========================================
#         # MAIN LOOP
#         # ==========================================
#         template_pool = templates.copy()

#         random.shuffle(
#             template_pool
#         )
        
#         for index, row in enumerate(
#             groups,
#             start=1
#         ):

#             log("\n===================================")
#             log(
#                 f"Processing {index}/{len(groups)}"
#             )

#             if stop_check and stop_check():
#                 log("\nAutomation stopped by user.")
#                 break

#             group_name = str(
#                 row["group"]
#             )

#             # ==========================================
#             # RUNTIME CHECK
#             # ==========================================

#             runtime_state = load_runtime_state()

#             existing = runtime_state.get(
#                 group_name
#             )

#             if existing:

#                 existing_status = existing.get(
#                     "status"
#                 )

#                 if existing_status == "SUCCESS":

#                     log(
#                         f"Skipping {group_name} "
#                         "(already successful)"
#                     )

#                     continue

#             # ==========================================
#             # VALIDATE PLACEHOLDERS
#             # ==========================================

#             missing = validate_placeholders(
#                 placeholders,
#                 row
#             )

#             if missing:

#                 error_message = (
#                     f"Missing columns: {missing}"
#                 )

#                 log(error_message)

#                 log_result(
#                     group_name,
#                     group_name,
#                     "FAILED",
#                     error_message
#                 )

#                 update_contact_status(
#                     group_name,
#                     "FAILED"
#                 )

#                 if progress_row_callback:

#                     progress_row_callback(
#                         group_name,
#                         "FAILED"
#                     )

#                 failed_count += 1

#                 continue

#             # ==========================================
#             # PROCESSING
#             # ==========================================

#             update_contact_status(
#                 group_name,
#                 "PROCESSING"
#             )

#             # ==========================================
#             # GENERATE MESSAGE
#             # ==========================================
#             if not template_pool:

#                 template_pool = templates.copy()

#                 random.shuffle(
#                     template_pool
#                 )

#             selected_template = (
#                 template_pool.pop()
#             )

#             message = generate_message(
#                 selected_template,
#                 row
#             )

#             log("\nGenerated Message:\n")
#             log(message)

#             # ==========================================
#             # SEND MESSAGE
#             # ==========================================

#             if progress_callback:

#                 progress_callback(
#                     processed,
#                     total_groups,
#                     success_count,
#                     failed_count,
#                     pending,
#                     0,
#                     "Opening Group"
#                 )

#             status, e = send_group_message(
#                 driver,
#                 group_name,
#                 message,
#                 status_callback=lambda activity, remaining:
#                     progress_callback(
#                         processed,
#                         total_groups,
#                         success_count,
#                         failed_count,
#                         pending,
#                         remaining,
#                         activity
#                     )
#                 if progress_callback else None
#             )

#             # ==========================================
#             # SUCCESS
#             # ==========================================

#             if status:

#                 update_contact_status(
#                     group_name,
#                     "SUCCESS"
#                 )

#                 log_result(
#                     group_name,
#                     group_name,
#                     "SUCCESS"
#                 )

#                 if progress_row_callback:

#                     progress_row_callback(
#                         group_name,
#                         "SUCCESS"
#                     )

#                 success_count += 1

#                 log(
#                     f"SUCCESS -> {group_name}"
#                 )

#             # ==========================================
#             # FAILURE
#             # ==========================================

#             else:

#                 update_contact_status(
#                     group_name,
#                     "FAILED"
#                 )

#                 log_result(
#                     group_name,
#                     group_name,
#                     "FAILED",
#                     str(e)
#                 )

#                 if progress_row_callback:

#                     progress_row_callback(
#                         group_name,
#                         "FAILED"
#                     )

#                 failed_count += 1

#                 log(
#                     f"FAILED -> {group_name}"
#                 )

#             # ==========================================
#             # PROGRESS UPDATE
#             # ==========================================

#             processed = (
#                 success_count +
#                 failed_count
#             )

#             pending = max(
#                 0,
#                 total_groups - processed
#             )

#             # if progress_callback:

#             #     progress_callback(
#             #         processed,
#             #         total_groups,
#             #         success_count,
#             #         failed_count,
#             #         pending
#             #     )

#             contact_delay = random.randint(5, 10)

#             countdown_activity(
#                 contact_delay,
#                 "Waiting",
#                 progress_callback,
#                 processed,
#                 total_groups,
#                 success_count,
#                 failed_count,
#                 pending
#             )

#             messages_since_break += 1

#             if messages_since_break >= next_break_after:

#                 break_duration = random.choice([
#                     random.randint(60, 180),
#                     random.randint(180, 420),
#                     random.randint(420, 900)
#                 ])

#                 countdown_activity(
#                     break_duration,
#                     "Taking Break",
#                     progress_callback,
#                     processed,
#                     total_groups,
#                     success_count,
#                     failed_count,
#                     pending
#                 )

#                 messages_since_break = 0
#                 next_break_after = random.randint(5, 10)

#         # ==========================================
#         # FINAL REPORT
#         # ==========================================

#         log("\n===================================")
#         log("AUTOMATION FINISHED")
#         log("===================================")

#         log(f"Successful: {success_count}")
#         log(f"Failed: {failed_count}")

#         # ==========================================
#         # CLEANUP RUNTIME
#         # ==========================================

#         if failed_count == 0:

#             log("\nAll messages successful.")
#             log("Clearing runtime state...")

#             clear_runtime_state()

#         else:

#             log("\nSome messages failed.")
#             log("Runtime preserved.")

#     finally:

#         if driver:
#             driver.quit()

from automation.browser import create_driver

from automation.whatsapp import (
    ensure_whatsapp_login,
    send_group_message
)

from messaging.template_engine import (
    CampaignType,
    extract_placeholders,
    validate_template_columns,
    validate_placeholders,
    generate_message
)

from utils.excel_reader import (
    read_groups
)

from utils.logger import (
    log_result
)

from utils.runtime_state import (
    clear_runtime_state,
    load_runtime_state,
    update_contact_status
)

from utils.delays import (
    countdown_activity
)

import random


def run_group_campaign(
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
    # LOAD GROUPS
    # ==========================================

    groups = read_groups(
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
            groups,
            campaign_type=CampaignType.GROUP
        )

        if not valid:
            raise Exception(error)

    log("\nPlaceholder validation passed.")

    # ==========================================
    # REQUIRED COLUMN
    # ==========================================

    columns = groups[0].keys()

    if "group" not in columns:

        raise Exception(
            "Excel must contain a 'group' column."
        )

    # ==========================================
    # COUNTERS
    # ==========================================

    total_groups = len(groups)

    success_count = 0
    failed_count = 0
    processed = 0
    pending = total_groups

    if progress_callback:

        progress_callback(
            0,
            total_groups,
            0,
            0,
            total_groups,
            0,
            "Idle"
        )

    # ==========================================
    # DRIVER
    # ==========================================

    driver = None

    try:

        driver = create_driver()

        ensure_whatsapp_login(
            driver,
            login_required_callback
        )

        # ==========================================
        # MAIN LOOP
        # ==========================================

        template_pool = templates.copy()

        random.shuffle(
            template_pool
        )

        for index, row in enumerate(
            groups,
            start=1
        ):

            log("\n===================================")
            log(
                f"Processing {index}/{len(groups)}"
            )

            if stop_check and stop_check():
                log("\nAutomation stopped by user.")
                break

            group_name = str(
                row["group"]
            )

            # ==========================================
            # RUNTIME CHECK
            # ==========================================

            runtime_state = load_runtime_state()

            existing = runtime_state.get(
                group_name
            )

            if existing:

                existing_status = existing.get(
                    "status"
                )

                if existing_status == "SUCCESS":

                    log(
                        f"Skipping {group_name} "
                        "(already successful)"
                    )

                    log_result(
                        group_name,
                        group_name,
                        "SKIPPED",
                        "Already Successful"
                    )

                    if progress_row_callback:

                        progress_row_callback(
                            group_name,
                            "SKIPPED"
                        )

                    success_count += 1

                    pending = max(
                        0,
                        total_groups - (
                            success_count +
                            failed_count
                        )
                    )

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
                    group_name,
                    group_name,
                    "FAILED",
                    error_message
                )

                update_contact_status(
                    group_name,
                    "FAILED"
                )

                if progress_row_callback:

                    progress_row_callback(
                        group_name,
                        "FAILED"
                    )

                failed_count += 1

                continue

            # ==========================================
            # PROCESSING
            # ==========================================

            update_contact_status(
                group_name,
                "PROCESSING"
            )

            # ==========================================
            # GENERATE MESSAGE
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
            # SEND MESSAGE
            # ==========================================

            if progress_callback:

                progress_callback(
                    processed,
                    total_groups,
                    success_count,
                    failed_count,
                    pending,
                    0,
                    "Opening Group"
                )

            status, e = send_group_message(
                driver,
                group_name,
                message,
                status_callback=lambda activity, remaining:
                    progress_callback(
                        processed,
                        total_groups,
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

                update_contact_status(
                    group_name,
                    "SUCCESS"
                )

                log_result(
                    group_name,
                    group_name,
                    "SUCCESS"
                )

                if progress_row_callback:

                    progress_row_callback(
                        group_name,
                        "SUCCESS"
                    )

                success_count += 1

                log(
                    f"SUCCESS -> {group_name}"
                )

            # ==========================================
            # FAILURE
            # ==========================================

            else:

                update_contact_status(
                    group_name,
                    "FAILED"
                )

                log_result(
                    group_name,
                    group_name,
                    "FAILED",
                    str(e)
                )

                if progress_row_callback:

                    progress_row_callback(
                        group_name,
                        "FAILED"
                    )

                failed_count += 1

                log(
                    f"FAILED -> {group_name}"
                )

            # ==========================================
            # PROGRESS UPDATE
            # ==========================================

            processed = (
                success_count +
                failed_count
            )

            pending = max(
                0,
                total_groups - processed
            )

            contact_delay = random.randint(5, 10)

            countdown_activity(
                contact_delay,
                "Waiting",
                progress_callback,
                processed,
                total_groups,
                success_count,
                failed_count,
                pending
            )

            messages_since_break += 1

            if messages_since_break >= next_break_after:

                break_duration = random.choice([
                    random.randint(60, 180),
                    random.randint(180, 420),
                    random.randint(420, 900)
                ])

                countdown_activity(
                    break_duration,
                    "Taking Break",
                    progress_callback,
                    processed,
                    total_groups,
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
        # CLEANUP RUNTIME
        # ==========================================

        if failed_count == 0:

            log("\nAll messages successful.")
            log("Clearing runtime state...")

            clear_runtime_state()

        else:

            log("\nSome messages failed.")
            log("Runtime preserved.")

    finally:

        if driver:
            driver.quit()