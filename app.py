from flask import Flask, render_template, request
import os
import math

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    result = ""

    if request.method == "POST":
        try:
            module = request.form["module"]
            a = float(request.form["a"])
            b = float(request.form["b"])

            if not math.isfinite(a) or not math.isfinite(b) or b <= 0 or a < 0:
                result = "Please enter valid numbers."

            elif module == "attendance" and (not a.is_integer() or not b.is_integer()):
                result = "Class counts must be whole numbers."

            elif module == "study" and not b.is_integer():
                result = "Available days must be a whole number."

            elif module == "attendance":
                if a > b:
                    result = "Attended classes cannot exceed total classes."
                else:
                    result = f"Attendance: {(a / b) * 100:.2f}%"

            elif module == "grade":
                if a > b:
                    result = "Obtained marks cannot exceed total marks."
                else:
                    result = f"Marks percentage: {(a / b) * 100:.2f}%"

            elif module == "study":
                result = f"Study {a / b:.2f} hours per day."

        except (ValueError, KeyError):
            result = "Please enter valid numbers."

    return render_template("index.html", result=result)

@app.route("/health")
def health():
    return {"status": "healthy", "revision": os.getenv("APP_REVISION", "local")}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
