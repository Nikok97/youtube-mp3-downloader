import yt_dlp
import sys
import threading
import time

from pathlib import Path
from queue import Queue

from utils import return_user_desktop, ffmpeg_existence_check, video_to_mp3_standard_options, download_video_to_mp3

# Paths
DEFAULT_DOWNLOAD_PATH = return_user_desktop()

# Detect Ffmpeg
ffmpeg_path = ffmpeg_existence_check(script_directory=Path(__file__).resolve().parent)

# Standard yt dlp
ydl_opts = video_to_mp3_standard_options(DEFAULT_DOWNLOAD_PATH, ffmpeg_path)

def single_youtube_url_no_list(input_url : str) -> str:

    if input_url == '':
        raise ValueError('URL is empty')
    clean_url = input_url.split("&list")[0].split("?list")[0]

    return clean_url

def main_logic(
        input_url : str, 
        bitrate : str, 
        writethumbnail : bool,
        start_cut_time : str | None,
        end_cut_time: str | None,
        queue
    ) -> bool | None: 
    try:
        clean_url = single_youtube_url_no_list(input_url)
    except Exception as e:
        queue.put(("Generic message for else branch", False))
        print(f"Unable to clean URL {input_url} because of error: {e}")
        return False

    ydl_opts = video_to_mp3_standard_options(
        DEFAULT_DOWNLOAD_PATH, 
        ffmpeg_path, 
        bitrate, 
        writethumbnail,
        start_cut_time,
        end_cut_time
    )

    try:

        if download_video_to_mp3(
            ydl_opts, 
            clean_url,
            queue
        ):
            queue.put(("finished", True))
            return True
        
    except Exception as e:
        print(f"This error ocurred while trying to download URL {clean_url}: {e}")
        print("To possibly solve, open CMD console and run this command to update yt-dlp: pip install --upgrade yt-dlp")
        queue.put(("Generic message for else branch", False))
        return False

def mock_main_logic(
    input_url: str,
    bitrate: str,
    writethumbnail: bool,
    start_cut_time: str | None,
    end_cut_time: str | None,
    queue: Queue
) -> bool:

    for progress in range(0, 101, 10):
        queue.put(("progress", progress))
        time.sleep(0.3)

    queue.put(("finished", True))

    return True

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
        target=main_logic,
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
