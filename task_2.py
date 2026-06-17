def shift_left(b):
    return ((b << 2) | (b >> 6)) & 255


def shift_right(b):
    return ((b >> 2) | (b << 6)) & 255


def encrypt_file(input_path, output_path, key):
    f = open(input_path, "rb")
    original = f.read()
    f.close()

    encrypted = []
    for b in original:
        encrypted.append(shift_left(b) ^ key)

    f = open(output_path, "wb")
    f.write(bytes(encrypted))
    f.close()


def decrypt_file(input_path, output_path, key):
    f = open(input_path, "rb")
    encrypted = f.read()
    f.close()

    decrypted = []
    for b in encrypted:
        decrypted.append(shift_right(b ^ key))

    f = open(output_path, "wb")
    f.write(bytes(decrypted))
    f.close()


def main():
    import os
    if not os.path.exists("resource"):
        os.mkdir("resource")

    with open("resource/original.txt", "w") as f:
        f.write("Hello, World! This is a test file for encryption.")

    key = 85
    encrypt_file("resource/original.txt", "resource/encrypted.bin", key)
    decrypt_file("resource/encrypted.bin", "resource/decrypted.txt", key)

    print("Файлы созданы в папке resource.")
    print("Оригинал и decrypted.txt должны совпадать.")


if __name__ == "__main__":
    main()