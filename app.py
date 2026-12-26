
import os
import json
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, request, render_template_string

app = Flask(__name__)

# Read the data directory from the environment.
DATA_DIR = Path(os.environ.get("DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Store all submissions in one JSON file.
DATA_FILE = DATA_DIR / "submissions.json"

PAGE = """
<!doctype html>
<html>
<head>
    <title>Assignment Submission Portal</title>
    <style>
        body {
            font-family: Arial;
            max-width: 850px;
            margin: 40px auto;
            padding: 0 16px;
        }
        input {
            display: block;
            width: 100%;
            padding: 10px;
            margin: 7px 0 15px;
            box-sizing: border-box;
        }
        button {
            padding: 10px 18px;
            background: #1457a6;
            color: white;
            border: 0;
            cursor: pointer;
        }
        .error { color: #b00020; }
        .success { color: #08752c; }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        td, th {
            border: 1px solid #ddd;
            padding: 9px;
            text-align: left;
        }
    </style>
</head>
<body>

<h1>Assignment Submission Portal</h1>

{% if message %}
<p class="{{ 'error' if error else 'success' }}">
    {{ message }}
</p>
{% endif %}

<form method="post" action="/submit">
    <label>Student name</label>
    <input name="name" required>

    <label>Registration number</label>
    <input name="registration_number" required>

    <label>Assignment title</label>
    <input name="assignment_title" required>

    <label>Submission URL</label>
    <input name="submission_url" required
           placeholder="https://example.com/assignment">

    <button type="submit">Submit Assignment</button>
</form>

<h2>Saved submissions</h2>

{% if submissions %}
<table>
    <tr>
        <th>Name</th>
        <th>Registration</th>
        <th>Assignment</th>
        <th>URL</th>
    </tr>
    {% for s in submissions %}
    <tr>
        <td>{{ s.name }}</td>
        <td>{{ s.registration_number }}</td>
        <td>{{ s.assignment_title }}</td>
        <td><a href="{{ s.submission_url }}">
            {{ s.submission_url }}
        </a></td>
    </tr>
    {% endfor %}
</table>
{% else %}
<p>No submissions yet.</p>
{% endif %}

</body>
</html>
"""


def get_data_file():
    data_dir = Path(app.config.get("DATA_DIR", DATA_DIR))
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "submissions.json"


def get_submissions():
    file_path = get_data_file()

    if not file_path.exists():
        return []

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_submissions(submissions):
    file_path = get_data_file()

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(submissions, file, indent=4)


def validate_submission(data):

    required = [
        "name",
        "registration_number",
        "assignment_title",
        "submission_url"
    ]

    for field in required:
        if not str(data.get(field, "")).strip():
            return f"{field.replace('_', ' ').title()} is required."

    parsed = urlparse(str(data["submission_url"]).strip())

    if (
        parsed.scheme not in ("http", "https")
        or not parsed.netloc
        or "." not in parsed.netloc
    ):
        return "Please enter a valid HTTP or HTTPS submission URL."

    # TEMPORARY DEFECT FOR JENKINS PIPELINE TESTING
    return "Temporary testing defect."

    return None


@app.get("/")
def home():
    return render_template_string(
        PAGE,
        submissions=get_submissions(),
        message=None,
        error=False
    )


@app.post("/submit")
def submit():

    data = {
        key: request.form.get(key, "").strip()
        for key in [
            "name",
            "registration_number",
            "assignment_title",
            "submission_url"
        ]
    }

    error = validate_submission(data)

    if error:
        return render_template_string(
            PAGE,
            submissions=get_submissions(),
            message=error,
            error=True
        ), 400

    submissions = get_submissions()
    submissions.append(data)
    save_submissions(submissions)

    return render_template_string(
        PAGE,
        submissions=submissions,
        message="Assignment submitted successfully.",
        error=False
    ), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
