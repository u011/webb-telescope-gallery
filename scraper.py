import requests
from bs4 import BeautifulSoup
import os
import json
from urllib.parse import urljoin

def scrape_image_page_details(url):
    """Gets the download options and keywords from an image page."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")

    details = {}

    # Get download options
    download_options = {}
    download_div = soup.find("div", class_="media-library-links-list")
    if download_div:
        for a in download_div.find_all("a", href=True):
            text = ' '.join(a.text.strip().split())
            download_options[text] = urljoin(url, a["href"])
    details['download_options'] = download_options

    # Get keywords
    keywords = []
    keywords_h3 = soup.find("h3", id="h3-keywords")
    if keywords_h3:
        keywords_list = keywords_h3.find_next_sibling("ul")
        if keywords_list:
            for keyword_tag in keywords_list.find_all("a"):
                keywords.append(keyword_tag.text.strip())
    details['keywords'] = keywords

    return details

def main():
    """Main function to scrape all images."""
    base_gallery_url = "https://webbtelescope.org/images"
    output_dir = "image_data"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    item_number = 1
    for page_num in range(1, 43): # Loop through all 42 pages
        gallery_url = f"{base_gallery_url}?page={page_num}"
        print(f"Scraping page {page_num}: {gallery_url}")

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        try:
            response = requests.get(gallery_url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")

            # Find all the image cards
            image_cards = soup.find_all("div", class_="ad-research-box")

            if not image_cards:
                print(f"No images found on page {page_num}. Stopping.")
                break

            for card in image_cards:
                image_data = {}

                # Get image name
                name_tag = card.find("a", class_="card-link")
                image_data["name"] = name_tag.text.strip() if name_tag else "Name not found"

                # Get image page link
                link_tag = card.find("a", class_="card-link")
                page_link = urljoin(gallery_url, link_tag["href"]) if link_tag else None
                image_data["page_link"] = page_link

                # Get download options
                if page_link:
                    print(f"  Scraping image {item_number:03d}: {page_link}...")
                    try:
                        details = scrape_image_page_details(page_link)
                        image_data["download_options"] = details.get("download_options", {})
                        image_data["keywords"] = details.get("keywords", [])
                    except requests.exceptions.HTTPError as e:
                        print(f"    Failed to scrape {page_link}: {e}")
                        image_data["download_options"] = {}
                        image_data["keywords"] = []

                # Save to json
                file_path = os.path.join(output_dir, f"{item_number:03d}.json")
                with open(file_path, "w") as f:
                    json.dump(image_data, f, indent=4)
                print(f"    Saved data to {file_path}")
                item_number += 1
        except requests.exceptions.HTTPError as e:
            print(f"Failed to scrape page {gallery_url}: {e}")

    print(f"\nScraping complete. Scraped {item_number -1} images. Check the 'image_data' directory.")

if __name__ == "__main__":
    main()