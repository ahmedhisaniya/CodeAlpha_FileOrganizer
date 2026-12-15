"""CodeAlpha Python Programming Internship - Task 3: File Organizer Automation."""

import os
import shutil

# Folder name -> file extensions that belong in it
CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Documents": [".pdf", ".docx", ".txt"],
    "Videos": [".mp4", ".mkv", ".avi"],
    "Audio": [".mp3", ".wav"],
    "Python Files": [".py"],
}

# Windows system files that should stay where they are
SYSTEM_FILES = ["desktop.ini", "thumbs.db"]


def get_folder_path():
    """Ask until an existing folder is entered. A blank entry quits."""
    while True:
        path = input("\nEnter the folder path (Enter to quit): ")
        # Windows "Copy as path" adds quotes around the path
        path = path.strip().strip('"').strip("'")

        if path == "" or os.path.isdir(path):
            return path
        print("Invalid folder path. Please try again.")


def get_category(filename):
    """Return the category folder name for a file."""
    extension = os.path.splitext(filename)[1].lower()

    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"


def get_unique_path(folder, filename):
    """Return a destination path that does not already exist."""
    name, extension = os.path.splitext(filename)
    destination = os.path.join(folder, filename)
    number = 1

    # photo.jpg -> photo (1).jpg -> photo (2).jpg ...
    while os.path.exists(destination):
        new_name = f"{name} ({number}){extension}"
        destination = os.path.join(folder, new_name)
        number += 1
    return destination


def should_skip(path, filename):
    """Skip folders, links, hidden or system files and this script."""
    if not os.path.isfile(path) or os.path.islink(path):
        return True
    if filename.startswith(".") or filename.lower() in SYSTEM_FILES:
        return True
    return os.path.samefile(path, __file__)


def organize_folder(folder):
    """Move files into category folders and return (counts, errors)."""
    counts = {category: 0 for category in CATEGORIES}
    counts["Others"] = 0
    errors = 0

    try:
        filenames = os.listdir(folder)
    except OSError as error:
        print("Could not open the folder:", error)
        return counts, 1

    for filename in filenames:
        source = os.path.join(folder, filename)

        # One problem file must not stop the remaining files
        try:
            if should_skip(source, filename):
                continue

            category = get_category(filename)
            target_folder = os.path.join(folder, category)
            os.makedirs(target_folder, exist_ok=True)

            destination = get_unique_path(target_folder, filename)
            shutil.move(source, destination)

            counts[category] += 1
            print(f"Moved: {filename} -> {category}/{os.path.basename(destination)}")
        except OSError as error:
            errors += 1
            print(f"Could not move {filename}: {error}")

    return counts, errors


def show_summary(counts, errors):
    """Print how many files went into each category."""
    print("\n----- SUMMARY -----")
    for category, count in counts.items():
        print(f"{category:<14}{count:>3}")
    print("-------------------")
    print(f"{'Total moved':<14}{sum(counts.values()):>3}")
    print(f"{'Errors':<14}{errors:>3}")


def main():
    print("=== FILE ORGANIZER ===")
    folder = get_folder_path()
    if folder == "":
        print("Goodbye!")
        return

    print("\nFiles will be moved inside:", os.path.abspath(folder))
    if input("Continue? (y/n): ").strip().lower() != "y":
        print("Cancelled. No files were moved.")
        return

    counts, errors = organize_folder(folder)
    show_summary(counts, errors)


if __name__ == "__main__":
    main()