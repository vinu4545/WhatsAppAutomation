import random
import time


def random_delay():

    delay = random.randint(8, 15)

    print(f"\nWaiting {delay} seconds...\n")

    time.sleep(delay)

def countdown_activity(
    seconds,
    activity,
    progress_callback,
    processed,
    total_contacts,
    success_count,
    failed_count,
    pending
):

    for remaining in range(seconds, 0, -1):

        if progress_callback:

            progress_callback(
                processed,
                total_contacts,
                success_count,
                failed_count,
                pending,
                remaining,
                activity
            )

        time.sleep(1)

# def sleep_with_countdown(
#     seconds,
#     progress_callback,
#     processed,
#     total_contacts,
#     success_count,
#     failed_count,
#     pending
# ):

#     for remaining in range(seconds, 0, -1):

#         if progress_callback:

#             progress_callback(
#                 processed,
#                 total_contacts,
#                 success_count,
#                 failed_count,
#                 pending,
#                 remaining,
#                 activity
#             )

#         time.sleep(1)