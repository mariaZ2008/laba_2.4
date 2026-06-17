import socket
import os
import sys


def recv_until(sock, delimiter):
    data = b''
    while not data.endswith(delimiter):
        packet = sock.recv(1)
        if not packet:
            return b''
        data += packet
    return data


def recv_exact(sock, n):
    data = b''
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            break
        data += packet
    return data


def encrypt_data(data_bytes, key):
    encrypted = []
    for b in data_bytes:
        shifted = ((b << 2) | (b >> 6)) & 255
        encrypted.append(shifted ^ key)
    return bytes(encrypted)


def validate_json(s):
    s = s.strip()
    if not s: return False
    if s.count('{') != s.count('}'): return False
    if s.count('[') != s.count(']'): return False
    if s[0] == '{' and s[-1] != '}': return False
    if s[0] == '[' and s[-1] != ']': return False
    return True


def validate_xml(s):
    if s.count('<') != s.count('>'): return False
    stack = []
    i = 0
    while i < len(s):
        if s[i] == '<':
            if i + 1 < len(s) and s[i + 1] == '/':
                j = i + 2
                while j < len(s) and s[j] != '>': j += 1
                close_tag = s[i + 2:j]
                if not stack or stack[-1] != close_tag: return False
                stack.pop()
                i = j + 1
            elif i + 1 < len(s) and s[i + 1] != '?':
                j = i + 1
                while j < len(s) and s[j] != '>' and s[j] != ' ': j += 1
                open_tag = s[i + 1:j]
                stack.append(open_tag)
                while j < len(s) and s[j] != '>': j += 1
                i = j + 1
            else:
                i += 1
        else:
            i += 1
    return len(stack) == 0


def start_server():
    if not os.path.exists('resource'):
        os.mkdir('resource')

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('localhost', 8888))
    server.listen()
    print("[*] Сервер запущен на localhost:8888")

    while True:
        client, addr = server.accept()
        print("[*] Подключен клиент:", addr)

        try:
            cmd = recv_until(client, b'\n').decode().strip()

            if cmd == 'UPLOAD':
                name = recv_until(client, b'\n').decode().strip()
                size_str = recv_until(client, b'\n').decode().strip()
                size = int(size_str)

                data = recv_exact(client, size)

                content = data.decode('utf-8', errors='ignore')
                is_valid = False
                if name.endswith('.json'):
                    is_valid = validate_json(content)
                elif name.endswith('.xml'):
                    is_valid = validate_xml(content)

                if not is_valid:
                    client.send(b"ERROR: Invalid file\n")
                else:
                    encrypted = encrypt_data(data, 85)
                    bin_name = "encrypted_" + name + ".bin"
                    with open(os.path.join('resource', bin_name), 'wb') as f:
                        f.write(encrypted)
                    client.send(b"OK: File uploaded and encrypted\n")

            elif cmd == 'DOWNLOAD':
                name = recv_until(client, b'\n').decode().strip()
                filepath = os.path.join('resource', name)

                if os.path.exists(filepath):
                    with open(filepath, 'rb') as f:
                        file_data = f.read()
                    client.send(str(len(file_data)).encode() + b'\n')

                    ready = recv_until(client, b'\n').decode().strip()
                    if ready == 'READY':
                        client.sendall(file_data)
                else:
                    client.send(b"NOT_FOUND\n")

        except Exception as e:
            print("Ошибка сервера:", e)
        finally:
            client.close()


def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(('localhost', 8888))
    print("Подключен к серверу")
    print("Команды: upload <файл> , download <файл> , exit")

    while True:
        cmd = input("> ")

        if cmd == 'exit':
            break

        parts = cmd.split()
        if len(parts) < 2:
            print("Нужно: upload <файл> или download <файл>")
            continue

        action = parts[0]
        name = parts[1]

        if action == 'upload':
            if not os.path.exists(name):
                print("Файл не найден!")
                continue

            client.send(b'UPLOAD\n')
            client.send(name.encode() + b'\n')

            f = open(name, "rb")
            data = f.read()
            f.close()

            client.send(str(len(data)).encode() + b'\n')
            client.send(data)

            resp = recv_until(client, b'\n').decode().strip()
            print(resp)

        elif action == 'download':
            client.send(b'DOWNLOAD\n')
            client.send(name.encode() + b'\n')

            resp = recv_until(client, b'\n').decode().strip()

            if resp == 'NOT_FOUND':
                print("Файл не найден")
            else:
                size = int(resp)
                client.send(b'READY\n')

                data = b''
                while len(data) < size:
                    packet = client.recv(4096)
                    if not packet:
                        break
                    data = data + packet

                f = open("downloaded_" + name, "wb")
                f.write(data)
                f.close()
                print("Скачан:", name)

        else:
            print("Неизвестная команда")

    client.close()
    print("Отключено")


def main():
    if not os.path.exists('resource'):
        os.mkdir('resource')

    if len(sys.argv) > 1 and sys.argv[1] == 'server':
        start_server()
    else:
        start_client()


if __name__ == "__main__":
    main()