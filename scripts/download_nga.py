from pathlib import Path
import shutil
import time

import pandas as pd
import requests

PROJECT_PATH = Path(__file__).parent.parent
DATA_DIR = PROJECT_PATH / 'opendata' / 'data'
IMAGE_OUTPUT_DIR = PROJECT_PATH / 'images'

HUDSON_RIVER_ARTISTS = [
    "Thomas Cole",
    "Asher Brown Durand",
    "Frederic Edwin Church",
    "Albert Bierstadt",
    "John Frederick Kensett",
    "Sanford Robinson Gifford",
    "Jasper Francis Cropsey",
    "Worthington Whittredge",
    "Martin Johnson Heade",
    "Thomas Doughty",
]

# A list of the required CSV files for our queries.
REQUIRED_FILES = [
    'objects.csv',
    'objects_constituents.csv',
    'constituents.csv',
    'published_images.csv',
]

SKIP_OBJECT_IDS = {
    34050,  # Image is a portrait
    50728,  # Image is a sketch
    61244,  # Image is a close up of an orchid and bird
    93464,  # Image is still life of an orchid
    123386, # Image is still life
    177779, # Image is not rectangular,
    # No captions
    73436,
    101282,
    106485,
    166502,
    178026,
    195026,
    195077,
}

def load_data(data_dir, required_files):
    """
    Loads all required CSV files from the specified directory into pandas DataFrames.
    """
    dataframes = {}
    for filename in required_files:
        # Using low_memory=False for objects.csv due to mixed types in some large columns
        dataframes[filename.removesuffix('.csv')] = pd.read_csv(data_dir / filename, low_memory=False)
        print(f"  - Loaded {filename}")
        
    return dataframes

def find_hudson_river_school_by_artist(dfs):
    """
    Finds Hudson River School paintings by filtering for key artists.
    
    Args:
        dfs (dict): A dictionary of pandas DataFrames.

    Returns:
        A pandas DataFrame with objectid, title, attribution, and iiifurl.
    """
    
    artist_details = dfs['constituents'][
        dfs['constituents']['forwarddisplayname'].isin(HUDSON_RIVER_ARTISTS)
    ]
    artist_ids = set(artist_details['constituentid'])

    if not artist_ids:
        return pd.DataFrame()

    # Get all object IDs associated with these artists.
    artist_objects = dfs['objects_constituents'][
        dfs['objects_constituents']['constituentid'].isin(artist_ids)
    ]
    artist_object_ids = set(artist_objects['objectid'])

    # Filter these objects to include only paintings.
    paintings = dfs['objects'][
        (dfs['objects']['objectid'].isin(artist_object_ids)) &
        (dfs['objects']['classification'] == 'Painting')
    ]
    painting_ids = set(paintings['objectid'])

    if not painting_ids:
        return pd.DataFrame()

    # Get the primary image URLs for these paintings.
    image_urls = dfs['published_images'][
        (dfs['published_images']['depictstmsobjectid'].isin(painting_ids)) &
        (dfs['published_images']['viewtype'] == 'primary')
    ]
    
    # Merge with the objects table to get titles and attributions.
    results = pd.merge(
        image_urls[['depictstmsobjectid', 'iiifurl']],
        dfs['objects'][['objectid', 'title', 'attribution']],
        left_on='depictstmsobjectid',
        right_on='objectid'
    )[['objectid', 'title', 'attribution', 'iiifurl']]
    
    return results.drop_duplicates()

def download_images(results_df, output_dir: Path, verbose: bool=True):
    """
    Downloads all images from a results DataFrame.

    Args:
        results_df (pd.DataFrame): DataFrame with an 'iiifurl' and 'objectid' column.
        output_dir (str): The directory to save images to.
    """
    if results_df.empty:
        return

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    total_images = len(results_df)

    # Loop through every row in the DataFrame
    for index, row in results_df.iterrows():
        base_url = row['iiifurl']
        object_id = row['objectid']

        if object_id in SKIP_OBJECT_IDS:
            print(f"({index + 1}/{total_images}) Skipping {filename} for quality reasons")
            continue
        
        # Construct a URL for an image
        image_url = f"{base_url}/full/max/0/default.jpg"
        
        filename = f"object_{object_id}.jpg"
        filepath = output_dir / filename
        if filepath.exists():
            if verbose:
                print(f"({index + 1}/{total_images}) Skipping {filename} because it already exists")
            continue

        try:
            response = requests.get(image_url, stream=True)
            response.raise_for_status()

            with open(filepath, 'wb') as out_file:
                shutil.copyfileobj(response.raw, out_file)
            
            # Print progress
            if verbose:
                print(f"({index + 1}/{total_images}) Successfully downloaded {filename}")

        except requests.exceptions.RequestException as e:
            if verbose:
                print(f"({index + 1}/{total_images}) Error downloading image for object {object_id}: {e}")
        
        time.sleep(0.2)


if __name__ == '__main__':
    print("--- Loading data files from NGA ---")
    dfs = load_data(DATA_DIR, REQUIRED_FILES)
    
    print("\n--- Finding URLs for Hudson River School Paintings by Artist ---")
    hudson_river_df = find_hudson_river_school_by_artist(dfs)
    print(f"Found {len(hudson_river_df)} paintings by Hudson River School artists.")
    
    print(f"\n--- Downloading {len(hudson_river_df)} images to '{IMAGE_OUTPUT_DIR}' ---")
    download_images(hudson_river_df, IMAGE_OUTPUT_DIR)