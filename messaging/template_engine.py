import re

from enum import Enum


class CampaignType(Enum):

    CONTACT = "contact"
    GROUP = "group"

def extract_placeholders(template):

    placeholders = re.findall(
        r"\$(.*?)\$",
        template
    )

    return placeholders


def validate_placeholders(
    placeholders,
    row_data
):

    missing = []

    for placeholder in placeholders:

        if placeholder not in row_data:

            missing.append(placeholder)

    return missing


def generate_message(
    template,
    row_data
):

    message = template

    for key, value in row_data.items():

        message = message.replace(
            f"${key}$",
            str(value)
        )

    return message

# def validate_template_columns(
#     placeholders,
#     contacts
# ):

#     if not contacts:

#         return False, "No contacts found."

#     excel_columns = contacts[0].keys()

#     missing_columns = []

#     if "number" not in excel_columns:
#         return False, "Excel must contain a 'number' column."

#     for placeholder in placeholders:

#         if placeholder not in excel_columns:

#             missing_columns.append(
#                 placeholder
#             )

#     if missing_columns:

#         return (
#             False,
#             f"Missing Excel columns for placeholders: {missing_columns}"
#         )

#     return True, None
def validate_template_columns(
    placeholders,
    records,
    campaign_type:CampaignType
):

    if not records:

        return False, "No records found."

    excel_columns = records[0].keys()

    # ==========================================
    # REQUIRED COLUMN
    # ==========================================

    required_column = (
        "number"
        if campaign_type == CampaignType.CONTACT
        else "group"
    )

    if required_column not in excel_columns:

        return (
            False,
            f"Excel must contain a '{required_column}' column."
        )

    # ==========================================
    # PLACEHOLDER VALIDATION
    # ==========================================

    missing_columns = []

    for placeholder in placeholders:

        if placeholder not in excel_columns:

            missing_columns.append(
                placeholder
            )

    if missing_columns:

        return (
            False,
            "Missing Excel columns for placeholders: "
            f"{missing_columns}"
        )

    return True, None