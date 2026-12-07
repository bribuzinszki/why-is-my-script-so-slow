"""Asking the fake job boards for their postings."""
import json
import time
import urllib.error
import urllib.request

from lab.server import HOST, PORT

BASE_URL = f"http://{HOST}:{PORT}"

# Talk to the server on your computer directly, never through a proxy.
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class TooManyRequests(Exception):
    """The site said 429: slow down, try again after a while."""

    def __init__(self, path, retry_after):
        super().__init__(f"429 Too Many Requests for {path} (retry after {retry_after} s)")
        self.retry_after = retry_after


def _get_json(path):
    try:
        with _opener.open(BASE_URL + path, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        retry_after = float(error.headers.get("Retry-After", 1))
        status = error.code
        error.close()
        if status == 429:
            raise TooManyRequests(path, retry_after) from None
        raise


def list_boards():
    return _get_json("/boards")


def fetch_board(board_id):
    """One request. Raises TooManyRequests if the site says slow down."""
    return _get_json(f"/boards/{board_id}")


def fetch_politely(board_id, max_tries=3):
    """Like fetch_board, but waits and tries again when the site says 429."""
    for attempt in range(1, max_tries + 1):
        try:
            return fetch_board(board_id)
        except TooManyRequests as error:
            if attempt == max_tries:
                raise
            time.sleep(error.retry_after)
