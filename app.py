from flask import Flask, render_template, request
from openpyxl import Workbook, load_workbook
import os
from datetime import datetime

app = Flask(__name__)

EXCEL_FILE = "phishing_log.xlsx"
IMAGE_FOLDER = "captured_images"

# Create image folder if not exists
if not os.path.exists(IMAGE_FOLDER):
    os.makedirs(IMAGE_FOLDER)

# Create Excel file if not exists
if not os.path.exists(EXCEL_FILE):
    wb = Workbook()
    ws = wb.active
    ws.append(["Date","Time","Latitude","Longitude","URL","Result","Image"])
    wb.save(EXCEL_FILE)


# ---------------- PHISHING DETECTION ---------------- #

def detect_phishing(url):

    suspicious_words = [
        "login","verify","bank","secure",
        "update","account","password","otp"
    ]

    # Not HTTPS
    if not url.startswith("https"):
        return "PHISHING"

    # Suspicious symbols
    if "@" in url or url.count(".") > 3:
        return "PHISHING"

    # Suspicious keywords
    for word in suspicious_words:
        if word in url.lower():
            return "PHISHING"

    return "SAFE"


# ---------------- HOME PAGE ---------------- #

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- QR SCAN ---------------- #

@app.route("/scan", methods=["POST"])
def scan():

    url = request.form["url"]
    lat = request.form["lat"]
    lon = request.form["lon"]
    image = request.files["image"]

    result = detect_phishing(url)

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    image_path = ""

    # Only if phishing
    if result == "PHISHING":

        filename = "phishing_" + now.strftime("%Y%m%d_%H%M%S") + ".png"
        image_path = os.path.join(IMAGE_FOLDER, filename)

        image.save(image_path)

        # Save to Excel
        wb = load_workbook(EXCEL_FILE)
        ws = wb.active
        ws.append([date,time,lat,lon,url,result,image_path])
        wb.save(EXCEL_FILE)

    return result


# ---------------- RUN SERVER ---------------- #

if __name__ == "__main__":
    app.run(debug=True)