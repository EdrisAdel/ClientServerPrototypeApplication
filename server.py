import socket
import threading
import os
from datetime import datetime

HOST = 'localhost'
PORT = 12345
MAX_CLIENTS = 10
REPO_PATH = 'repo'

clients = {}
lock = threading.Lock()
client_count = 0

def handle_client(conn, addr, name):
    with lock:
        clients[name] = {"address": addr, "connected": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "disconnected": None}
    print(f"[CONNECTED] {name} from {addr}")

    while True:
        try:
            data = conn.recv(1024).decode()
            if not data:
                break
            cmd = data.strip().lower()

            if cmd == "exit":
                with lock:
                    clients[name]["disconnected"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[DISCONNECTED] {name}")
                break

            elif cmd == "status":
                with lock:
                    status_msg = "\n".join([f"{n}: {info}" for n, info in clients.items()])
                conn.sendall(status_msg.encode())

            elif cmd == "list":
                if not os.path.exists(REPO_PATH):
                    conn.sendall("Repository not found".encode())
                else:
                    files = os.listdir(REPO_PATH)
                    if files:
                        conn.sendall("\n".join(files).encode())
                    else:
                        conn.sendall("Repository is empty".encode())

            elif os.path.exists(os.path.join(REPO_PATH, data)):
                filepath = os.path.join(REPO_PATH, data)
                with open(filepath, "rb") as f:
                    chunk = f.read(1024)
                    while chunk:
                        conn.sendall(chunk)
                        chunk = f.read(1024)
                conn.sendall(b"<<EOF>>")  # end of file marker

            else:
                conn.sendall(f"{data} ACK".encode())

        except Exception as e:
            print(f"[ERROR] {name}: {e}")
            break

    conn.close()
    with lock:
        del clients[name]

def start_server():
    global client_count
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(MAX_CLIENTS)
    print(f"[LISTENING] Server started on {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()
        with lock:
            if len(clients) >= MAX_CLIENTS:
                conn.sendall("Server full. Try again later.".encode())
                conn.close()
                continue
            client_count += 1
            name = f"Client{client_count:02d}"
        conn.sendall(f"Welcome {name}".encode())
        thread = threading.Thread(target=handle_client, args=(conn, addr, name))
        thread.start()

start_server()
