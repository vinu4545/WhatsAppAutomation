import customtkinter as ctk

from tkinter import filedialog
from tkinter import ttk

import pandas as pd


# ==========================================
# EXCEL FILE PICKER
# ==========================================

def select_excel(
    entry,
    tree,
    log_callback=None
):

    path = filedialog.askopenfilename(
        filetypes=[
            ("Excel Files", "*.xlsx")
        ]
    )

    if not path:
        return

    # UPDATE ENTRY
    entry.delete(0, "end")
    entry.insert(0, path)

    # LOAD PREVIEW
    load_excel_preview(
        tree,
        path
    )

    if log_callback:
        log_callback(
            f"Loaded Excel File:\n{path}"
        )


# ==========================================
# TEMPLATE FILE PICKER
# ==========================================

def select_template(
    entry,
    textbox,
    log_callback=None
):

    path = filedialog.askopenfilename(
        filetypes=[
            ("Text Files", "*.txt")
        ]
    )

    if not path:
        return

    # UPDATE ENTRY
    entry.delete(0, "end")
    entry.insert(0, path)

    # LOAD TEMPLATE
    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        content = file.read()

    textbox.delete(
        "1.0",
        "end"
    )

    textbox.insert(
        "1.0",
        content
    )

    if log_callback:
        log_callback(
            f"Loaded Template File:\n{path}"
        )


# ==========================================
# LOAD EXCEL PREVIEW
# ==========================================

def load_excel_preview(
    tree,
    file_path
):

    # CLEAR OLD DATA
    tree.delete(*tree.get_children())

    df = pd.read_excel(file_path)

    # LIMIT PREVIEW
    df = df.head(20)

    # CONFIGURE COLUMNS
    tree["columns"] = list(df.columns)

    tree["show"] = "headings"

    for column in df.columns:

        tree.heading(
            column,
            text=column
        )

        tree.column(
            column,
            width=140,
            anchor="center"
        )

    # INSERT ROWS
    for _, row in df.iterrows():

        tree.insert(
            "",
            "end",
            values=list(row)
        )