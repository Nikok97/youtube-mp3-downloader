import ctypes
import sys
import yt_dlp
import time

from pathlib import Path

def return_user_desktop() -> Path:
    buffer = ctypes.create_unicode_buffer(260)

    ctypes.windll.shell32.SHGetFolderPathW(
        None, 0x0010, None, 0, buffer
    )

    desktop = Path(buffer.value)

    return desktop

def ffmpeg_existence_check(script_directory) -> Path:
    ffmpeg_path = script_directory / "ffmpeg" / "bin" / "ffmpeg.exe"
    if not ffmpeg_path.is_file():
        ffmpeg_path = script_directory / "ffmpeg.exe"
    if ffmpeg_path.is_file():
        print("FFmpeg found at:", ffmpeg_path)
        return ffmpeg_path
    else:
        print(
            "Ffmpeg.exe not found in directory. "
            "Please copy Ffmpeg.exe to the present directory and run the program again")
        sys.exit()

def video_to_mp3_standard_options(
        download_path: Path, 
        ffmpeg_path : Path, 
        bitrate : str = '128', 
        writethumbnail : bool = False,
        start_cut_time : str | None = None,
        end_cut_time : str | None = None
    ) -> dict:
    
    ydl_opts = {
        "format": "bestaudio/best",
        "writethumbnail": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "128",
            },
            {
                "key": "EmbedThumbnail",
            },
        ],
        "postprocessor_args": {
            "EmbedThumbnail": ["-id3v2_version", "3"]
        },
        "outtmpl": str(download_path / "%(title)s.%(ext)s"),
        "ffmpeg_location": str(ffmpeg_path)
    }

    ydl_opts["writethumbnail"] = writethumbnail
    ydl_opts["postprocessors"][0]["preferredquality"] = bitrate

    if not start_cut_time and not end_cut_time:
        ydl_opts.pop("download_sections", None)
    else:
        section = start_cut_time,"-",end_cut_time
        ydl_opts["download_sections"] = [section]

    return ydl_opts

def download_video_to_mp3(
        ydl_opts, 
        clean_url,
        queue):
    success = False
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([clean_url])
        for progress in range(0, 101, 10):
            queue.put(("progress", progress))
            time.sleep(0.1)
        success = True
    return success
