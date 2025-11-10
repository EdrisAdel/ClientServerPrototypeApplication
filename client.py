import socket
import os

HOST = 'localhost'
PORT = 12345

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

welcome = client.recv(1024).decode()
print(welcome)

while True:
    msg = input("You: ")
    client.sendall(msg.encode())

    if msg.lower() == "exit":
        break

    data = b""
    while True:
        part = client.recv(1024)
        if b"<<EOF>>" in part:
            data += part.replace(b"<<EOF>>", b"")
            break
        if len(part) < 1024:
            data += part
            break
        data += part
    
    response = data.decode(errors="ignore")

    if msg.lower() == "list" or msg.lower() == "status":
        print("Server:", response)
    elif msg.lower() == "exit":
        print("Disconnected from server.")
        break
    elif response.startswith("File not found") or response.endswith("ACK"):
        print("Server:", response)
    else:
        try:
            with open(f"downloaded_{msg}", "wb") as f:
                f.write(data)
            print(f"File '{msg}' downloaded successfully.")
        except Exception as e:
            print("Server:", response)

client.close()
