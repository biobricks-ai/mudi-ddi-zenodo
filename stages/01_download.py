import requests
import zipfile
import os

def download_file(url, path):
    print(f"Downloading {url} to {path}...")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    with open(path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    print("Download complete.")

def extract_zip(zip_path, extract_to):
    print(f"Extracting {zip_path} to {extract_to}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print("Extraction complete.")

def main():
    url = "https://zenodo.org/api/records/15544552/files/MUDI.zip/content"
    download_dir = "download"
    zip_path = os.path.join(download_dir, "MUDI.zip")
    
    os.makedirs(download_dir, exist_ok=True)
    
    download_file(url, zip_path)
    extract_zip(zip_path, download_dir)

if __name__ == "__main__":
    main()
