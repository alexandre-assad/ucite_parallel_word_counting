import os
import urllib.request

DATA_DIR = "data"

os.makedirs(DATA_DIR, exist_ok=True)

books = {
    "alice.txt": "https://www.gutenberg.org/cache/epub/11/pg11.txt",
    "frankenstein.txt": "https://www.gutenberg.org/cache/epub/84/pg84.txt",
    "pride_prejudice.txt": "https://www.gutenberg.org/cache/epub/1342/pg1342.txt",
    "romeo_juliet.txt": "https://www.gutenberg.org/cache/epub/1513/pg1513.txt",
    "moby_dick.txt": "https://www.gutenberg.org/cache/epub/2701/pg2701.txt",
}


def download_corpus():
    for filename, url in books.items():
        filepath = os.path.join(DATA_DIR, filename)

        if not os.path.exists(filepath):
            print(f"Download of {filename}...")
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with (
                    urllib.request.urlopen(req) as response,
                    open(filepath, "wb") as out_file,
                ):
                    out_file.write(response.read())
                print(f"Success : ({os.path.getsize(filepath) / 1024:.1f} KB)")
            except Exception as e:
                print(f" Error while Downloading :{filename}: {e}")
        else:
            print(f"File {filename} already exist.")


if __name__ == "__main__":
    download_corpus()
