import time

from pathlib import Path
from queue import Queue
from urllib.parse import urlparse


def single_youtube_url_no_list(input_url : str) -> str:

    allowed_domains = [
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be"
    ]

    input_url = input_url.strip()

    if input_url == '':
        raise ValueError('URL is empty')
    elif urlparse(input_url).hostname not in allowed_domains:
        raise ValueError('URL is not a YoutubeURL')

    clean_url = input_url.split("&list")[0].split("?list")[0]

    return clean_url