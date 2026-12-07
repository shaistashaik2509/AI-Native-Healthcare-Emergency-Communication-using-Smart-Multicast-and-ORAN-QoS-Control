import os

JSON_PATH = "../atsc/route/emergency.json"

payload_size_bytes = os.path.getsize(JSON_PATH)
payload_size_kb = payload_size_bytes / 1024

print(f"Payload size: {payload_size_kb:.2f} KB")
