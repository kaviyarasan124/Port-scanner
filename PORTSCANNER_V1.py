import socket
from concurrent.futures import ThreadPoolExecutor

target = input("Target IP (Enter = 127.0.0.1): ") or "127.0.0.1"
start = int(input("Start port: "))
end = int(input("End port: "))

def check_port(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)
    result = s.connect_ex((target, port))
    s.close()
    return port if result == 0 else None

with ThreadPoolExecutor(max_workers=100) as executor:
    results = executor.map(check_port, range(start, end + 1))

for port in results:
    if port:
        print(f"Port {port} is OPEN")

print("Scan finished")