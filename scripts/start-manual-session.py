"""Start an isolated target and prepare a fresh account for human UI testing.

Run from the repository root: python scripts/start-manual-session.py
This is a setup helper, not a test runner. It does not record any pass results.
"""
import json
import sys
import tempfile
import threading
import uuid
import webbrowser
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.server import create_server


def main():
    with tempfile.TemporaryDirectory(prefix="qualitylab-manual-") as directory:
        server = create_server(str(Path(directory) / "manual.db"))
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        base = f"http://127.0.0.1:{server.server_port}"
        password = "practice-password-123"

        def account():
            username = "manual_" + uuid.uuid4().hex[:12]
            data = json.dumps({"username": username, "password": password}).encode()
            request = Request(
                base + "/api/auth/register",
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(request, timeout=5) as response:
                if response.status != 201:
                    raise RuntimeError(f"Registration failed: {response.status}")
            print(f"Username: {username}\nPassword: {password}", flush=True)

        try:
            print(f"Local target: {base}")
            account()
            webbrowser.open(base)
            print("Use a fresh private browser window for each new account.")
            print("Record observations in the manual execution log and capture plan.")
            print("Enter n for a new account, or q to stop and delete the test database.")
            while True:
                answer = input("Manual session [n/q]: ").strip().lower()
                if answer == "q":
                    break
                if answer == "n":
                    account()
        except (KeyboardInterrupt, EOFError):
            pass
        finally:
            server.shutdown()
            server.server_close()
            worker.join(timeout=5)


if __name__ == "__main__":
    main()
