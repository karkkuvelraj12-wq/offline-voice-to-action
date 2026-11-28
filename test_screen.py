import time

from perception.uia import get_active_window_info


def main():

    print("\n===== SCREEN INTELLIGENCE =====")

    print("\nSwitch to Notepad within 5 seconds!")

    time.sleep(5)

    screen = get_active_window_info()

    if not screen["success"]:
        print("Error:", screen["error"])
        return

    print("\nActive Application:")
    print(screen["window_title"])

    print("\nVisible Interface Elements:")

    for element in screen["visible_elements"]:

        print(
            f'{element["type"]}: {element["name"]}'
        )


if __name__ == "__main__":
    main()