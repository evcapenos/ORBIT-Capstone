import json
import os
from datetime import datetime

import customtkinter as ctk
from tkinter import ttk, messagebox, simpledialog

from database import get_connection

#
# O R B I T -- Operations & Resource-Based IT Tracking
# Capstone Project
# Evelyn Capenos
#

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

SETTINGS_FILE = "orbit_dashboard_settings.json"


## widgets for app
DEFAULT_WIDGETS = {
    "overview": True,
    "inventory": True,
    "alerts": True,
    "recent": True,
}


class ORBITApp(ctk.CTk):
    def __init__(self):
        super().__init__()

## window setup
        self.title("ORBIT | IT Workstation Tracking")
        self.geometry("1250x780")
        self.minsize(950, 620)

        self.workstations = []
        self.w_settings = self.load_w_settings()
        self.w_frames = {}
        self.search_text = ctk.StringVar()

        self.configure(fg_color="#10151f")
        self.build_layout()
        self.refresh_dashboard()

    # ---------- widgets ----------
    def load_w_settings(self):
        settings = DEFAULT_WIDGETS.copy()
        try:
            if os.path.exists(SETTINGS_FILE):
                with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
                    saved = json.load(file)
                for key in settings:
                    if key in saved:
                        settings[key] = bool(saved[key])
        except (OSError, json.JSONDecodeError):
            pass
        return settings

    def save_w_settings(self):
        ##saves widget customizable visibility settings to local json (orbit dashboard settings.json)
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
                json.dump(self.w_settings, file, indent=4)
        except OSError as error:
            messagebox.showwarning(
                "Preferences not saved",
                f"Could not save your widget preferences.\n\n{error}"
            )

    # --------- main dashbaodrd layout --------------
    def build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)


        self.sidebar = ctk.CTkFrame(self, width=205, corner_radius=0,
                                    fg_color="#151d2b")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar, text="ORBIT", font=ctk.CTkFont(size=29, weight="bold"),
            text_color="#68a7ff"
        ).pack(anchor="w", padx=22, pady=(28, 0))
        ctk.CTkLabel(
            self.sidebar, text="IT WORKSTATION TRACKING",
            font=ctk.CTkFont(size=9, weight="bold"), text_color="#9aa8bd"
        ).pack(anchor="w", padx=23, pady=(0, 30))


## sidebar navigations
        self.nav_button("alerts", self.show_alerts)
        self.nav_button("refresh dashboard", self.refresh_dashboard)
        self.nav_button("add workstation", self.add_workstation)
        self.nav_button("delete workstation", self.delete_workstation)

        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=24, pady=20)
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self.main_area, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        header.grid_columnconfigure(0, weight=1)

        self.page_heading = ctk.CTkLabel(
            header, text="Central Dashboard",
            font=ctk.CTkFont(size=27, weight="bold"),
            text_color="#f3f6fb"
        )

        ##refresh buffer
        self.page_heading.grid(row=0, column=0, sticky="w")
        self.updated_label = ctk.CTkLabel(
            header, text="refresh", text_color="#9aa8bd",
            font=ctk.CTkFont(size=11)
        )
        self.updated_label.grid(row=1, column=0, sticky="w", pady=(3, 0))
        ctk.CTkButton(
            header, text="Customize", width=115,
            command=self.open_w_settings
        ).grid(row=0, column=1, rowspan=2, padx=(12, 0))
##container for all widgets
        self.widget_area = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.widget_area.grid(row=1, column=0, sticky="nsew")
        self.widget_area.grid_columnconfigure(0, weight=1)
        self.widget_area.grid_columnconfigure(1, weight=1)

        self.build_widget_frames()

    def show_alerts(self):
        ##workstation alerts page
        self.page_heading.configure(text="Workstation Alerts")

        for widget in self.widget_area.winfo_children():
            widget.destroy()

        alerts_frame = ctk.CTkFrame(
            self.widget_area,
            fg_color="#192334",
            corner_radius=12
        )
        alerts_frame.grid(
            row=0, column=0,
            columnspan=2,
            sticky="nsew",
            pady=10
        )

        alerts_frame.grid_columnconfigure(0, weight=1)
        alerts_frame.grid_rowconfigure(0, weight=1)

        self.alert_text = ctk.CTkTextbox(
            alerts_frame,
            fg_color="#172131",
            text_color="#e8eef7",
            wrap="word"
        )
        self.alert_text.grid(
            row=0, column=0,
            sticky="nsew",
            padx=15, pady=15
        )

        self.workstations = self.fetch_workstations()
        self.update_alerts()


    def nav_button(self, text, command):
        ctk.CTkButton(
            self.sidebar, text=text, command=command, anchor="w",
            height=39, corner_radius=8, fg_color="transparent",
            hover_color="#25334a", text_color="#e6edf7"
        ).pack(fill="x", padx=12, pady=3)
##overview, inventory, alerts, recently added
    def build_widget_frames(self):
        for child in self.widget_area.winfo_children():
            child.destroy()
        self.widget_frames = {}

        # overview widget
        overview = self.make_widget("overview", "System Overview")
        self.widget_frames["overview"] = overview
        self.overview_values = {}
        overview.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        for i, (key, label) in enumerate([
            ("total", "REGISTERED COMPUTERS"),
            ("online", "ONLINE"),
            ("offline", "OFFLINE"),
            ("attention", "NEEDING ATTENTION"),
        ]):
            overview.grid_columnconfigure(i, weight=1)
            card = ctk.CTkFrame(overview, fg_color="#202b3d", corner_radius=10)
            card.grid(row=1, column=i, sticky="ew", padx=6, pady=(0, 8))
            ctk.CTkLabel(
                card, text=label, text_color="#a9b8cc",
                font=ctk.CTkFont(size=10, weight="bold")
            ).pack(anchor="w", padx=13, pady=(12, 2))
            value = ctk.CTkLabel(
                card, text="—", text_color="#f5f7fb",
                font=ctk.CTkFont(size=26, weight="bold")
            )
            value.pack(anchor="w", padx=13, pady=(0, 10))
            self.overview_values[key] = value

        # inventory widget
        inventory = self.make_widget("inventory", "Workstation Inventory")
        self.widget_frames["inventory"] = inventory
        inventory.grid(row=1, column=0, sticky="nsew", padx=(0, 6), pady=(0, 12))
        inventory.grid_rowconfigure(2, weight=1)
        inventory.grid_columnconfigure(0, weight=1)

        search_row = ctk.CTkFrame(inventory, fg_color="transparent")
        search_row.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))
        search_row.grid_columnconfigure(0, weight=1)
        search_entry = ctk.CTkEntry(
            search_row, textvariable=self.search_text,
            placeholder_text="Search computers..."
        )
        search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 7))
        search_entry.bind("<KeyRelease>", lambda event: self.populate_inventory())
        ctk.CTkButton(
            search_row, text="Clear", width=55,
            command=self.clear_search
        ).grid(row=0, column=1)

        table_frame = ctk.CTkFrame(inventory, fg_color="transparent")
        table_frame.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 12))
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Orbit.Treeview", background="#172131", foreground="#e8eef7",
            fieldbackground="#172131", rowheight=27, borderwidth=0
        )
        style.configure(
            "Orbit.Treeview.Heading", background="#26354a",
            foreground="#f2f6fc", font=("Segoe UI", 9, "bold"), relief="flat"
        )
        style.map("Orbit.Treeview", background=[("selected", "#315b8e")])

        self.table = ttk.Treeview(
            table_frame,
            columns=("id", "name", "location", "os", "status"),
            show="headings", style="Orbit.Treeview", selectmode="browse"
        )
        for column, title, width in [
            ("id", "ID", 45), ("name", "Computer", 145),
            ("location", "Location", 100), ("os", "Operating System", 125),
            ("status", "Status", 75)
        ]:
            self.table.heading(column, text=title)
            self.table.column(column, width=width, minwidth=45, anchor="w")
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical",
                                  command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.bind("<Double-1>", self.show_workstation_details)

        # alerts widget
        alerts = self.make_widget("alerts", "Alerts & Attention")
        self.widget_frames["alerts"] = alerts
        alerts.grid(row=1, column=1, sticky="nsew", padx=(6, 0), pady=(0, 12))
        self.alert_text = ctk.CTkTextbox(
            alerts, height=210, fg_color="#172131",
            text_color="#e8eef7", wrap="word"
        )
        self.alert_text.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        alerts.grid_columnconfigure(0, weight=1)
        alerts.grid_rowconfigure(1, weight=1)

        # recently added widget
        recent = self.make_widget("recent", "Recently Added Workstations")
        self.widget_frames["recent"] = recent
        recent.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self.recent_text = ctk.CTkLabel(
            recent, text="No workstation data loaded yet.",
            text_color="#c6d1e0", justify="left", anchor="w",
            wraplength=850
        )
        self.recent_text.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 12))
        recent.grid_columnconfigure(0, weight=1)

        self.apply_widget_visibility()

    def make_widget(self, key, title):
        frame = ctk.CTkFrame(
            self.widget_area, fg_color="#192334",
            corner_radius=12, border_width=1, border_color="#29384d"
        )
        ctk.CTkLabel(
            frame, text=title, font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#f1f5fb"
        ).grid(row=0, column=0, sticky="w", padx=13, pady=12)
        frame.grid_columnconfigure(0, weight=1)
        return frame

    def apply_widget_visibility(self):
        for key, frame in self.widget_frames.items():
            if not self.w_settings.get(key, True):
                frame.grid_remove()
            else:
                frame.grid()
        self.reflow_widgets()

    def reflow_widgets(self):
##reposition widgets when others are collapsed
        for frame in self.widget_frames.values():
            frame.grid_forget()

        row = 0
        if self.w_settings.get("overview", True):
            self.widget_frames["overview"].grid(
                row=row, column=0, columnspan=2, sticky="ew", pady=(0, 12)
            )
            row += 1

        left_used = False
        right_used = False
        for key in ("inventory", "alerts"):
            if self.w_settings.get(key, True):
                column = 0 if not left_used else 1
                if key == "alerts" and left_used and not right_used:
                    column = 1
                self.widget_frames[key].grid(
                    row=row, column=column, sticky="nsew",
                    padx=(0, 6) if column == 0 else (6, 0), pady=(0, 12)
                )
                if column == 0:
                    left_used = True
                else:
                    right_used = True
        if left_used or right_used:
            row += 1

        if self.w_settings.get("recent", True):
            self.widget_frames["recent"].grid(
                row=row, column=0, columnspan=2, sticky="ew", pady=(0, 12)
            )

    def open_w_settings(self):
        window = ctk.CTkToplevel(self)
        window.title("Customize Dashboard")
        window.geometry("360x370")
        window.transient(self)
        window.grab_set()

        ctk.CTkLabel(
            window, text="Customize your dashboard",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=22, pady=(22, 6))
        ctk.CTkLabel(
            window, text="Choose which widgets you want to see.",
            text_color="#a9b8cc"
        ).pack(anchor="w", padx=22, pady=(0, 15))

        vars_by_key = {}
        labels = {
            "overview": "System overview cards",
            "inventory": "Workstation inventory",
            "alerts": "Alerts and attention",
            "recent": "Recently added workstations",
        }
        for key, label in labels.items():
            var = ctk.BooleanVar(value=self.w_settings.get(key, True))
            vars_by_key[key] = var
            ctk.CTkCheckBox(window, text=label, variable=var).pack(
                anchor="w", padx=24, pady=8
            )
## save & close,will not let you have no widgets avalible
        def save_and_close():
            new_settings = {key: var.get() for key, var in vars_by_key.items()}
            if not any(new_settings.values()):
                messagebox.showinfo(
                    "Choose a widget",
                    "Please leave at least one dashboard widget enabled.",
                    parent=window
                )
                return
            self.w_settings = new_settings
            self.save_w_settings()
            self.apply_widget_visibility()
            window.destroy()

        bottom = ctk.CTkFrame(window, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=20, pady=20)
        ctk.CTkButton(bottom, text="Cancel", fg_color="#39465a",
                      command=window.destroy).pack(side="right", padx=(8, 0))
        ctk.CTkButton(bottom, text="Save layout",
                      command=save_and_close).pack(side="right")

    # ---------- database stuff ----------
    def fetch_workstations(self):
        ## queries mysql database to get workstation records
        connection = None
        cursor = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM Workstations ORDER BY workstation_id DESC")
            records = cursor.fetchall()
            return records
        ## error msg
        except Exception as error:
            messagebox.showerror(
                "Database error",
                "ORBIT could not load workstation data from MySQL.\n\n"
                f"Details: {error}"
            )
            return []
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()

    def refresh_dashboard(self):
        ##refreshes dashboard, alerts & database
        self.workstations = self.fetch_workstations()
        self.populate_inventory()
        self.update_overview()
        self.update_alerts()
        self.update_recent()
        self.updated_label.configure(
            text="Last refreshed: " + datetime.now().strftime("%b %d, %Y at %I:%M:%S %p")
        )

    def populate_inventory(self):
        if not hasattr(self, "table"):
            return
        for item in self.table.get_children():
            self.table.delete(item)

        query = self.search_text.get().strip().lower()
        for record in self.workstations:
            values = [
                record.get("workstation_id", ""),
                record.get("computer_name", ""),
                record.get("location", ""),
                record.get("operating_system", ""),
                record.get("status", ""),
            ]
            searchable = " ".join(str(value or "") for value in record.values()).lower()
            if query and query not in searchable:
                continue
            self.table.insert("", "end", values=values)

    def update_overview(self):
        total = len(self.workstations)
        online = sum(1 for record in self.workstations
                     if str(record.get("status", "")).strip().lower() == "online")
        offline = sum(1 for record in self.workstations
                      if str(record.get("status", "")).strip().lower() == "offline")
        attention = sum(1 for record in self.workstations if self.record_needs_attention(record))
        if hasattr(self, "overview_values"):
            self.overview_values["total"].configure(text=str(total))
            self.overview_values["online"].configure(text=str(online))
            self.overview_values["offline"].configure(text=str(offline))
            self.overview_values["attention"].configure(text=str(attention))

    def record_needs_attention(self, record):
        status = str(record.get("status", "")).strip().lower()
        if status in {"offline", "error", "needs attention", "maintenance"}:
            return True

        try:
            total = float(record.get("disk_total_gb") or 0)
            free = float(record.get("disk_free_gb") or 0)
            if total > 0 and free / total < 0.10:
                return True
        except (TypeError, ValueError):
            pass
        return False

    def update_alerts(self):
        if not hasattr(self, "alert_text"):
            return
        self.alert_text.configure(state="normal")
        self.alert_text.delete("1.0", "end")
        messages = []
        for record in self.workstations:
            name = record.get("computer_name") or f"Workstation {record.get('workstation_id', '')}"
            status = str(record.get("status", "")).strip().lower()
            if status in {"offline", "error", "needs attention", "maintenance"}:
                messages.append(f"• {name}: status is {status}.")
            try:
                total = float(record.get("disk_total_gb") or 0)
                free = float(record.get("disk_free_gb") or 0)
                if total > 0 and free / total < 0.10:
                    messages.append(f"• {name}: less than 10% of storage is free.")
            except (TypeError, ValueError):
                pass

        if not messages:
            if self.workstations:
                self.alert_text.insert(
                    "end",
                    "No current alerts based on the information available.\n\n"
                    "Low-storage alerts will appear when disk capacity data is being collected."
                )
            else:
                self.alert_text.insert(
                    "end", "No workstation records are available yet."
                )
        else:
            self.alert_text.insert("end", "\n\n".join(messages))
        self.alert_text.configure(state="disabled")

    def update_recent(self):
        if not hasattr(self, "recent_text"):
            return
        recent = self.workstations[:5]
        if not recent:
            text = "No workstation records are available yet."
        else:
            lines = []
            for record in recent:
                name = record.get("computer_name") or "Unnamed computer"
                date_added = record.get("date_added") or "Date unavailable"
                lines.append(f"• {name}  —  Added: {date_added}")
            text = "\n".join(lines)
        self.recent_text.configure(text=text)

    def clear_search(self):
        self.search_text.set("")
        self.populate_inventory()

    # ---------- workstation actions ----------
    def add_workstation(self):
        ## manually adding a workstation, inserts new workstation into record by prompts
        name = simpledialog.askstring("Add workstation", "Computer name:", parent=self)
        if name is None:
            return
        name = name.strip()
        if not name:
            messagebox.showwarning("Computer name cannot be empty.")
            return

        location = simpledialog.askstring(
            "Add workstation", "Location:", parent=self
        )
        manufacturer = simpledialog.askstring(
            "Add workstation", "Manufacturer:", parent=self
        )
        model = simpledialog.askstring(
            "Add workstation", "Model:", parent=self
        )
        operating_system = simpledialog.askstring(
            "Add workstation", "Operating system:", parent=self
        )
        status = simpledialog.askstring(
            "Add workstation", "Status:", parent=self
        )
        status = (status or "Unknown").strip()

        connection = None
        cursor = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO Workstations
                    (computer_name, location, manufacturer, model,
                     operating_system, status, date_added)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    ##adds to mysql database
                    name, location or "", manufacturer or "", model or "",
                    operating_system or "", status, datetime.now().date()
                )
            )
            connection.commit()
            self.refresh_dashboard()
            messagebox.showinfo("Workstation added", f"{name} was added to ORBIT.")
        except Exception as error:
            messagebox.showerror(
                "Could not add workstation",
                "Check that your Workstations table has the expected columns.\n\n"
                f"Details: {error}"
            )
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()

    def delete_workstation(self):
        ##deletes selecgted workstation
        selected = self.table.selection() if hasattr(self, "table") else ()
        if not selected:
            messagebox.showinfo(
                "Select workstation",
                "Select a workstation in the table first."
            )
            return
        values = self.table.item(selected[0], "values")
        workstation_id = values[0]
        computer_name = values[1]
        if not messagebox.askyesno(
            "Confirm deletion",
            f"Delete {computer_name} from the database?"
        ):
            return

        connection = None
        cursor = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM Workstations WHERE workstation_id = %s",
                (workstation_id,)
            )
            connection.commit()
            self.refresh_dashboard()
        except Exception as error:
            messagebox.showerror("Delete failed", f"Could not delete workstation.\n\n{error}")
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()

    def show_workstation_details(self, event=None):
        ##opens detailed workstation info popup
        selected = self.table.selection()
        if not selected:
            return
        values = self.table.item(selected[0], "values")
        workstation_id = values[0]
        record = next(
            (item for item in self.workstations
             if str(item.get("workstation_id")) == str(workstation_id)),
            None
        )
        if not record:
            return

        window = ctk.CTkToplevel(self)
        window.title(f"Workstation Details - {record.get('computer_name', '')}")
        window.geometry("520x560")
        window.transient(self)

        ctk.CTkLabel(
            window, text=record.get("computer_name") or "Workstation Details",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(anchor="w", padx=22, pady=(22, 4))
        ctk.CTkLabel(
            window, text="Workstation information stored in the database",
            text_color="#a9b8cc"
        ).pack(anchor="w", padx=22, pady=(0, 15))

        details = ctk.CTkScrollableFrame(window, fg_color="#172131")
        details.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        field_labels = {
            "workstation_id": "Workstation ID",
            "computer_name": "Computer name",
            "location": "Location",
            "manufacturer": "Manufacturer",
            "model": "Model",
            "operating_system": "Operating system",
            "os_version": "OS version",
            "processor": "Processor",
            "ram_gb": "RAM (GB)",
            "disk_total_gb": "Total storage (GB)",
            "disk_free_gb": "Free storage (GB)",
            "serial_number": "Serial number",
            "ip_address": "IP address",
            "status": "Status",
            "date_added": "Date added",
            "last_check_in": "Last check-in",
        }

        for key, value in record.items():
            label = field_labels.get(key, key.replace("_", " ").title())
            display_value = "Not available" if value in (None, "") else str(value)
            row = ctk.CTkFrame(details, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=5)
            ctk.CTkLabel(
                row, text=label, width=170, anchor="w",
                text_color="#a9b8cc"
            ).pack(side="left", padx=(4, 8))
            ctk.CTkLabel(
                row, text=display_value, anchor="w", wraplength=260,
                justify="left"
            ).pack(side="left", fill="x", expand=True)

    def show_dashboard(self):
            self.page_heading.configure(text="Central Dashboard")
            self.build_widget_frames()
            self.refresh_dashboard()


def show_alerts(self):
   ##show alerts
    self.page_heading.configure(text="Workstation Alerts")

    for widget in self.widget_area.winfo_children():
        widget.destroy()

    alerts_frame = ctk.CTkFrame(
        self.widget_area,
        fg_color="#192334",
        corner_radius=12
    )
    alerts_frame.grid(
        row=0, column=0,
        columnspan=2,
        sticky="nsew",
        pady=10
    )

    alerts_frame.grid_columnconfigure(0, weight=1)
    alerts_frame.grid_rowconfigure(0, weight=1)


    self.alert_text = ctk.CTkTextbox(
        alerts_frame,
        fg_color="#172131",
        text_color="#e8eef7",
        wrap="word"
    )
    self.alert_text.grid(
        row=0, column=0,
        sticky="nsew",
        padx=15, pady=15
    )


    self.workstations = self.fetch_workstations()


    self.update_alerts()

##app execution entrypoint
if __name__ == "__main__":
    app = ORBITApp()
    app.mainloop()
