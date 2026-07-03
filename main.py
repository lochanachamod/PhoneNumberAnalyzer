#pip install sv-ttk pillow requests ttkbootstrap
#pip install ttkbootstrap pillow requests
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import phonenumbers
from phonenumbers import (
    geocoder, carrier, timezone, NumberParseException, number_type,
    PhoneNumberType, is_possible_number, is_valid_number_for_region,
    example_number_for_type, PhoneNumberFormat
)
import requests
import datetime
import os
import json
import webbrowser
from PIL import Image, ImageTk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

class PhoneNumberAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Phone Number Analyzer")
        self.root.geometry("1100x750")
        self.root.minsize(900, 650)
        
        # Apply modern theme with ttkbootstrap
        self.style = ttk.Style(theme="darkly")
        
        # Custom colors
        self.primary_color = "#3498db"
        self.secondary_color = "#2ecc71"
        self.danger_color = "#e74c3c"
        self.warning_color = "#f39c12"
        self.info_color = "#3498db"
        self.dark_bg = "#2c3e50"
        self.light_text = "#ecf0f1"
        
        self.history = []
        self.create_widgets()
        self.setup_styles()
        
    def setup_styles(self):
        # Custom style configurations
        self.style.configure('TFrame', background=self.dark_bg)
        self.style.configure('TLabel', background=self.dark_bg, foreground=self.light_text)
        self.style.configure('Title.TLabel', font=('Helvetica', 18, 'bold'), 
                            foreground=self.primary_color)
        self.style.configure('Accent.TButton', font=('Helvetica', 11, 'bold'))
        self.style.configure('Info.TLabel', foreground=self.info_color)
        self.style.configure('Success.TLabel', foreground=self.secondary_color)
        self.style.configure('Warning.TLabel', foreground=self.warning_color)
        self.style.configure('Danger.TLabel', foreground=self.danger_color)
        
    def create_widgets(self):
        # Main container with gradient background
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header with icon
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Try to load icon (remove if you don't have one)
        try:
            icon = Image.open("phone_icon.png").resize((40, 40))
            self.icon_img = ImageTk.PhotoImage(icon)
            icon_label = ttk.Label(header_frame, image=self.icon_img)
            icon_label.pack(side=tk.LEFT, padx=(0, 10))
        except:
            pass
        
        self.title_label = ttk.Label(
            header_frame,
            text="📞 Advanced Phone Number Analyzer",
            style='Title.TLabel'
        )
        self.title_label.pack(side=tk.LEFT)
        
        # Main content area
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel (input) with modern card look
        left_panel = ttk.Labelframe(content_frame, text=" Input Panel ", 
                                  bootstyle="info", width=350)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        
        # Input card
        input_card = ttk.Frame(left_panel, padding=15)
        input_card.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(input_card, text="Enter phone number(s):", 
                font=('Helvetica', 11)).pack(anchor=tk.W, pady=(0, 5))
        
        self.number_entry = ttk.Entry(input_card, font=('Helvetica', 11))
        self.number_entry.pack(fill=tk.X, pady=(0, 10))
        
        analyze_btn = ttk.Button(
            input_card,
            text="Analyze Numbers",
            command=self.analyze_numbers,
            style='Accent.TButton',
            bootstyle=(INFO, OUTLINE)
        )
        analyze_btn.pack(fill=tk.X, pady=5)
        
        # History card
        history_card = ttk.Labelframe(left_panel, text=" Analysis History ", 
                                    bootstyle="info", padding=10)
        history_card.pack(fill=tk.BOTH, expand=True)
        
        self.history_listbox = tk.Listbox(
            history_card,
            bg='#34495e',
            fg=self.light_text,
            selectbackground=self.primary_color,
            selectforeground='white',
            font=('Helvetica', 10),
            relief=tk.FLAT,
            highlightthickness=0
        )
        self.history_listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        history_btn_frame = ttk.Frame(history_card)
        history_btn_frame.pack(fill=tk.X)
        
        ttk.Button(
            history_btn_frame,
            text="View Selected",
            command=self.view_history_item,
            bootstyle=(SUCCESS, OUTLINE)
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Button(
            history_btn_frame,
            text="Clear History",
            command=self.clear_history,
            bootstyle=(DANGER, OUTLINE)
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        
        # Right panel (results) with notebook tabs
        right_panel = ttk.Frame(content_frame)
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.notebook = ttk.Notebook(right_panel, bootstyle="info")
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Results tab
        self.results_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.results_tab, text="📋 Analysis Results")
        
        # Create a canvas and scrollbar for the results
        self.result_canvas = tk.Canvas(
            self.results_tab,
            bg='#2c3e50',
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            self.results_tab,
            orient=tk.VERTICAL,
            command=self.result_canvas.yview,
            bootstyle="round"
        )
        scrollable_frame = ttk.Frame(self.result_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: self.result_canvas.configure(
                scrollregion=self.result_canvas.bbox("all")
            )
        )
        
        self.result_canvas.create_window(
            (0, 0),
            window=scrollable_frame,
            anchor="nw"
        )
        self.result_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.result_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # This will hold our result labels
        self.result_frame = scrollable_frame
        
        # Export buttons with modern look
        export_frame = ttk.Frame(self.results_tab)
        export_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(
            export_frame,
            text="📄 Export as TXT",
            command=lambda: self.export_report("txt"),
            bootstyle=(INFO, OUTLINE)
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(
            export_frame,
            text="📊 Export as JSON",
            command=lambda: self.export_report("json"),
            bootstyle=(PRIMARY, OUTLINE)
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        ttk.Button(
            export_frame,
            text="🌍 Google Search",
            command=self.google_search,
            bootstyle=(WARNING, OUTLINE)
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Status bar with colored segments
        self.status_frame = ttk.Frame(main_frame, height=25)
        self.status_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.status_label = ttk.Label(
            self.status_frame,
            text="Ready",
            anchor=tk.W,
            font=('Helvetica', 9),
            bootstyle="inverse-dark"
        )
        self.status_label.pack(fill=tk.X)
        
        # Add some tooltips
        self.create_tooltips()
        
    def create_tooltips(self):
        # Add tooltips to buttons for better UX
        tooltips = {
            "Analyze Numbers": "Enter one or more phone numbers separated by commas",
            "View Selected": "View details of the selected history item",
            "Clear History": "Remove all items from history",
            "Export as TXT": "Save the current report as a text file",
            "Export as JSON": "Save the current report as a JSON file",
            "Google Search": "Search this number on Google"
        }
        
        for widget in self.root.winfo_children():
            if isinstance(widget, ttk.Button):
                text = widget.cget("text")
                if text in tooltips:
                    ttk.ToolTip(widget, text=tooltips[text], bootstyle=(INFO, INVERSE))
        
    def update_status(self, message, level="info"):
        # Update status with different colors based on level
        colors = {
            "info": self.info_color,
            "success": self.secondary_color,
            "warning": self.warning_color,
            "error": self.danger_color
        }
        
        self.status_label.config(text=message)
        self.status_label.config(foreground=colors.get(level, self.light_text))
        self.root.after(5000, lambda: self.status_label.config(text="Ready", foreground=self.light_text))
        
    def analyze_numbers(self):
        numbers_input = self.number_entry.get()
        if not numbers_input:
            self.update_status("Please enter one or more phone numbers", "error")
            messagebox.showwarning("Input Error", "Please enter one or more phone numbers")
            return
            
        numbers = [n.strip() for n in numbers_input.split(",") if n.strip()]
        
        for num in numbers:
            try:
                if not num.startswith("+"):
                    self.update_status(f"Number '{num}' must include country code", "warning")
                    messagebox.showwarning("Input Error", 
                        f"Number '{num}' must include country code (e.g., +14155552671)")
                    continue
                
                number = phonenumbers.parse(num)
                report = self.generate_report(number, num)
                if report:
                    self.display_report(report)
                    self.history.append(report)
                    self.update_history_list()
                    self.update_status(f"Analysis complete for {report['raw_input']}", "success")
                    
            except NumberParseException as e:
                self.update_status(f"Failed to parse number '{num}'", "error")
                messagebox.showerror("Parse Error", f"Failed to parse number '{num}': {e}")
            except Exception as e:
                self.update_status(f"Error analyzing '{num}'", "error")
                messagebox.showerror("Error", f"Unexpected error analyzing '{num}': {e}")
                
    def generate_report(self, number, raw_number):
        # Same as before...
        possible = is_possible_number(number)
        valid = phonenumbers.is_valid_number(number)
        valid_for_region = is_valid_number_for_region(number, geocoder.region_code_for_number(number))
        carrier_name = carrier.name_for_number(number, "en") or "Unknown"
        timezones = timezone.time_zones_for_number(number)
        region_code = geocoder.region_code_for_number(number) or "Unknown"
        region_desc = geocoder.description_for_number(number, "en") or "Unknown"
        type_enum = number_type(number)
        
        type_name = {
            PhoneNumberType.MOBILE: "Mobile",
            PhoneNumberType.FIXED_LINE: "Fixed Line",
            PhoneNumberType.FIXED_LINE_OR_MOBILE: "Fixed Line or Mobile",
            PhoneNumberType.TOLL_FREE: "Toll Free",
            PhoneNumberType.PREMIUM_RATE: "Premium Rate",
            PhoneNumberType.VOIP: "VOIP",
            PhoneNumberType.PERSONAL_NUMBER: "Personal Number",
            PhoneNumberType.PAGER: "Pager",
            PhoneNumberType.UAN: "UAN",
            PhoneNumberType.VOICEMAIL: "Voicemail",
            PhoneNumberType.UNKNOWN: "Unknown"
        }.get(type_enum, "Other")

        example_num = example_number_for_type(region_code, type_enum)
        example_str = phonenumbers.format_number(example_num, PhoneNumberFormat.INTERNATIONAL) if example_num else "Not available"

        ip_info = self.get_user_ip_info()

        report_data = {
            "timestamp": str(datetime.datetime.now()),
            "raw_input": raw_number,
            "normalized_e164": phonenumbers.format_number(number, PhoneNumberFormat.E164),
            "formatted_international": phonenumbers.format_number(number, PhoneNumberFormat.INTERNATIONAL),
            "formatted_national": phonenumbers.format_number(number, PhoneNumberFormat.NATIONAL),
            "country_code": f"+{number.country_code}",
            "region_code": region_code,
            "region_description": region_desc,
            "carrier": carrier_name,
            "timezones": list(timezones),
            "extension": number.extension if number.extension else None,
            "is_possible": possible,
            "is_valid": valid,
            "is_valid_for_region": valid_for_region,
            "number_type": type_name,
            "example_number_of_type": example_str,
            "reverse_lookup_link": f"https://www.google.com/search?q={phonenumbers.format_number(number, PhoneNumberFormat.E164)}",
            "ip": ip_info.get("ip", "Unknown"),
            "ip_city": ip_info.get("city", "Unknown"),
            "ip_region": ip_info.get("region", "Unknown"),
            "ip_country": ip_info.get("country", "Unknown"),
            "ip_org": ip_info.get("org", "Unknown")
        }

        return report_data
        
    def get_user_ip_info(self):
        try:
            res = requests.get("https://ipinfo.io/json", timeout=5)
            if res.status_code == 200:
                return res.json()
        except Exception:
            return {}
            
    def display_report(self, report_data):
        # Clear previous results
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        
        # Create a modern card for each report item
        for key, val in report_data.items():
            if isinstance(val, list):
                val = ", ".join(val) if val else "None"
            elif isinstance(val, bool):
                val = "✓ Yes" if val else "✗ No"
            elif val is None:
                val = "None"
                
            # Create a frame for each key-value pair
            item_frame = ttk.Frame(self.result_frame, padding=5)
            item_frame.pack(fill=tk.X, pady=2)
            
            # Key label with different style
            key_label = ttk.Label(
                item_frame,
                text=f"{key.replace('_', ' ').title()}:",
                font=('Helvetica', 10, 'bold'),
                foreground=self.primary_color,
                width=25,
                anchor=tk.W
            )
            key_label.pack(side=tk.LEFT)
            
            # Value label with appropriate styling
            value_style = 'TLabel'
            if isinstance(val, str) and val in ("✓ Yes", "✗ No"):
                value_style = 'Success.TLabel' if val == "✓ Yes" else 'Danger.TLabel'
            elif key == "carrier":
                value_style = 'Info.TLabel'
            elif key in ("region_code", "region_description"):
                value_style = 'Warning.TLabel'
                
            value_label = ttk.Label(
                item_frame,
                text=str(val),
                font=('Helvetica', 10),
                style=value_style,
                anchor=tk.W
            )
            value_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # Add separator for the reverse lookup link
            if key == "reverse_lookup_link":
                ttk.Separator(self.result_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
    def update_history_list(self):
        self.history_listbox.delete(0, tk.END)
        for report in self.history:
            self.history_listbox.insert(tk.END, 
                f"{report['raw_input']} ({report['region_code']}) - {report['timestamp'][:19]}")
                
    def view_history_item(self):
        selection = self.history_listbox.curselection()
        if not selection:
            self.update_status("Please select an item from history", "warning")
            messagebox.showwarning("Selection Error", "Please select an item from history")
            return
            
        report = self.history[selection[0]]
        self.display_report(report)
        self.update_status(f"Viewing history item: {report['raw_input']}", "info")
        
    def clear_history(self):
        if messagebox.askyesno("Confirm", "Clear all history?"):
            self.history.clear()
            self.history_listbox.delete(0, tk.END)
            self.update_status("History cleared", "success")
            
    def export_report(self, fmt):
        if not self.history:
            self.update_status("No reports to export", "warning")
            messagebox.showwarning("Export Error", "No reports to export")
            return
            
        current_report = self.history[-1]  # Export the most recent report
        
        safe_number = current_report["raw_input"].replace("+", "plus").replace(" ", "").replace("-", "")
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if not os.path.exists("reports"):
            os.makedirs("reports")
            
        filename = f"reports/phone_report_{safe_number}_{timestamp}.{fmt}"
        
        if fmt == "txt":
            lines = [f"{k.replace('_', ' ').title()}: {v if not isinstance(v, list) else ', '.join(v)}" 
                    for k, v in current_report.items()]
            with open(filename, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
        elif fmt == "json":
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(current_report, f, indent=4)
                
        self.update_status(f"Report exported to {filename}", "success")
        messagebox.showinfo("Export Complete", f"Report saved to:\n{os.path.abspath(filename)}")
        
    def google_search(self):
        if not self.history:
            self.update_status("No reports available to search", "warning")
            messagebox.showwarning("Search Error", "No reports available to search")
            return
            
        current_report = self.history[-1]
        url = current_report.get("reverse_lookup_link", "")
        if url:
            self.update_status(f"Searching Google for {current_report['raw_input']}", "info")
            webbrowser.open(url)
        else:
            self.update_status("No search URL available", "warning")
            messagebox.showwarning("Search Error", "No search URL available for this number")

if __name__ == "__main__":
    root = ttk.Window(themename="darkly")
    app = PhoneNumberAnalyzerApp(root)
    root.mainloop()