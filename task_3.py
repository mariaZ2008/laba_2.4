def main():
    import os
    if not os.path.exists("resource"):
        os.mkdir("resource")

    # Создаем тестовый файл с числами
    with open("resource/numbers.txt", "w") as f:
        f.write("7 10 14 25 700 77 12\n")
        f.write("21 5 49\n")

    divisor = 73 * 73 + 29

    f_in = open("resource/numbers.txt", "r")
    f_out = open("resource/result.txt", "w")

    for line in f_in:
        numbers = line.split()
        for num_str in numbers:
            num = int(num_str)
            if num % 7 == 0:
                result = num * 100 / divisor
                f_out.write(str(result) + "\n")
                print(num, "->", result)

    f_in.close()
    f_out.close()
    print("Результат сохранен в resource/result.txt")


if __name__ == "__main__":
    main()