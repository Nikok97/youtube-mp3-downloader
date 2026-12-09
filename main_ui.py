import tkinter as tk
import threading
import sv_ttk

from tkinter import ttk
from queue import Queue, Empty
from downloader import main_logic, mock_main_logic

class MainUI:

    def __init__(self) -> None:
        pass

    def start_ui(self):

        self.queue = Queue()

        self.root = tk.Tk()
        sv_ttk.set_theme("dark")
        self.root.title("Audio Downloader")
        self.root.geometry("600x450")

        # Main menu bar
        self.main_toolbar = tk.Menu(self.root, tearoff=False)

        # File menu
        self.file_menu = tk.Menu(self.main_toolbar, tearoff=False)
        self.file_menu.add_command(label="Exit", command=self.root.destroy)
        self.main_toolbar.add_cascade(label="File", menu=self.file_menu)

        # Options menu
        self.options_menu = tk.Menu(self.main_toolbar, tearoff=False)
        self.options_menu.add_command(label="Settings")
        self.main_toolbar.add_cascade(label="Options", menu=self.options_menu)

        # Help menu
        self.help_menu = tk.Menu(self.main_toolbar, tearoff=False)
        self.help_menu.add_command(label="About")
        self.main_toolbar.add_cascade(label="Help", menu=self.help_menu)

        self.root.config(menu=self.main_toolbar)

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

        self.label = ttk.Label(self.root, text="YouTube URL")
        self.label.pack(pady=15)

        def show_context_menu(event):
            self.context_menu.tk_popup(event.x_root, event.y_root)

        self.entry = ttk.Entry(self.root)
        self.entry.bind("<Button-3>", show_context_menu)
        self.entry.pack()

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

        self.button = ttk.Button(
            self.root, 
            text="Download", 
            command=self.on_download
            )
        self.button.pack(pady=10)

        self.progress_bar = ttk.Progressbar(
            self.root, mode="determinate", orient="horizontal"
        )
        self.progress_bar.pack(pady=10)

        self.informative_download_message = ttk.Label(self.root)
        self.informative_download_message.pack()

        self.root.mainloop()

    def check_progress(self):
        try:
            while True:
                message_type, value = self.queue.get_nowait()

                if message_type == "progress":
                    self.progress_bar["value"] = value

                elif message_type == "finished":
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
            target=mock_main_logic,
            args=[
                self.entry,
                self.select_mp3_bitrate,
                self.download_cover_bool,
                self.start_cut_timestamp,
                self.end_cut_timestamp,
                self.queue
            ]
        )
        thread.start()

        self.root.after(100, self.check_progress)
