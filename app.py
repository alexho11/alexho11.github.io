from flask import Flask, render_template

app = Flask(__name__)

EXPERIENCE = [
    {
        "period": "2026.01 – now",
        "role": "GNSS R&D Engineer",
        "org": "Trimble Inc., Munich",
    },
    {
        "period": "2025.04 – 2025.11",
        "role": "Master Thesis Student",
        "org": "Fraunhofer IIS, Nuremberg",
    },
    {
        "period": "2021.09 – 2024.10",
        "role": "Working Student",
        "org": "Robert Bosch GmbH, Abstatt",
    },
    {
        "period": "2020.10 – 2021.08",
        "role": "Teaching Assistant",
        "org": "University of Stuttgart",
    },
]

EDUCATION = [
    {
        "period": "2023.10 – 2025.12",
        "degree": "M.Sc. in ESPACE (Navigation)",
        "school": "Technical University of Munich",
    },
    {
        "period": "2019.10 – 2022.10",
        "degree": "B.Sc. in Geodesy",
        "school": "University of Stuttgart",
    },
]


@app.route("/")
def index():
    return render_template(
        "index.html", name="Alex", role="GNSS R&D Engineer", city="Munich"
    )


@app.route("/about")
def about():
    return render_template("about.html", experience=EXPERIENCE, education=EDUCATION)
