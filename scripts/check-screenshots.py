"""Require genuine PNG files for the selected successful browser scenarios."""
import sys
from pathlib import Path

expected = {
    "UI01-catalogue.png",
    "UI02-invalid-login.png",
    "UI18-cart-total.png",
    "UI20-quantity-validation.png",
    "UI23-order-confirmation.png",
    "UI27-order-history.png",
    "UI30-task-creation.png",
    "UI33-completed-task.png",
}
directory = Path(sys.argv[1])
actual = {file.name for file in directory.glob("*.png")}
if actual != expected:
    sys.exit(f"Screenshot inventory mismatch: missing={expected - actual}, extra={actual - expected}")
for name in sorted(expected):
    data = (directory / name).read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) < 1000:
        sys.exit(f"Invalid or incomplete PNG: {name}")
    print(f"{name}: {len(data)} bytes")
print(f"Verified {len(expected)} browser screenshot files.")
