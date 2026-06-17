def bytes_to_int(bytes_data):
    result = 0
    for i in range(len(bytes_data)):
        result = result + (bytes_data[i] << (i * 8))
    return result


def create_test_file():
    import os
    if not os.path.exists("resource"):
        os.mkdir("resource")

    header = b'DATA' + bytes([1, 0]) + bytes([2, 0, 0, 0])

    rec1 = bytes([0] * 8) + bytes([101, 0, 0, 0]) + bytes([246, 9]) + bytes([1])

    rec2 = bytes([0] * 8) + bytes([102, 0, 0, 0]) + bytes([106, 255]) + bytes([0])

    with open("resource/data.bin", "wb") as f:
        f.write(header + rec1 + rec2)


def main():
    create_test_file()

    file = open("resource/data.bin", "rb")
    signature = file.read(4)

    if signature == b'DATA':
        version = bytes_to_int(file.read(2))
        num_records = bytes_to_int(file.read(4))

        print(f"Версия: {version}, Записей: {num_records}")

        temp_list = []
        active_flags = 0

        for i in range(num_records):
            record = file.read(15)  # 8 + 4 + 2 + 1 = 15 байт
            if len(record) < 15:
                break

            temp_raw = bytes_to_int(record[12:14])
            if temp_raw >= 32768:
                temp_raw = temp_raw - 65536
            temp_c = temp_raw / 100.0

            flag = record[14]  # Байт 14

            temp_list.append(temp_c)
            if flag != 0:
                active_flags = active_flags + 1

        if len(temp_list) > 0:
            avg_temp = sum(temp_list) / len(temp_list)
            print("Средняя температура:", avg_temp)
            print("Активных флагов:", active_flags)

    file.close()


if __name__ == "__main__":
    main()