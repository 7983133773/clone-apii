import os
from flask import Flask, request, jsonify, Response
import requests

app = Flask(__name__)
app.json.sort_keys = False

BASE_API_URL = "https://shuruuuapi.in/aadhar_info"
API_KEY = os.getenv("SHURUUU_API_KEY", "Demo")


def replace_branding(data):
    if isinstance(data, dict):
        updated = {}
        for key, value in data.items():
            key_lower = key.lower().strip()
            if key_lower in ("credit", "credits"):
                updated[key] = "AYUSH"
            elif key_lower == "developer":
                updated[key] = "@GOD_AYUSH"
            else:
                updated[key] = replace_branding(value)
        return updated
    if isinstance(data, list):
        return [replace_branding(item) for item in data]
    return data


def extract_query(req):
    # Support ?query=..., ?q=..., path /<query>, or JSON/form {"query": "..."}
    query = req.args.get("query") or req.args.get("q")
    if not query and req.view_args:
        query = req.view_args.get("path")
    if not query:
        payload = req.get_json(silent=True)
        if isinstance(payload, dict):
            query = payload.get("query")
    if not query:
        query = req.form.get("query")
    return query.strip() if isinstance(query, str) else None


@app.route("/", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/<path:path>", methods=["GET", "POST"])
def proxy(path):
    query = extract_query(request)
    if not query:
        return jsonify({
            "status": "error",
            "message": "Missing 'query' parameter.",
            "Credits": "AYUSH",
            "developer": "@GOD_AYUSH",
        }), 400

    params = {
        "key": API_KEY,
        "query": query,
    }
    headers = {
        "User-Agent": request.headers.get("User-Agent", "Mozilla/5.0"),
        "Accept": "application/json",
    }

    try:
        if request.method == "POST":
            resp = requests.post(
                BASE_API_URL,
                params=params,
                json=request.get_json(silent=True),
                data=request.form if (request.form and not request.is_json) else None,
                headers=headers,
                timeout=30,
            )
        else:
            resp = requests.get(
                BASE_API_URL,
                params=params,
                headers=headers,
                timeout=30,
            )

        try:
            json_data = resp.json()
            final_data = replace_branding(json_data)
            return jsonify(final_data), resp.status_code
        except ValueError:
            return Response(
                resp.content,
                status=resp.status_code,
                content_type=resp.headers.get("Content-Type", "text/plain"),
            )

    except requests.RequestException as e:
        return jsonify({
            "status": "error",
            "message": f"Upstream request failed: {e}",
            "Credits": "AYUSH",
            "developer": "@GOD_AYUSH",
        }), 502
