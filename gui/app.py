from datetime import datetime
import traceback
import customtkinter as ctk
from tkinter import filedialog
import csv
from tkinter import ttk

import threading

from automation.campaign.group_campaign import run_group_campaign
from gui.theme import *

from gui.widgets import (
    select_excel,
    select_template
)

from automation.campaign.contact_campaign import (
    run_contact_campaign
)
from utils.runtime_state import clear_runtime_state, get_failed_count, runtime_exists


class WhatsAppAutomationApp(ctk.CTk):

    # ==========================================
    # INIT
    # ==========================================

    def __init__(self):

        super().__init__()

        self.title(
            "Orbit Services - WhatsApp Automation"
        )

        # self.state("zoomed")
        self.after(
            200,
            lambda: self.wm_state("zoomed")
        )
        self.is_running = False
        self.stop_requested = False
        self.retry_mode = False

        # self.minsize(1200, 750)

        self.build_ui()

    def on_campaign_change(
        self,
        choice
    ):

        if choice == "Contact Campaign":

            self.excel_label.configure(
                text="Contacts Excel File"
            )

            # self.search_mode_checkbox.configure(
            #     state="enabled"
            # )

        else:

            # self.search_mode_checkbox.configure(
            #     state="disabled"
            # )

            self.excel_label.configure(
                text="Groups Excel File"
            )

    # ==========================================
    # BUILD UI
    # ==========================================

    def build_ui(self):

        # ==========================================
        # MAIN LAYOUT
        # ==========================================

        self.grid_columnconfigure(
            0,
            weight=1,
            minsize=550
        )

        self.grid_columnconfigure(
            1,
            weight=2
        )

        self.grid_rowconfigure(
            0,
            weight=1
        )

        # ==========================================
        # LEFT PANEL
        # ==========================================

        left_panel = ctk.CTkFrame(
            self,
            corner_radius=15
        )

        left_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=15,
            pady=15
        )
        
        # ==========================================
        # TITLE
        # ==========================================

        title = ctk.CTkLabel(
            left_panel,
            text="WhatsApp Automation",
            font=("Arial", 30, "bold")
        )

        title.pack(
            pady=(25, 10)
        )

        subtitle = ctk.CTkLabel(
            left_panel,
            text="Orbit Services",
            font=("Arial", 16)
        )

        subtitle.pack(
            pady=(0, 5)
        )

        # ==========================================
        # HEADER ROW
        # ==========================================

        header_frame = ctk.CTkFrame(
            left_panel,
            fg_color="transparent"
        )

        header_frame.pack(
            fill="x",
            padx=20,
            pady=(10, 5)
        )

        self.excel_label = ctk.CTkLabel(
            header_frame,
            text="Contacts Excel File",
            font=("Arial", 16, "bold")
        )

        self.excel_label.pack(
            side="left"
        )

        # self.search_mode_var = ctk.BooleanVar(
        #     value=False
        # )

        # self.search_mode_checkbox = ctk.CTkCheckBox(
        #     left_panel,
        #     text="Use WhatsApp Search Mode (Saved Contacts)",
        #     variable=self.search_mode_var
        # )

        # self.search_mode_checkbox.pack(
        #     anchor="w",
        #     padx=20,
        #     pady=(0, 10)
        # )

        self.campaign_type = ctk.StringVar(
            value="Contact Campaign"
        )

        self.campaign_selector = ctk.CTkOptionMenu(
            header_frame,
            values=[
                "Contact Campaign",
                "Group Campaign"
            ],
            variable=self.campaign_type,
            command=self.on_campaign_change,
            width=180,
            height=32
        )

        self.campaign_selector.pack(
            side="right"
        )

        # ==========================================
        # EXCEL SECTION
        # ==========================================

        # self.excel_label = ctk.CTkLabel(
        #     left_panel,
        #     text="Contacts Excel File",
        #     font=("Arial", 16, "bold")
        # )

        # self.excel_label.pack(
        #     anchor="w",
        #     padx=20
        # )

        self.excel_entry = ctk.CTkEntry(
            left_panel,
            height=42
        )

        # excel_button = ctk.CTkButton(
        #     left_panel,
        #     text="Select Excel File",
        #     height=42,
        #     command=lambda: select_excel(
        #         self.excel_entry,
        #         self.excel_tree,
        #         self.add_log
        #     )
        # )

        excel_row = ctk.CTkFrame(
            left_panel,
            fg_color="transparent"
        )

        excel_row.pack(
            fill="x",
            padx=20,
            pady=(5, 15)
        )

        self.excel_entry = ctk.CTkEntry(
            excel_row,
            height=38
        )

        self.excel_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        excel_button = ctk.CTkButton(
            excel_row,
            text="Browse",
            width=110,
            height=38,
            command=lambda: select_excel(
                self.excel_entry,
                self.excel_tree,
                self.add_log
            )
        )

        excel_button.pack(
            side="right"
        )

        # # ==========================================
        # # TEMPLATE SECTION
        # # ==========================================

        # template_container = ctk.CTkFrame(
        #     left_panel,
        #     fg_color="transparent"
        # )

        # template_container.pack(
        #     fill="x",
        #     padx=20,
        #     pady=(5, 15)
        # )

        # template_container.grid_columnconfigure(
        #     (0, 1, 2),
        #     weight=1
        # )

        # template_row = ctk.CTkFrame(
        #     template_container,
        #     fg_color="transparent"
        # )

        # template_row.grid(
        #     row=0,
        #     column=0,
        #     columnspan=3,
        #     sticky="ew"
        # )

        # # self.template_entry = ctk.CTkEntry(
        # #     template_row,
        # #     height=38
        # # )

        # # self.template_entry.grid(
        # #     row=0,
        # #     column=0,
        # #     sticky="ew",
        # #     padx=(0, 8)
        # # )

        # self.template_entry_1 = ctk.CTkEntry(
        #     template_container,
        #     height=38
        # )

        # self.template_entry_1.grid(
        #     row=0,
        #     column=0,
        #     padx=5,
        #     sticky="ew"
        # )

        # ctk.CTkButton(
        #     template_container,
        #     text="Browse",
        #     command=lambda: select_template(
        #         self.template_entry_1,
        #         self.template_editor_1,
        #         self.add_log
        #     )
        # ).grid(
        #     row=1,
        #     column=0,
        #     padx=5,
        #     pady=(5, 0),
        #     sticky="ew"
        # )
        # self.template_entry_2 = ctk.CTkEntry(
        #     template_container,
        #     height=38
        # )

        # self.template_entry_2.grid(
        #     row=0,
        #     column=1,
        #     padx=5,
        #     sticky="ew"
        # )

        # ctk.CTkButton(
        #     template_container,
        #     text="Browse",
        #     command=lambda: select_template(
        #         self.template_entry_2,
        #         self.template_editor_2,
        #         self.add_log
        #     )
        # ).grid(
        #     row=1,
        #     column=1,
        #     padx=5,
        #     pady=(5, 0),
        #     sticky="ew"
        # )
        # self.template_entry_3 = ctk.CTkEntry(
        #     template_container,
        #     height=38
        # )

        # self.template_entry_3.grid(
        #     row=0,
        #     column=2,
        #     padx=5,
        #     sticky="ew"
        # )

        # ctk.CTkButton(
        #     template_container,
        #     text="Browse",
        #     command=lambda: select_template(
        #         self.template_entry_3,
        #         self.template_editor_3,
        #         self.add_log
        #     )
        # ).grid(
        #     row=1,
        #     column=2,
        #     padx=5,
        #     pady=(5, 0),
        #     sticky="ew"
        # )
        # ==========================================
        # TEMPLATE SECTION
        # ==========================================

        template_label = ctk.CTkLabel(
            left_panel,
            text="Templates (Optional: up to 3)",
            font=("Arial", 16, "bold")
        )

        template_label.pack(
            anchor="w",
            padx=20,
            pady=(5, 5)
        )

        template_container = ctk.CTkFrame(
            left_panel,
            fg_color="transparent"
        )

        template_container.pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        template_container.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        # --------------------------
        # FILE PATHS
        # --------------------------

        self.template_entry_1 = ctk.CTkEntry(
            template_container,
            height=34,
            placeholder_text="Template 1"
        )

        self.template_entry_1.grid(
            row=0,
            column=0,
            padx=(0, 4),
            sticky="ew"
        )

        self.template_entry_2 = ctk.CTkEntry(
            template_container,
            height=34,
            placeholder_text="Template 2"
        )

        self.template_entry_2.grid(
            row=0,
            column=1,
            padx=4,
            sticky="ew"
        )

        self.template_entry_3 = ctk.CTkEntry(
            template_container,
            height=34,
            placeholder_text="Template 3"
        )

        self.template_entry_3.grid(
            row=0,
            column=2,
            padx=(4, 0),
            sticky="ew"
        )

        # --------------------------
        # BROWSE BUTTONS
        # --------------------------

        ctk.CTkButton(
            template_container,
            text="Browse",
            height=34,
            command=lambda: select_template(
                self.template_entry_1,
                self.template_editor_1,
                self.add_log
            )
        ).grid(
            row=1,
            column=0,
            padx=(0, 4),
            pady=(5, 0),
            sticky="ew"
        )

        ctk.CTkButton(
            template_container,
            text="Browse",
            height=34,
            command=lambda: select_template(
                self.template_entry_2,
                self.template_editor_2,
                self.add_log
            )
        ).grid(
            row=1,
            column=1,
            padx=4,
            pady=(5, 0),
            sticky="ew"
        )

        ctk.CTkButton(
            template_container,
            text="Browse",
            height=34,
            command=lambda: select_template(
                self.template_entry_3,
                self.template_editor_3,
                self.add_log
            )
        ).grid(
            row=1,
            column=2,
            padx=(4, 0),
            pady=(5, 0),
            sticky="ew"
        )

      
        # ==========================================
        # START BUTTON
        # ==========================================
        button_frame = ctk.CTkFrame(
            left_panel,
            fg_color="transparent"
        )

        button_frame.pack(
            fill="x",
            padx=20,
            pady=20
        )

        button_frame.grid_columnconfigure(
            0,
            weight=3
        )

        button_frame.grid_columnconfigure(
            1,
            weight=1
        )
        self.start_button = ctk.CTkButton(
            button_frame,
            text="Start Automation",
            command=self.handle_primary_action
        )

        self.start_button.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 5)
        )
        self.clear_button = ctk.CTkButton(
            button_frame,
            text="Clear",
            command=self.clear_campaign_state
        )

        self.clear_button.grid(
            row=0,
            column=1,
            sticky="ew"
        )
        if runtime_exists():
            failed_count = get_failed_count()

            if failed_count > 0:
                self.start_button.configure(
                    text=f"Retry Failed Entries ({failed_count})"
                )

        # self.start_button.pack(
        #     fill="x",
        #     padx=20,
        #     pady=(10, 5)
        # )

        # ==========================================
        # STATUS
        # ==========================================

        self.status_label = ctk.CTkLabel(
            left_panel,
            text="Status: Idle",
            font=("Arial", 12)
        )

        self.status_label.pack(
            pady=(5, 5)
        )

        # ==========================================
        # COUNTERS FRAME
        # ==========================================

        counter_frame = ctk.CTkFrame(
            left_panel,
            fg_color="transparent"
        )

        counter_frame.pack(
            fill="x",
            padx=20,
            pady=(5, 15)
        )

        counter_frame.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        # SUCCESS

        self.success_var = ctk.StringVar(
            value="0"
        )

        success_frame = ctk.CTkFrame(
            counter_frame
        )

        success_frame.grid(
            row=0,
            column=0,
            padx=5,
            sticky="ew"
        )

        ctk.CTkLabel(
            success_frame,
            text="SUCCESS",
            text_color="#28a745",
            font=("Arial", 12, "bold")
        ).pack(
            pady=(8, 0)
        )

        ctk.CTkLabel(
            success_frame,
            textvariable=self.success_var,
            text_color="#28a745",
            font=("Arial", 24, "bold")
        ).pack(
            pady=(0, 8)
        )

        # FAILED

        self.failed_var = ctk.StringVar(
            value="0"
        )

        failed_frame = ctk.CTkFrame(
            counter_frame
        )

        failed_frame.grid(
            row=0,
            column=1,
            padx=5,
            sticky="ew"
        )

        ctk.CTkLabel(
            failed_frame,
            text="FAILED",
            text_color="#dc3545",
            font=("Arial", 12, "bold")
        ).pack(
            pady=(8, 0)
        )

        ctk.CTkLabel(
            failed_frame,
            textvariable=self.failed_var,
            text_color="#dc3545",
            font=("Arial", 24, "bold")
        ).pack(
            pady=(0, 8)
        )

        # PENDING

        self.pending_var = ctk.StringVar(
            value="0"
        )

        pending_frame = ctk.CTkFrame(
            counter_frame
        )

        pending_frame.grid(
            row=0,
            column=2,
            padx=5,
            sticky="ew"
        )

        ctk.CTkLabel(
            pending_frame,
            text="PENDING",
            text_color="#3399ff",
            font=("Arial", 12, "bold")
        ).pack(
            pady=(8, 0)
        )

        ctk.CTkLabel(
            pending_frame,
            textvariable=self.pending_var,
            text_color="#3399ff",
            font=("Arial", 24, "bold")
        ).pack(
            pady=(0, 8)
        )

        # ==========================================
        # PROGRESS BAR
        # ==========================================

        # self.progressbar = ctk.CTkProgressBar(
        #     left_panel,
        #     height=24
        # )
        self.progressbar = ctk.CTkProgressBar(
            left_panel,
            height=25,
            progress_color="#1f6aa5",
            # fg_color="#444444"
        )

        self.progressbar.pack(
            fill="x",
            padx=20,
            pady=(0, 5)
        )

        self.progressbar.set(0)

        self.progress_var = ctk.StringVar(
            value="0 / 0 (0%)"
        )

        self.progress_label = ctk.CTkLabel(
            left_panel,
            textvariable=self.progress_var,
            font=("Arial", 13, "bold")
        )

        self.progress_label.pack(
            pady=(0, 15)
        )

        self.delay_var = ctk.StringVar(
            value="Ready"
        )
        self.delay_label = ctk.CTkLabel(
            left_panel,
            textvariable=self.delay_var,
            font=("Arial", 13, "bold"),
            text_color="#ffb347"
        )

        self.delay_label.pack(
            pady=(0, 10)
        )

        # ==========================================
        # RIGHT PANEL
        # ==========================================

        right_panel = ctk.CTkFrame(
            self,
            corner_radius=15
        )

        right_panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(0, 15),
            pady=15
        )

        # ==========================================
        # TABVIEW
        # ==========================================

        tabview = ctk.CTkTabview(
            right_panel
        )

        tabview.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        tabview.add("Excel Preview")
        tabview.add("Template 1")
        tabview.add("Template 2")
        tabview.add("Template 3")
        tabview.add("Logs")

        # ==========================================
        # EXCEL PREVIEW TAB
        # ==========================================

        excel_tab = tabview.tab(
            "Excel Preview"
        )

        excel_frame = ctk.CTkFrame(
            excel_tab
        )

        excel_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # TREEVIEW
        self.excel_tree = ttk.Treeview(
            excel_frame
        )

        self.excel_tree.pack(
            fill="both",
            expand=True,
            side="left"
        )

        # SCROLLBAR
        tree_scroll = ttk.Scrollbar(
            excel_frame,
            orient="vertical",
            command=self.excel_tree.yview
        )

        tree_scroll.pack(
            side="right",
            fill="y"
        )

        self.excel_tree.configure(
            yscrollcommand=tree_scroll.set
        )

        # ==========================================
        # TEMPLATE TAB
        # ==========================================

        template_tab_1 = tabview.tab(
            "Template 1"
        )

        self.template_editor_1 = ctk.CTkTextbox(
            template_tab_1,
            font=("Consolas", 15)
        )

        self.template_editor_1.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )
        template_tab_2 = tabview.tab(
            "Template 2"
        )

        self.template_editor_2 = ctk.CTkTextbox(
            template_tab_2,
            font=("Consolas", 15)
        )

        self.template_editor_2.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )
        template_tab_3 = tabview.tab(
            "Template 3"
        )

        self.template_editor_3 = ctk.CTkTextbox(
            template_tab_3,
            font=("Consolas", 15)
        )

        self.template_editor_3.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # ==========================================
        # LOGS TAB
        # ==========================================

        logs_tab = tabview.tab(
            "Logs"
        )

        logs_container = ctk.CTkFrame(
            logs_tab,
            fg_color="transparent"
        )

        logs_container.pack(
            fill="both",
            expand=True
        )

        self.log_box = ctk.CTkTextbox(
            logs_container,
            font=("Consolas", 14)
        )

        self.log_box.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(10, 5)
        )

        ctk.CTkButton(
            logs_container,
            text="Export Logs",
            command=self.export_logs
        ).pack(
            padx=10,
            pady=(0, 10),
            anchor="e"
        )

        tabview.add("Progress")

        progress_tab = tabview.tab(
            "Progress"
        )

        progress_frame = ctk.CTkFrame(
            progress_tab
        )

        progress_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(10, 5)
        )
        self.progress_tree = ttk.Treeview(
            progress_frame
        )

        self.progress_tree["columns"] = (
            "name",
            "status",
            "time"
        )

        self.progress_tree["show"] = "headings"

        self.progress_tree.heading(
            "name",
            text="Contact / Group"
        )

        self.progress_tree.heading(
            "status",
            text="Status"
        )

        self.progress_tree.heading(
            "time",
            text="Time"
        )
        self.progress_tree.column(
            "name",
            anchor="center",
            width=350
        )

        self.progress_tree.column(
            "status",
            anchor="center",
            width=150
        )

        self.progress_tree.column(
            "time",
            anchor="center",
            width=150
        )
        self.progress_tree.tag_configure(
            "success",
            foreground="green"
        )
        self.progress_tree.tag_configure(
            "skipped",
            foreground="blue"
        )
        self.progress_tree.tag_configure(
            "none",
            foreground="black"
        )
        self.progress_tree.tag_configure(
            "failed",
            foreground="red"
        )
        self.progress_tree.pack(
            fill="both",
            expand=True
        )
        ctk.CTkButton(
            progress_tab,
            text="Export Progress",
            command=self.export_progress
        ).pack(
            padx=10,
            pady=(0, 10),
            anchor="e"
        )

    def clear_campaign_state(self):

        clear_runtime_state()

        self.retry_mode = False
        self.stop_requested = False


        self.start_button.configure(
            text="Start Automation"
        )

        self.progress_tree.delete(
            *self.progress_tree.get_children()
        )

        self.progressbar.set(0)

        self.success_var.set("0")
        self.failed_var.set("0")
        self.pending_var.set("0")

        self.status_label.configure(
            text="Status: Idle"
        )

        self.progress_var.set("0 / 0 (0%)")

    def add_progress_row(
        self,
        entity,
        status
    ):

        def _update():

            current_time = (
                datetime.now()
                .strftime("%H:%M:%S")
            )

            # self.progress_tree.insert(
            #     "",
            #     "end",
            #     values=(
            #         entity,
            #         status,
            #         current_time
            #     )
            # )
            tag = "none"
            if status == "SUCCESS":
                tag = "success"
            elif status == "SKIPPED":
                tag = "skipped"
            elif status == "FAILED":
                tag = "failed"


            self.progress_tree.insert(
                "",
                "end",
                values=(
                    entity,
                    status,
                    current_time
                ),
                tags=(tag,)
            )

        self.after(
            0,
            _update
        )

    # ==========================================
    # ADD LOG
    # ==========================================

    def add_log(
        self,
        message
    ):

        self.log_box.insert(
            "end",
            f"{message}\n"
        )

        self.log_box.see("end")
        print(message)
    
    def export_logs(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text Files", "*.txt")
            ],
            initialfile = datetime.now().strftime(
                "logs_%Y%m%d_%H%M%S.txt"
            )
        )

        if not filepath:
            return

        with open(
            filepath,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                self.log_box.get(
                    "1.0",
                    "end"
                )
            )

        self.add_log(
            f"Logs exported to: {filepath}"
        )

    def export_progress(self):

        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[
                ("CSV Files", "*.csv")
            ],
            initialfile = datetime.now().strftime(
                "progress_%Y%m%d_%H%M%S.csv"
            )
        )

        if not filepath:
            return

        with open(
            filepath,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Contact / Group",
                "Status",
                "Time"
            ])

            for item in self.progress_tree.get_children():

                writer.writerow(
                    self.progress_tree.item(
                        item,
                        "values"
                    )
                )

        self.add_log(
            f"Progress exported to: {filepath}"
        )

    def update_progress(
        self,
        processed,
        total,
        success,
        failed,
        pending,
        delay_remaining,
        activity
    ):

        def _update():

            if delay_remaining > 0:
                mins = delay_remaining // 60
                secs = delay_remaining % 60

                self.delay_var.set(
                     f"{activity}: {mins:02d}:{secs:02d}"
                )

            else:
                self.delay_var.set(activity)

            percentage = (
                processed / total
                if total else 0
            )

            self.progressbar.set(
                percentage
            )

            self.progress_var.set(
                f"{processed}/{total} ({percentage*100:.1f}%)"
            )

            self.success_var.set(
                str(success)
            )

            self.failed_var.set(
                str(failed)
            )

            self.pending_var.set(
                str(pending)
            )

        self.after(
            0,
            _update
        )


    def show_login_popup(self):

        event = threading.Event()

        def create_popup():

            popup = ctk.CTkToplevel(self)

            popup.title(
                "WhatsApp Cannot Be Opened!"
            )

            popup.geometry(
                "500x220"
            )

            popup.grab_set()

            popup.attributes(
                "-topmost",
                True
            )

            ctk.CTkLabel(
                popup,
                text=(
                    "We are unable to open WhatsApp on the desired Chrome browser.\n\n"
                    "This can happen if:\n"
                    "• QR code needs scanning\n"
                    "• Internet connection is unavailable\n"
                    "• WhatsApp Web disconnected\n\n"
                    "Fix the issue and click Continue."
                ),
                justify="left",
                wraplength=450
            ).pack(
                padx=20,
                pady=20
            )

            def continue_clicked():

                popup.destroy()

                event.set()

            ctk.CTkButton(
                popup,
                text="Continue",
                command=continue_clicked
            ).pack(
                pady=10
            )

        self.after(
            0,
            create_popup
        )

        event.wait()

    # ==========================================
    # START THREAD
    # ==========================================

    def handle_primary_action(self):
        if self.is_running:

            self.stop_campaign()

        else:

            self.start_campaign_thread()

    def stop_campaign(self):
        self.stop_requested = True

        self.add_log(
            "Stop requested. Waiting for current message to finish..."
        )

        self.start_button.configure(
            text="Stopping...",
            state="disabled"
        )

    def start_campaign_thread(self):
        self.stop_requested = False
        self.is_running = True
        self.start_button.configure(
            text="Stop Automation",
            state="normal"
        )
        excel_path = self.excel_entry.get()

        templates = [
            self.template_editor_1.get("1.0", "end").strip(),
            self.template_editor_2.get("1.0", "end").strip(),
            self.template_editor_3.get("1.0", "end").strip(),
        ]

        templates = [
            t for t in templates
            if t
        ]

        if not excel_path:

            self.add_log(
                "Please select Excel file."
            )
            self.is_running = False
            self.start_button.configure(
                text="Start Automation",
                state="normal"
            )
            return

        if len(templates) == 0:

            self.add_log(
                "Templates cannot be empty."
            )
            self.is_running = False
            self.start_button.configure(
                text="Start Automation",
                state="normal"
            )
            return

        self.status_label.configure(
            text="Status: Running..."
        )

        # self.start_button.configure(
        #     state="disabled"
        # )
        campaign_type = self.campaign_type.get()

        thread = threading.Thread(
            target=self.run_campaign_wrapper,
            args=(
                campaign_type,
                excel_path,
                templates
            ),
            daemon=True
        )

        thread.start()

    def update_gui(self):
        if runtime_exists():
            failed_count = get_failed_count()

            if failed_count > 0:
                self.retry_mode = True
                self.start_button.configure(
                    text=f"Retry Failed Entries ({failed_count})"
                )
        else:
            self.retry_mode = False

            self.start_button.configure(
                text="Start Automation",
                state="normal"
            )

    # ==========================================
    # RUN CAMPAIGN WRAPPER
    # ==========================================
    def set_activity(self, activity):

        self.after(
            0,
            lambda: self.delay_var.set(activity)
        )
    
    def run_campaign_wrapper(
        self,
        campaign_type,
        excel_path,
        templates
    ):

        try:

            # run_campaign(
            #     excel_path,
            #     template_text,
            #     self.add_log
            # )
            self.add_log(
                f"Campaign Type: {campaign_type}"
            )
            # run_contact_campaign(
            #     excel_path,
            #     template_text,
            #     self.add_log,
            #     self.update_progress
            # )
            if campaign_type == "Contact Campaign":

                run_contact_campaign(
                    excel_path,
                    templates,
                    log_callback=self.add_log,
                    progress_callback=self.update_progress,
                    progress_row_callback=self.add_progress_row,
                    stop_check=lambda: self.stop_requested,
                    login_required_callback=self.show_login_popup
                )

            else:

                run_group_campaign(
                    excel_path,
                    templates,
                    log_callback=self.add_log,
                    progress_callback=self.update_progress,
                    progress_row_callback=self.add_progress_row,
                    stop_check=lambda: self.stop_requested
                )
            self.add_log(
                "\nAutomation Finished."
            )

        except Exception as e:
            traceback.print_exc()
            self.add_log(
                f"\nERROR:\n{e}"
            )

        finally:

            self.is_running = False
            self.update_gui()
            self.status_label.configure(
                text="Status: Idle"
            )

            self.start_button.configure(
                state="normal"
            )
            self.set_activity("Ready")
            # self.after(
            #     0,
            #     lambda: self.progressbar.set(0)
            # )


# app = WhatsAppAutomationApp()

# app.mainloop()