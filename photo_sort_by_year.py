import argparse
import os
import shutil
import sys
from datetime import datetime

PHOTO_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.heic','.txt', '.pdf'}


def parse_arguments():
    parser = argparse.ArgumentParser(
        description='Copy photos from a source folder into year-based folders in a destination folder.'
    )
    parser.add_argument(
        'source_folder',
        help='Path to the source folder that contains photos.'
    )
    parser.add_argument(
        'destination_folder',
        help='Path to the destination folder where photos will be copied and sorted by year.'
    )
    return parser.parse_args()


def is_photo_file(filename):
    _, ext = os.path.splitext(filename)
    return ext.lower() in PHOTO_EXTENSIONS


def get_year_from_file(path):
    timestamp = os.path.getmtime(path)
    return datetime.fromtimestamp(timestamp).year


def make_unique_destination_path(dest_path):
    if not os.path.exists(dest_path):
        return dest_path

    directory, filename = os.path.split(dest_path)
    name, ext = os.path.splitext(filename)
    counter = 1

    while True:
        new_name = f'{name}_{counter}{ext}'
        new_path = os.path.join(directory, new_name)
        if not os.path.exists(new_path):
            return new_path
        counter += 1


def copy_photo_file(source_path, destination_root):
    year = get_year_from_file(source_path)
    year_folder = os.path.join(destination_root, str(year))
    os.makedirs(year_folder, exist_ok=True)

    destination_path = os.path.join(year_folder, os.path.basename(source_path))
    destination_path = make_unique_destination_path(destination_path)
    shutil.copy2(source_path, destination_path)
    return destination_path


def main():
    args = parse_arguments()
    source_folder = os.path.abspath(args.source_folder)
    destination_folder = os.path.abspath(args.destination_folder)

    if not os.path.isdir(source_folder):
        print(f'Error: source folder does not exist or is not a directory: {source_folder}', file=sys.stderr)
        sys.exit(1)

    os.makedirs(destination_folder, exist_ok=True)

    copied_count = 0
    skipped_count = 0

    for root, _, files in os.walk(source_folder):
        for filename in files:
            if is_photo_file(filename):
                source_path = os.path.join(root, filename)
                try:
                    copy_photo_file(source_path, destination_folder)
                    copied_count += 1
                except Exception as exc:
                    print(f'Warning: failed to copy {source_path}: {exc}', file=sys.stderr)
                    skipped_count += 1
            else:
                skipped_count += 1

    print('Photo sorting complete.')
    print(f'Photos copied: {copied_count}')
    print(f'Files skipped: {skipped_count}')


if __name__ == '__main__':
    main()
