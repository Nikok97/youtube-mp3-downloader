import tkinter as tk
import threading
import sv_ttk

from tkinter import ttk
from queue import Queue, Empty

from downloader import main_logic, mock_main_logic

def on_download(
    download_cover_bool,
    entry,
    select_mp3_bitrate,
    start_cut_timestamp,
    end_cut_timestamp,
    progress_bar,
    button,
    queue,
    root,
    check_progress
):
    writethumbnail = download_cover_bool.get()
    url = entry.get()
    bitrate = select_mp3_bitrate.get()
    start_time = start_cut_timestamp.get()
    end_time = end_cut_timestamp.get()

    progress_bar["value"] = 0
    button.config(state="disabled")

    thread = threading.Thread(
        target=mock_main_logic,
        args=[
            url,
            bitrate,
            writethumbnail,
            start_time,
            end_time,
            queue
        ]
    )
    thread.start()

    root.after(100, check_progress)


######################################################

def start_ui():

    queue = Queue()

    root = tk.Tk()
    sv_ttk.set_theme("dark")
    root.title("Audio Downloader")
    root.geometry("600x450")

    # Main menu bar
    main_toolbar = tk.Menu(root, tearoff=False)

    # File menu
    file_menu = tk.Menu(main_toolbar, tearoff=False)
    file_menu.add_command(label="Exit", command=root.destroy)
    main_toolbar.add_cascade(label="File", menu=file_menu)

    # Options menu
    options_menu = tk.Menu(main_toolbar, tearoff=False)
    options_menu.add_command(label="Settings")
    main_toolbar.add_cascade(label="Options", menu=options_menu)

    # Help menu
    help_menu = tk.Menu(main_toolbar, tearoff=False)
    help_menu.add_command(label="About")
    main_toolbar.add_cascade(label="Help", menu=help_menu)

    root.config(menu=main_toolbar)

    # Context menu
    context_menu = tk.Menu(root, tearoff=False)
    context_menu.add_command(
        label="Copy",
        command=lambda: entry.event_generate("<<Copy>>")
    )
    context_menu.add_command(
        label="Paste",
        command=lambda: entry.event_generate("<<Paste>>")
    )

    label = ttk.Label(root, text="YouTube URL")
    label.pack(pady=15)

    def show_context_menu(event):
        context_menu.tk_popup(event.x_root, event.y_root)

    entry = ttk.Entry(root)
    entry.bind("<Button-3>", show_context_menu)
    entry.pack()

    download_cover_bool = tk.BooleanVar()
    download_cover_button = ttk.Checkbutton(
        root,
        text="Embed cover art",
        variable=download_cover_bool
    )
    download_cover_button.pack()

    select_mp3_bitrate = ttk.Combobox(
        root,
        values=["128", "192", "256", "320"],
        state="readonly"
    )
    select_mp3_bitrate.set("128")
    select_mp3_bitrate.pack(pady=10)

    start_cut_timestamp_label = ttk.Label(
        root, text="Start video trimming from here"
    )
    start_cut_timestamp_label.pack()

    start_cut_timestamp = ttk.Entry(root)
    start_cut_timestamp.pack(pady=10)

    end_cut_timestamp_label = ttk.Label(
        root, text="End video trimming here"
    )
    end_cut_timestamp_label.pack(pady=10)

    end_cut_timestamp = ttk.Entry(root)
    end_cut_timestamp.pack(pady=10)

    button = ttk.Button(
        root, text="Download", command=lambda: on_download(
            download_cover_bool,
            entry,
            select_mp3_bitrate,
            start_cut_timestamp,
            end_cut_timestamp,
            progress_bar,
            button,
            queue,
            root,
            check_progress)
        )
    button.pack(pady=10)

    progress_bar = ttk.Progressbar(
        root, mode="determinate", orient="horizontal"
    )
    progress_bar.pack(pady=10)

    informative_download_message = ttk.Label(root)
    informative_download_message.pack()

    def check_progress():
        try:
            while True:
                message_type, value = queue.get_nowait()

                if message_type == "progress":
                    progress_bar["value"] = value

                elif message_type == "finished":
                    button.config(state="normal")
                    root.after(
                        1000,
                        lambda: progress_bar.config(value=0)
                    )
                    informative_download_message.config(text="Done!")
                    root.after(
                        1000,
                        lambda: informative_download_message.config(text="")
                    )
                    return

                else:
                    progress_bar["value"] = 0
                    button.config(state="normal")
                    return

        except Empty:
            pass

        root.after(100, check_progress)

    root.mainloop()


start_ui()