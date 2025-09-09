from pathlib import Path
import shutil
import time

import requests


# --- Configuration ---

# Dictionary of the five standout works and their high-resolution URLs
SPECIAL_IMAGE_URLS = {
    "The_Oxbow": "https://upload.wikimedia.org/wikipedia/commons/b/b1/Cole_Thomas_The_Oxbow_%28The_Connecticut_River_near_Northampton_1836%29.jpg",
    "Heart_Of_The_Andes": "https://upload.wikimedia.org/wikipedia/commons/7/78/Church_Heart_of_the_Andes.jpg",
    "Among_The_Sierra_Nevada_Mountains": "https://upload.wikimedia.org/wikipedia/commons/5/5f/Bierstadt_-_Among_the_Sierra_Nevada_Mountains_-_1868.jpg",
    "Kindred_Spirits": "https://upload.wikimedia.org/wikipedia/commons/9/9e/Asher_Durand_Kindred_Spirits.jpg",
    # "Approaching_Thunder_Storm": "https://upload.wikimedia.org/wikipedia/commons/c/c1/Approaching_Thunder_Storm_MET_DP248013.jpg",
}

PROJECT_PATH = Path(__file__).parent.parent
OUTPUT_DIR = PROJECT_PATH / "images"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def download_special(url_dict: dict[str, str], output_dir: Path, prefix='standout_', verbose: bool=True):
    """
    Downloads images from a dictionary of URLs into a specified directory.

    Args:
        url_dict (dict): A dictionary where keys are descriptive names and
                         values are the image URLs.
        output_dir (str): The path to the directory to save the images.
    """
    
    # Create the output directory if it doesn't exist
    output_dir.mkdir(exist_ok=True, parents=True)
    
    for name, url in url_dict.items():
        # Construct a clean filename, e.g., "The_Oxbow.jpg"
        filename = f"{prefix}{name}.jpg"
        filepath = output_dir / filename
        
        if verbose:
            print(f"Downloading '{name}' from {url}...")

        if filepath.exists():
            print(f"Skipping {filename} because it already exists")
        
        try:
            # Use stream=True for memory-efficient downloading of large image files
            with requests.get(url, headers=HEADERS, stream=True) as response:
                response.raise_for_status()  # Raise an exception for bad status codes (like 404)
                
                # Save the image to a file
                with filepath.open('wb') as out_file:
                    shutil.copyfileobj(response.raw, out_file)
            if verbose:
                print(f"Successfully saved to {filepath}\n")

        except requests.exceptions.RequestException as e:
            print(f"Error downloading {name}: {e}\n")
        
        time.sleep(1.0)

if __name__ == "__main__":
    print(f"--- Starting download of standout works to '{OUTPUT_DIR}' directory ---")
    download_special(SPECIAL_IMAGE_URLS, OUTPUT_DIR)