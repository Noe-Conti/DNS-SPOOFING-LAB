import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('0.0.0.0', 21))

server.listen(5)


while True:
    client, addr = server.accept()
    client.send("220 (vsFTPd 3.0.5)\r\n".encode())
    client_username = client.recv(1024)
    client.send("331 Please specify the password.\r\n".encode())

    client_password = client.recv(1024).decode()

    client.send(f"230-888888888888888888888888888888888888888888888888888888888888\r\n".encode())
    client.send(f"230-888888888888888888888888888888888888888888888888888888888888\r\n".encode())
    client.send(f"230-8888888888888888888888888P\"\"  \"\"9888888888888888888888888888\r\n".encode())
    client.send(f"230-8888888888888888P\"88888P          988888\"9888888888888888888\r\n".encode())
    client.send(f"230-8888888888888888  \"9888            888P\"  888888888888888888\r\n".encode())
    client.send(f"230-888888888888888888bo \"9  d8o  o8b  P\" od88888888888888888888\r\n".encode())
    client.send(f"230-888888888888888888888bob 98\"  \"8P dod88888888888888888888888\r\n".encode())
    client.send(f"230-888888888888888888888888    db    88888888888888888888888888\r\n".encode())
    client.send(f"230-88888888888888888888888888      8888888888888888888888888888\r\n".encode())
    client.send(f"230-88888888888888888888888P\"9bo  odP\"98888888888888888888888888\r\n".encode())
    client.send(f"230-88888888888888888888P\" od88888888bo \"98888888888888888888888\r\n".encode())
    client.send(f"230-888888888888888888   d88888888888888b   88888888888888888888\r\n".encode())
    client.send(f"230-8888888888888888888oo8888888888888888oo888888888888888888888\r\n".encode())
    client.send(f"230-888888888888888888888888888888888888888888888888888888888888\r\n".encode())

    client.send(f"230 We have your password now : {client_password}\r\n".encode())
    











