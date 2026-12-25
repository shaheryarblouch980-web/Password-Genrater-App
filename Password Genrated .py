import math
import secrets
import string
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

GROUPS = {
    "lower": ("Small letters (a-z)", string.ascii_lowercase),
    "upper": ("Capital letters (A-Z)", string.ascii_uppercase),
    "digits": ("Numbers (0-9)", string.digits),
    "symbols": ("Symbols (!@#$)", "!@#$"),
}


def make_password(length, groups):
    """Use at least one character from every chosen group."""
    chars = [secrets.choice(g) for g in groups]
    pool = "".join(groups)
    chars += [secrets.choice(pool) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def build_page(length=16, chosen=tuple(GROUPS), result=""):
    boxes = "".join(
        f'<label><input type="checkbox" name="{key}" '
        f'{"checked" if key in chosen else ""}> {text}</label>'
        for key, (text, _) in GROUPS.items()
    )
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Password Generator</title>
<style>
  body {{ font-family: Segoe UI, sans-serif; background: #e8eef5; color: #14213d; }}
  main {{ max-width: 420px; margin: 50px auto; background: white; padding: 28px; border-radius: 14px; }}
  label {{ display: block; margin: 10px 0; }}
  input[type=range] {{ width: 100%; }}
  button {{ background: #14213d; color: white; border: 0; padding: 12px; border-radius: 8px; width: 100%; cursor: pointer; margin-top: 10px; }}
  .result {{ font: 20px Consolas, monospace; background: #fff3c4; padding: 14px; word-break: break-all; margin-top: 18px; }}
</style>
</head>
<body>
<main>
  <h1>🔐 Password Generator</h1>
  <form method="post">
    <label>Length: <b id="len">{length}</b>
      <input type="range" name="length" min="8" max="64" value="{length}"
             oninput="document.getElementById('len').textContent = this.value">
    </label>
    {boxes}
    <button>Generate password</button>
  </form>
  {result}
</main>
</body>
</html>"""


class App(BaseHTTPRequestHandler):
    def send_page(self, html):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def do_GET(self):
        self.send_page(build_page())

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        data = parse_qs(self.rfile.read(size).decode())
        length = max(8, min(64, int(data.get("length", ["16"])[0])))
        chosen = [key for key in GROUPS if key in data]

        if not chosen:
            result = "<p>Tick at least one box, then try again.</p>"
        else:
            groups = [GROUPS[key][1] for key in chosen]
            password = make_password(length, groups)
            bits = length * math.log2(len("".join(groups)))
            label = "Weak" if bits < 50 else "Good" if bits < 75 else "Strong"
            result = (
                f'<div class="result" id="pw">{password}</div>'
                f"<p>Strength: <b>{label}</b></p>"
                "<button onclick=\"navigator.clipboard.writeText("
                "document.getElementById('pw').textContent);"
                "this.textContent='Copied'\">Copy password</button>"
            )
        self.send_page(build_page(length, chosen, result))


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 0), App)  # 0 = pick any free port
    url = f"http://localhost:{server.server_port}"
    print("App is running at", url)
    print("Press Ctrl + C to stop.")
    webbrowser.open(url)
    server.serve_forever()