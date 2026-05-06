from flask import Flask, render_template, request
import yt_dlp
import os
import shutil

app = Flask(__name__)

DOWNLOAD_PATH = os.path.join(os.path.expanduser("~"), "Downloads")

def has_ffmpeg():
    return shutil.which("ffmpeg") is not None

# 🔍 get available qualities
def get_qualities(url):
    ydl_opts = {'quiet': True}
    qualities = set()

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

        for f in info.get("formats", []):
            if f.get("height"):
                qualities.add(f.get("height"))

    return sorted(list(qualities))


@app.route("/", methods=["GET", "POST"])
def index():
    title = ""
    message = ""
    qualities = []

    if request.method == "POST":
        url = request.form.get("url")
        action = request.form.get("action")

        try:
            # 👉 Step 1: Fetch qualities
            if action == "fetch":
                qualities = get_qualities(url)
                message = "Select quality"

            # 👉 Step 2: Download
            elif action == "download":
                quality = request.form.get("quality")

                if has_ffmpeg():
                    format_code = f"bv*[height<={quality}]+ba/best"
                else:
                    format_code = f"best[height<={quality}]"

                ydl_opts = {
                    'format': format_code,
                    'outtmpl': os.path.join(DOWNLOAD_PATH, '%(title).50s.%(ext)s'),
                    'merge_output_format': 'mp4',
                    'nopart': True,
                    'overwrites': True,
                }

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    title = info.get("title", "")

                message = f"Downloaded in {quality}p ✅"

        except Exception as e:
            message = "Error: " + str(e)

    return render_template("index.html", title=title, message=message, qualities=qualities)


if __name__ == "__main__":
    app.run(debug=True)