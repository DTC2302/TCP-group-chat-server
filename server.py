import socket
import threading
import os
import select

clients = []

def broadcast(connection, msg):
    msg = msg.encode()
    for c in clients:
        if (c==connection):
            continue
        c.send(msg)

def clientListen(connection):
    connection.send("please enter the name to go by this session.>".encode())
    name = connection.recv(1024).decode()
    print(f"{name} connected")
    broadcast(connection, f"{name} connected")
    while True:
        if (select.select([connection],[],[])[0]):
            msg = connection.recv(1024).decode()
            if (msg=='exit'):
                break
            print(f"{name}: {msg}")
            broadcast(connection, f"{name}: {msg}")

    clients.remove(connection)
    print(f"{name} disconnected")
    broadcast(connection, f"{name} disconnected")
    connection.close()

def waitForConnection(server):
    while True:
        server.listen()
        connection, address = server.accept()
        print(connection, address)
        clients.append(connection)
        listen = threading.Thread(target=clientListen, args=(connection, ))
        listen.start()


if (os.path.isfile("settings.txt")):
    try:
        with open("settings.txt") as f:
            lines = f.read().split("\n")
            HOST = lines[0].split(":")[-1]
            PORT = int(lines[1].split(":")[-1])
    except:
        print("Your settings.txt may be formated incorrectly please ensure it follows this format: \n HOST:x.x.x.x \n PORT:xxx")
else:
    print("could not find settings.txt, please ensure you have a settings.txt in the running directory with the following format: \n HOST:x.x.x.x \n PORT:xxx")

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((HOST,PORT))
connect = threading.Thread(target=waitForConnection, args=(server,))
connect.start()