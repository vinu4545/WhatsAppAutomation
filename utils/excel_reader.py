import pandas as pd


def read_contacts(file_path):

    df = pd.read_excel(file_path)

    contacts = df.to_dict(
        orient="records"
    )

    return contacts

def read_groups(file_path):

    df = pd.read_excel(file_path)

    df.columns = [
        col.strip().lower()
        for col in df.columns
    ]

    return df.to_dict(
        orient="records"
    )