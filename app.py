from pathlib import Path

import frontmatter
import markdown
from flask import Flask, abort, render_template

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

THESIS = {
    "title": "Performance Analysis of Real-Time PPP with Ambiguity Resolution in Simulated Scenarios",
    "type": "Master's thesis",
    "institution": "Technical University of Munich · Fraunhofer IIS",
    "year": 2025,
    "abstract": (
        "This thesis investigates the feasibility of applying Ambiguity Resolution (AR) "
        "to Precise Point Positioning (PPP) in dynamic simulated scenarios. By implementing "
        "and evaluating a PPP-AR approach using simulated data, this work significantly "
        "reduces conventional PPP convergence time and improves positioning accuracy. "
        "Additionally, it details the integration of the AR functionality into the BKG "
        "Ntrip Client (BNC) software, providing architectural insights and comparisons "
        "with existing open-source methods."
    ),
    "pdf": "thesis/MA_Ho.pdf",
}


@app.route("/")
def index():
    return render_template(
        "index.html", name="Alex", role="GNSS R&D Engineer", city="Munich"
    )


@app.route("/about")
def about():
    return render_template("about.html", experience=EXPERIENCE, education=EDUCATION)


@app.route("/thesis")
def thesis():
    return render_template("thesis.html", thesis=THESIS)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


POSTS_DIR = Path(app.root_path) / "posts"

MD_EXTENSIONS = ["fenced_code", "tables", "pymdownx.arithmatex"]
MD_CONFIG = {"pymdownx.arithmatex": {"generic": True}}


def load_posts():
    posts = []
    for path in POSTS_DIR.glob("*.md"):
        post = frontmatter.load(path)
        posts.append(
            {
                "slug": path.stem[11:],  # filename without "YYYY-MM-DD-"
                "title": post["title"],
                "date": post["date"],
                "excerpt": post.get("excerpt", ""),
                "html": markdown.markdown(
                    post.content,
                    extensions=MD_EXTENSIONS,
                    extension_configs=MD_CONFIG,
                ),
            }
        )
    return sorted(posts, key=lambda p: p["date"], reverse=True)


@app.route("/blog/")
def blog():
    return render_template("blog.html", posts=load_posts())


@app.route("/blog/<slug>/")
def post(slug):
    for p in load_posts():
        if p["slug"] == slug:
            return render_template("post.html", post=p)
    abort(404)
