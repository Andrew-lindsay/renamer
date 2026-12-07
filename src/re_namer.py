#!/usr/bin/env python3
import os
import sys
import argparse
import time


#  surprise Totoro
#    _____
#   /     \\
#   vvvvvvv  /|__/|
#      I   /O,O   |
#      I /_____   |      /|/|
#     J|/^ ^ ^ \  |    /00  |    _//|
#      |^ ^ ^ ^ |W|   |/^^\ |   /oo |
#       \m___m__|_|    \m_m_|   \mm_|


def parse_command_line():
    parser = argparse.ArgumentParser(
        prog="Re_namer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=r"""  _______    __   ____
 /_  __/ |  / /  / __ \___        ____  ____ _____ ___  ___  _____
  / /  | | / /  / /_/ / _ \______/ __ \/ __ `/ __ `__ \/ _ \/ ___/
 / /   | |/ /  / _, _/  __/_____/ / / / /_/ / / / / / /  __/ /
/_/    |___/  /_/ |_|\___/     /_/ /_/\__,_/_/ /_/ /_/\___/_/

Description:
    This script is to be utilised to rename a season of a tv series so that it
    can be detected and properly parsed by the kodi media manager."""
    )
    parser.add_argument("--season", "-s", action="store", help="Season of show",
                        type=int, default=0)
    parser.add_argument("--left", "-l", action="store", help="Cut from left",
                        type=int, default=0)
    parser.add_argument("--right", "-r", action="store", help="Cut from right",
                        type=int, default=0)
    parser.add_argument("--ending", "-e", action="store",
                        help="Type of files to select (e.g mkv, mp4)",
                        type=str, required=True)
    args_parsed = parser.parse_args()
    return (str(args_parsed.season), args_parsed.ending,
            args_parsed.left, args_parsed.right)


def change_file_names(file_list, season, left_offset, right_offset,
                      file_ending, counter=1):
    """Alter file names and return the old-to-new filename mapping."""
    names = []
    num_of_zero = len(str(len(file_list) + counter - 1))
    # Preserve the original episode-number formatting.
    modifier = 0 if num_of_zero != 1 else 1

    for count, old_name in enumerate(file_list, counter):
        zero_mod = num_of_zero - len(str(count))
        ep_str = "e" + "0" * (zero_mod + modifier)

        new_name = (
            "0" * zero_mod + str(count) + " - "
            + old_name[left_offset:len(old_name) - right_offset].replace("_", " ")
            + "_s0" + str(season) + ep_str + str(count) + "." + file_ending
        )

        print(old_name + " <-> " + new_name)
        names.append(new_name)

    return names


def commit_name_change(file_list, new_names, cwd, wid=None):
    """Rename files using the supplied old-to-new filename mapping."""
    for index, new_name in enumerate(new_names):
        old_name = file_list[index]
        if wid is not None:
            print("Pressed")
            # Avoid division by zero when there are no files.
            if new_names:
                time.sleep(1.0 / len(new_names))
            wid.step()

        print(old_name + " <-> " + new_name)
        os.rename(os.path.join(cwd, old_name),
                  os.path.join(cwd, new_name))


def yes_or_no(message="Enter y/n: "):
    while True:
        answer = input(message).strip().lower()
        if answer == "y":
            return True
        if answer == "n":
            return False
        print("not a valid option")


def main():
    # Variables
    file_list = []
    cwd = os.getcwd()
    file_ending = ""
    left_offset = 0
    right_offset = 0
    season = 0

    args_passed = len(sys.argv) > 1

    print("Welcome to TV Re-namer")
    # TODO: be able to set current working directory, maybe by command line
    print("Current working dir: " + cwd)

    # If arguments were not passed, get user input.
    if not args_passed:
        file_ending = input(
            "Please enter the type of file to use (e.g mkv, mp4): "
        ).strip()
    else:
        season, file_ending, left_offset, right_offset = parse_command_line()

    # Select files with the requested ending.
    for filename in os.listdir(cwd):
        if filename.endswith(file_ending):
            file_list.append(filename)
    file_list.sort()

    if not args_passed:
        print("The files you have selected are:")
        for filename in file_list:
            print(filename)

    # Get season from user if it was not passed.
    if season == 0:
        while not args_passed:
            try:
                season = str(int(input("Enter season number: ")))
                break
            except ValueError:
                print("Please enter an integer")

    while True:
        while not args_passed:
            try:
                left_offset = int(input("characters to remove from left: "))
                right_offset = int(input("characters to remove from right: "))
                break
            except ValueError:
                print("please enter numerical numbers only")

        new_names = change_file_names(
            file_list, season, left_offset, right_offset, file_ending
        )

        print("Do you want to replace names")
        if yes_or_no():
            if yes_or_no("Are you sure?\nEnter y/n: "):
                commit_name_change(file_list, new_names, cwd)
                input("Re-naming complete press any key to continue... ")
                return

        # On a subsequent pass, allow command-line runs to enter new offsets.
        args_passed = False


if __name__ == "__main__":
    main()
