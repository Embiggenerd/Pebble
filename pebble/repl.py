def main() -> None:
    print("pebble lang")
    while True:
        try:
            line = input(">>")
        except EOFError:
            print("error")
            break
        print(line)