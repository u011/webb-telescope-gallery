
import os
import json
import requests
import argparse

def download_image(json_file_path, output_dir):
    """Reads a JSON file, finds the download link, and downloads the image."""
    with open(json_file_path, "r") as f:
        data = json.load(f)

    # Find the "Full Res (For Display)" download link
    download_link = None
    download_key = None
    for key, value in data.get("download_options", {}).items():
        if "Full Res (For Display)" in key:
            download_link = value
            download_key = key
            break

    if not download_link:
        print(f"No 'Full Res (For Display)' link found in {os.path.basename(json_file_path)}")
        return

    # Construct the output filename
    image_name = data.get("name", "untitled").replace("/", "_")
    json_basename = os.path.splitext(os.path.basename(json_file_path))[0]

    # Determine file extension
    file_extension = ".png"  # Default as per user request
    if "PNG" in download_key:
        file_extension = ".png"
    elif "JPG" in download_key:
        file_extension = ".jpg"

    output_filename = f"{json_basename}_{image_name}{file_extension}"
    output_path = os.path.join(output_dir, output_filename)

    # Check if the file already exists BEFORE downloading
    if os.path.exists(output_path):
        print(f"Skipping existing file: {output_path}")
        return

    # Download the file
    print(f"Downloading {download_link} to {output_path}...")
    try:
        response = requests.get(download_link, stream=True)
        response.raise_for_status()
        with open(output_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Successfully downloaded {output_path}")
    except requests.exceptions.RequestException as e:
        print(f"Failed to download {download_link}: {e}")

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
