import tkinter as tk
import threading
import sv_ttk
import time

from tkinter import ttk, filedialog
from queue import Queue, Empty
from pathlib import Path

from downloader import single_youtube_url_no_list
from utils import return_user_desktop, ffmpeg_existence_check, video_to_mp3_standard_options, download_video_to_mp3

class MainUI:

    def __init__(self) -> None:
        self.download_path = return_user_desktop()
        self.queue = Queue()
        self.ffmpeg_path = ffmpeg_existence_check(script_directory=Path(__file__).resolve().parent)

    def create_root(self):
        """
        Creates root Tk instance and sets main window properties.
        """
        self.root = tk.Tk()
        sv_ttk.set_theme("dark")
        self.root.title("Audio Downloader")
        self.root.geometry("600x450")

    def open_settings_window(self):
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Options")
        x = self.root.winfo_x()
        y = self.root.winfo_y()
        offset_x = (600 - 340) // 2
        offset_y = (450 - 280) // 2
        x += offset_x
        y += offset_y
        settings_window.geometry(f"340x280+{x}+{y}")
        settings_window.grab_set()
        label1 = ttk.Label(settings_window, text="Set desired location for downloads")
        label1.pack()
        frame = ttk.Frame(settings_window)
        frame.pack()
        entry = ttk.Entry(frame, width=30)
        entry.insert(0, str(self.download_path))
        entry.pack(side='left')
        button = ttk.Button(frame, command=lambda: self.get_and_refresh_download_path(entry))
        button.pack(side='right', padx=10)

    def create_menu_bar(self):
        # Main menu bar
        self.main_toolbar = tk.Menu(self.root, tearoff=False)
        # File menu
        self.file_menu = tk.Menu(self.main_toolbar, tearoff=False)
        self.file_menu.add_command(label="Exit", command=self.root.destroy)
        self.main_toolbar.add_cascade(label="File", menu=self.file_menu)

        # Options menu
        self.options_menu = tk.Menu(self.main_toolbar, tearoff=False)
        self.options_menu.add_command(label="Options", command=self.open_settings_window)
        self.main_toolbar.add_cascade(label="Options", menu=self.options_menu)

        # Help menu
        self.help_menu = tk.Menu(self.main_toolbar, tearoff=False)
        self.help_menu.add_command(label="About")
        self.main_toolbar.add_cascade(label="Help", menu=self.help_menu)

        self.root.config(menu=self.main_toolbar)

    def create_context_menu(self):
        # Context menu
        self.context_menu = tk.Menu(self.root, tearoff=False)
        self.context_menu.add_command(
            label="Copy",
            command=lambda: self.entry.event_generate("<<Copy>>")
        )
        self.context_menu.add_command(
            label="Paste",
            command=lambda: self.entry.event_generate("<<Paste>>")
        )

    def get_and_refresh_download_path(self, entry):
        path = filedialog.askdirectory()
        if path != '':
            self.download_path = path
            entry.delete(0, tk.END)
            entry.insert(0, str(self.download_path))
            print(self.download_path)


    def show_context_menu(self, event):
        self.context_menu.tk_popup(event.x_root, event.y_root)

    def create_url_entry_box(self):
        # Entry URL box
        ## Label
        self.label = ttk.Label(self.root, text="YouTube URL")
        self.label.pack(pady=15)
        ## Entry box
        self.entry = ttk.Entry(self.root)
        self.entry.bind("<Button-3>", self.show_context_menu)
        self.entry.pack()

    def create_download_options(self):
    
        self.download_cover_bool = tk.BooleanVar()
        self.download_cover_button = ttk.Checkbutton(
            self.root,
            text="Embed cover art",
            variable=self.download_cover_bool
        )
        self.download_cover_button.pack()

        self.select_mp3_bitrate = ttk.Combobox(
            self.root,
            values=["128", "192", "256", "320"],
            state="readonly"
        )
        self.select_mp3_bitrate.set("128")
        self.select_mp3_bitrate.pack(pady=10)

        self.start_cut_timestamp_label = ttk.Label(
            self.root, text="Start video trimming from here"
        )
        self.start_cut_timestamp_label.pack()

        self.start_cut_timestamp = ttk.Entry(self.root)
        self.start_cut_timestamp.pack(pady=10)

        self.end_cut_timestamp_label = ttk.Label(
            self.root, text="End video trimming here"
        )
        self.end_cut_timestamp_label.pack(pady=10)

        self.end_cut_timestamp = ttk.Entry(self.root)
        self.end_cut_timestamp.pack(pady=10)

    def create_download_controls(self):

        self.button = ttk.Button(
            self.root, 
            text="Download", 
            command=self.on_download
            )
        self.button.pack(pady=10)

        self.progress_bar = ttk.Progressbar(
            self.root, mode="determinate", 
            orient="horizontal"
        )
        self.progress_bar.pack(pady=10)

        self.informative_download_message = ttk.Label(self.root)
        self.informative_download_message.pack()
    
    def start_ui(self):

        # Main window
        self.create_root()

        # Menu bar
        self.create_menu_bar()

        # URL Entry box
        self.create_url_entry_box()

        # Context menu
        self.create_context_menu()

        # Create download options
        self.create_download_options()

        # Create download controls
        self.create_download_controls()

        # Initiate Tinker Loop
        self.root.mainloop()

    def check_progress(self):
        try:
            while True:
                message_type, value = self.queue.get_nowait()

                if message_type == "progress":
                    self.progress_bar["value"] = value

                elif message_type == "finished":
                    self.entry.delete(0, tk.END)
                    self.button.config(state="normal")
                    self.root.after(
                        1000,
                        lambda: self.progress_bar.config(value=0)
                    )
                    self.informative_download_message.config(text="Done!")
                    self.root.after(
                        1000,
                        lambda: self.informative_download_message.config(text="")
                    )
                    return

                else:
                    self.progress_bar["value"] = 0
                    self.button.config(state="normal")
                    return

        except Empty:
            pass

        self.root.after(100, self.check_progress)

    def on_download(self):
    
        self.progress_bar["value"] = 0
        self.button.config(state="disabled")

        thread = threading.Thread(
            target=self.main_logic,
            args=[
                self.entry.get(),
                self.select_mp3_bitrate.get(),
                self.download_cover_bool.get(),
                self.start_cut_timestamp.get(),
                self.end_cut_timestamp.get(),
                self.queue
            ],
            daemon=True
        )
        thread.start()

        self.root.after(100, self.check_progress)

    def main_logic(
        self,
        input_url : str, 
        bitrate : str, 
        writethumbnail : bool,
        start_cut_time : str | None,
        end_cut_time: str | None,
        queue : Queue
    ) -> bool | None: 
        
        try:
            clean_url = single_youtube_url_no_list(input_url)
        except Exception as e:
            queue.put(("Error", False))
            print(f"Unable to clean URL {input_url} because of error: {e}")
            return False

        try:

            download_path = Path(self.download_path)

            ydl_opts = video_to_mp3_standard_options(
            download_path, 
            self.ffmpeg_path, 
            bitrate, 
            writethumbnail,
            start_cut_time,
            end_cut_time
        )

            if download_video_to_mp3(
                ydl_opts, 
                clean_url,
                queue
            ):
                queue.put(("finished", True))
                return True
            else:
                queue.put(("Error", False))
                return False
            
        except Exception as e:
            print(f"This error ocurred while trying to download URL {clean_url}: {e}")
            print("To possibly solve, open CMD console and run this command to update yt-dlp: pip install --upgrade yt-dlp")
            queue.put(("Error", False))
            return False
