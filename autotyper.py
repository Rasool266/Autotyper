import customtkinter as ctk
import tkinter as tk  # For file dialogs
from tkinter import filedialog, messagebox
import pyautogui
import time
import threading
import os

# Configuration
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class AutoTyperApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("Ultimate AutoTyper")
        self.geometry("400x500") # Reduced width as requested
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Fail-safe
        pyautogui.FAILSAFE = True
        
        # State
        self.typing_active = False
        self.typing_thread = None
        self.current_delay_ms = 300 # Default
        
        # --- UI LAYOUT ---
        
        # 1. Header & Title
        self.header_frame = ctk.CTkFrame(self, corner_radius=10)
        self.header_frame.grid(row=0, column=0, padx=15, pady=10, sticky="ew")
        
        self.title_label = ctk.CTkLabel(self.header_frame, text="🚀 AutoTyper", 
                                      font=ctk.CTkFont(size=18, weight="bold"))
        self.title_label.pack(pady=5)

        # 2. Controls Area (File, Speed, Cleanup)
        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        
        # File Button
        self.load_btn = ctk.CTkButton(self.controls_frame, text="📂 Load", 
                                    command=self.load_file, width=80)
        self.load_btn.grid(row=0, column=0, padx=5, pady=10)

        # Speed Control
        self.controls_frame.grid_columnconfigure(2, weight=1)
        
        self.speed_label = ctk.CTkLabel(self.controls_frame, text="WPM:")
        self.speed_label.grid(row=0, column=1, padx=5)
        
        # WPM Entry
        self.wpm_var = ctk.StringVar(value="40")
        self.wpm_var.trace("w", self.update_delay_from_wpm) # Trace changes to ensure update
        self.wpm_entry = ctk.CTkEntry(self.controls_frame, textvariable=self.wpm_var, width=50)
        self.wpm_entry.grid(row=0, column=2, padx=5)
        
        self.delay_label = ctk.CTkLabel(self.controls_frame, text="~300ms", width=60, text_color="gray")
        self.delay_label.grid(row=0, column=3, padx=5)

        # 3. Text Area
        self.textbox = ctk.CTkTextbox(self, font=("Consolas", 12))
        self.textbox.grid(row=2, column=0, padx=15, pady=10, sticky="nsew")
        self.textbox.insert("0.0", "# Paste here.\n# 'Remove Indent' mode\n# is ON by default.\n")

        # 4. Action Buttons
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.grid(row=3, column=0, padx=15, pady=10, sticky="ew")
        
        # Options
        self.option_frame = ctk.CTkFrame(self.action_frame, fg_color="transparent")
        self.option_frame.pack(side="top", fill="x", pady=5)
        
        # Anti-Staircase / Indent Modes
        self.check_indent = ctk.CTkCheckBox(self.option_frame, text="Smart Clean (Web Mode)", 
                                             font=ctk.CTkFont(size=12))
        self.check_indent.pack(side="left", padx=5)
        self.check_indent.select()
        
        # New Force Raw Mode
        self.check_raw = ctk.CTkCheckBox(self.option_frame, text="Force Raw (Home+Type)", 
                                       font=ctk.CTkFont(size=12))
        self.check_raw.pack(side="left", padx=5)
        # Note: Users should only select one, but checkboxes are independent. 
        # Logic will prioritize Raw if checked.
        
        # Always on Top
        self.check_top = ctk.CTkCheckBox(self.option_frame, text="On Top", 
                                       command=self.toggle_top,
                                       font=ctk.CTkFont(size=12))
        self.check_top.pack(side="right", padx=5)
        self.check_top.select()
        self.attributes("-topmost", True)

        # Buttons Frame
        self.btn_sub_frame = ctk.CTkFrame(self.action_frame, fg_color="transparent")
        self.btn_sub_frame.pack(side="top", fill="x", pady=10)
        
        self.clean_btn = ctk.CTkButton(self.btn_sub_frame, text="✨ Clean", 
                                     fg_color="#F39C12", hover_color="#D68910", width=80,
                                     command=self.clean_text)
        self.clean_btn.pack(side="left", padx=5)

        self.stop_btn = ctk.CTkButton(self.btn_sub_frame, text="⏹ STOP", 
                                    fg_color="#E74C3C", hover_color="#C0392B", width=80,
                                    state="disabled", command=self.stop_typing)
        self.stop_btn.pack(side="right", padx=5)

        self.start_btn = ctk.CTkButton(self.btn_sub_frame, text="▶ START", 
                                     fg_color="#2ECC71", hover_color="#27AE60",
                                     font=ctk.CTkFont(size=14, weight="bold"),
                                     height=40, command=self.start_countdown)
        self.start_btn.pack(side="right", padx=5)
        
        # Status Bar
        self.status_label = ctk.CTkLabel(self, text="Ready", text_color="gray")
        self.status_label.grid(row=4, column=0, pady=5)
        
        self.update_delay_from_wpm()

    def toggle_top(self):
        self.attributes("-topmost", self.check_top.get())

    def update_delay_from_wpm(self, *args):
        try:
            val_str = self.wpm_var.get()
            if not val_str: return
            wpm = int(val_str)
            if wpm <= 0: wpm = 1
            
            # WPM Calculation
            ms = 60000 / (wpm * 5)
            self.current_delay_ms = ms
            self.delay_label.configure(text=f"{int(ms)}ms")
        except ValueError:
            pass

    def load_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("Python Files", "*.py"), ("All Files", "*.*")])
        if filepath:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                self.textbox.delete("0.0", "end")
                self.textbox.insert("0.0", content)
                self.status_label.configure(text=f"Loaded: {os.path.basename(filepath)}")
                self.clean_text() 
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file:\n{e}")

    def clean_text(self):
        """Standardizes indentation to 4 spaces."""
        content = self.textbox.get("0.0", "end").strip()
        if not content:
            return
            
        lines = content.splitlines()
        cleaned_lines = []
        for line in lines:
            line = line.replace("\t", "    ").rstrip()
            cleaned_lines.append(line)
        
        new_content = "\n".join(cleaned_lines)
        self.textbox.delete("0.0", "end")
        self.textbox.insert("0.0", new_content)
        self.status_label.configure(text="Cleaned!")

    def start_countdown(self):
        content = self.textbox.get("0.0", "end-1c")
        if not content.strip():
            messagebox.showwarning("Empty", "No text to type!")
            return

        self.toggle_ui_state(False)
        self.status_label.configure(text="Click Editor in 5s...", text_color="#E67E22")
        
        # Launch thread
        self.typing_active = True
        self.typing_thread = threading.Thread(target=self.run_typing, args=(content,))
        self.typing_thread.daemon = True
        self.typing_thread.start()

    def run_typing(self, content):
        # 5 Second Countdown
        for i in range(5, 0, -1):
            if not self.typing_active: break
            self.status_label.configure(text=f"Starting in {i}...", text_color="#E67E22")
            time.sleep(1)
        
        # Optimize global pause for speed
        pyautogui.PAUSE = 0.005 
        
        if self.typing_active:
            self.status_label.configure(text=f"🚀 TYPING {self.wpm_var.get()} WPM...", text_color="#2ECC71")
            
            # WPM to Sec Delay per char
            delay = self.current_delay_ms / 1000.0
            # If delay is tiny, treat as instant (0)
            if delay < 0.001: delay = 0
            
            remove_indent = self.check_indent.get() == 1
            force_raw = self.check_raw.get() == 1
            
            lines = content.splitlines()
            total_lines = len(lines)
            
            for index, line in enumerate(lines):
                if not self.typing_active: break
                
                # Logic:
                # 1. Force Raw: Type FULL line (preserves internal spacing).
                # 2. Smart Clean: Strip left spaces (relies on editor).
                # 3. Default: Type as is.
                
                final_text = line
                if force_raw:
                    final_text = line # Type full indentation exactly as is
                elif remove_indent:
                    final_text = line.lstrip() # Let editor handle indent
                
                if final_text:
                    pyautogui.write(final_text, interval=delay)
                
                # Press Enter
                if index < total_lines - 1:
                    pyautogui.press('enter')
                    # Give the target application time to register the Enter key
                    # and process auto-indentation, preventing missed newlines
                    # and the "side-by-side" typing bug.
                    time.sleep(max(delay, 0.05))

        self.finish_typing()

    def stop_typing(self):
        self.typing_active = False
        self.status_label.configure(text="Stopping...", text_color="#E74C3C")

    def finish_typing(self):
        self.typing_active = False
        self.toggle_ui_state(True)
        self.status_label.configure(text="Done / Stopped", text_color="gray")

    def toggle_ui_state(self, active):
        state = "normal" if active else "disabled"
        stop_state = "disabled" if active else "normal"
        
        self.start_btn.configure(state=state)
        self.load_btn.configure(state=state)
        self.clean_btn.configure(state=state)
        self.textbox.configure(state=state)
        self.stop_btn.configure(state=stop_state)

if __name__ == "__main__":
    app = AutoTyperApp()
    app.mainloop()
