from flask import Flask, request, jsonify, Response
import requests

app = Flask(__name__)
app.json.sort_keys = False

# Jis bhi API ko lagana ho, bas yahan uska URL paste kar do
ORIGINAL_API = "http://shuruuuapi.in/imei_info?key=Ayushhbabyy""


def replace_branding(data):
    if isinstance(data, dict):
        updated = {}
        for key, value in data.items():
            key_lower = key.lower()
            if key_lower == "credit":
                updated[key] = "AYUSH"
            elif key_lower == "developer":
                updated[key] = "@GOD_AYUSH"
            else:
                updated[key] = replace_branding(value)
        return updated
    elif isinstance(data, list):
        return [replace_branding(item) for item in data]
    return data


@app.route("/", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/<path:path>", methods=["GET", "POST"])
def proxy(path):
    try:
        params = request.args.to_dict(flat=False)
        headers = {
            "User-Agent": request.headers.get("User-Agent", "Mozilla/5.0")
        }

        if request.method == "POST":
            resp = requests.post(
                ORIGINAL_API,
                params=params,
                json=request.get_json(silent=True),
                data=request.form if not request.is_json else None,
                headers=headers,
                timeout=9,
            )
        else:
            resp = requests.get(
                ORIGINAL_API,
                params=params,
                headers=headers,
                timeout=9,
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

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e),
            "credit": "AYUSH",
            "developer": "@GOD_AYUSH"
        }), 500
