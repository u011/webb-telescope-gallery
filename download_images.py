
import os
import json
import requests
import argparse
import subprocess

def download_image(json_file_path, output_dir):
    """Reads a JSON file, finds the download link, and downloads the image using curl."""
    with open(json_file_path, "r") as f:
        data = json.load(f)

    download_link = None
    download_key = None

    # Search for "Full Res" links, excluding TIF and watermarked versions
    for key, value in data.get("download_options", {}).items():
        if "Full Res" in key and "TIF" not in key and "watermarked" not in key:
            download_link = value
            download_key = key
            break

    # Fallback to the first available link if no suitable "Full Res" link is found
    if not download_link:
        download_options = data.get("download_options", {})
        if download_options:
            # Get the first key-value pair
            download_key, download_link = next(iter(download_options.items()))

    if not download_link:
        # No suitable link found, and no fallback available
        return

    # Construct the output filename
    image_name = data.get("name", "untitled").replace("/", "_")
    json_basename = os.path.splitext(os.path.basename(json_file_path))[0]

    # Determine file extension based on the chosen download_key
    file_extension = ".bin" # Default to a generic binary extension
    if "PNG" in download_key:
        file_extension = ".png"
    elif "JPG" in download_key:
        file_extension = ".jpg"
    elif "TIF" in download_key:
        file_extension = ".tif"

    output_filename = f"{json_basename}_{image_name}{file_extension}"
    output_path = os.path.join(output_dir, output_filename)

    # Check if the file already exists BEFORE downloading
    if os.path.exists(output_path):
        return # Skip silently if file exists

    # Download the file using curl
    print(f"Downloading {download_link} to {output_path}...")
    try:
        # Use -L to follow redirects, -o to specify output file, -s for silent mode
        command = ["curl", "-L", "-o", output_path, "-s", download_link]
        result = subprocess.run(command, check=True, capture_output=True)
        # No success message on purpose, as per user request
    except subprocess.CalledProcessError as e:
        print(f"Failed to download {download_link}: {e.stderr.decode().strip()}")
    except Exception as e:
        print(f"An unexpected error occurred while downloading {download_link}: {e}")

def main():
    """Main function to parse arguments and trigger downloads."""
    parser = argparse.ArgumentParser(description="Download images from the Webb Telescope gallery.")
    parser.add_argument("--all", action="store_true", help="Download all images.")
    args = parser.parse_args()

    image_data_dir = "image_data"
    output_dir = "images"

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    json_files = sorted([f for f in os.listdir(image_data_dir) if f.endswith(".json")])

    if not args.all:
        if json_files:
            download_image(os.path.join(image_data_dir, json_files[0]), output_dir)
        else:
            print("No JSON files found in image_data directory.")
    else:
        for filename in json_files:
            download_image(os.path.join(image_data_dir, filename), output_dir)

if __name__ == "__main__":
    main()
