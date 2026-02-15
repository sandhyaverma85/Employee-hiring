from flask import Flask, render_template, request, redirect, session
import re, os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "docx"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ---------------- HELPER FUNCTION ----------------
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# ---------------- PHONE VALIDATION ----------------
def valid_phone(phone):
    # exactly 10 digits and only numbers
    if not phone.isdigit() or len(phone) != 10:
        return False
    # all digits must be different
    if len(set(phone)) != 10:
        return False
    return True

# ---------------- STEP 1 ----------------
@app.route("/", methods=["GET", "POST"])
def step1():
    error = None

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]

        if not re.match(r"^[A-Za-z ]+$", name):
            error = "Name must contain only alphabets"

        elif not valid_phone(phone):
            error = "Phone number must be exactly 10 digits and all digits must be different"

        else:
            session["name"] = name
            session["email"] = email
            session["phone"] = phone
            return redirect("/step2")

    return render_template("step1.html", error=error)

# ---------------- STEP 2 ----------------
@app.route("/step2", methods=["GET", "POST"])
def step2():
    error = None

    if request.method == "POST":
        role = request.form["role"]
        experience = request.form["experience"]

        if not experience.isdigit():
            error = "Experience must be a number"
        else:
            session["role"] = role
            session["experience"] = experience
            return redirect("/step3")

    return render_template("step2.html", error=error)

# ---------------- STEP 3 ----------------
@app.route("/step3", methods=["GET", "POST"])
def step3():
    error = None

    if request.method == "POST":
        file = request.files["resume"]

        if file.filename == "":
            error = "Please select a file"
        elif not allowed_file(file.filename):
            error = "Only PDF or DOCX allowed"
        else:
            filename = secure_filename(file.filename)
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            session["resume"] = filename
            return redirect("/review")

    return render_template("step3.html", error=error)

# ---------------- REVIEW PAGE ----------------
@app.route("/review")
def review():
    return render_template("review.html", data=session)

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)