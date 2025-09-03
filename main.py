import os
import subprocess
import sys
import re
import argparse
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
try:
    from dotenv import load_dotenv
except ImportError:
    print("python-dotenv package is not installed. Installing...")
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-dotenv"])
    from dotenv import load_dotenv

# --- YouTube Data API Configuration ---
# IMPORTANT: You need to get your own YouTube Data API v3 key.
# 1. Go to https://console.cloud.google.com/
# 2. Create a new project.
# 3. Enable the "YouTube Data API v3" for your project.
# 4. Create credentials -> API key.
# 5. Copy the key and paste it here.
# Keep this key private and do not share it publicly.
# Load environment variables from .env file if it exists
load_dotenv()
# Get the API key from environment variables
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
if not YOUTUBE_API_KEY:
    print("❌ Error: YOUTUBE_API_KEY environment variable not set.")
    sys.exit(1)

def get_playlist_videos(playlist_id, api_key):
    """
    Fetches the playlist title and all video URLs from a YouTube playlist
    using the YouTube Data API.

    Args:
        playlist_id (str): The ID of the YouTube playlist.
        api_key (str): Your YouTube Data API v3 key.

    Returns:
        A tuple containing (playlist_title, list_of_video_urls),
        or (None, None) if an error occurs.
    """
    if api_key == "YOUR_API_KEY_HERE" or not api_key:
        print("\nERROR: Please replace 'YOUR_API_KEY_HERE' with your actual YouTube Data API key at the top of the script.")
        sys.exit(1)

    print("\nConnecting to YouTube API to fetch video list...")
    try:
        youtube = build('youtube', 'v3', developerKey=api_key)

        # --- Get playlist title ---
        playlist_request = youtube.playlists().list(
            part='snippet',
            id=playlist_id
        )
        playlist_response = playlist_request.execute()
        if not playlist_response.get('items'):
            print(f"Error: Playlist with ID '{playlist_id}' not found or is private.")
            return None, None
        playlist_title = playlist_response['items'][0]['snippet']['title']
        print(f"Found playlist: '{playlist_title}'")

        # --- Get all video URLs from the playlist ---
        video_urls = []
        next_page_token = None

        while True:
            request = youtube.playlistItems().list(
                part='contentDetails',
                playlistId=playlist_id,
                maxResults=50,  # Max allowed per page
                pageToken=next_page_token
            )
            response = request.execute()

            for item in response['items']:
                video_id = item['contentDetails']['videoId']
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                video_urls.append(video_url)

            next_page_token = response.get('nextPageToken')
            if not next_page_token:
                break
        
        print(f"Successfully extracted {len(video_urls)} video URLs from the playlist.")
        return playlist_title, video_urls

    except HttpError as e:
        print(f"\n--- ❌ An error occurred with the YouTube API ---")
        print(f"Error details: {e.reason}")
        print("Please check the following:")
        print("1. Your API key is correct and active.")
        print("2. The 'YouTube Data API v3' is enabled in your Google Cloud project.")
        print("3. You have not exceeded your API quota.")
        return None, None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None, None

def download_playlist_videos(playlist_url, output_dir="Downloaded Playlist", audio_format="mp4", api_key=YOUTUBE_API_KEY):
    """
    Extracts video URLs from a playlist using the YouTube API and then
    downloads each video individually using yt-dlp.

    Args:
        playlist_url (str): The URL of the YouTube playlist.
        output_dir (str): The main directory where videos will be saved.
        audio_format (str): The format to download ('mp4' for video, 'mp3' for audio only).
        api_key (str): Your YouTube Data API v3 key.
    """
    # --- 1. Check if yt-dlp is installed ---
    print("Checking for yt-dlp...")
    try:
        subprocess.run(["yt-dlp", "--version"], check=True, capture_output=True, text=True)
        print("yt-dlp found.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("\nERROR: yt-dlp is not installed or not in your system's PATH.")
        print("Please install it via pip: pip install yt-dlp")
        sys.exit(1)

    # --- 2. Extract Playlist ID from URL ---
    match = re.search(r'list=([\w-]+)', playlist_url)
    if not match:
        print("Error: Could not find a valid playlist ID in the URL.")
        return
    playlist_id = match.group(1)

    # --- 3. Get video URLs and title from YouTube API ---
    playlist_title, video_urls = get_playlist_videos(playlist_id, api_key)
    if not video_urls:
        print("Could not retrieve video URLs. Exiting.")
        return

    # --- 4. Create the output directory for the playlist ---
    # Sanitize the playlist title to create a valid folder name
    sanitized_title = re.sub(r'[\\/*?:"<>|]', "", playlist_title)
    playlist_folder_path = os.path.join(output_dir, sanitized_title)

    if not os.path.exists(playlist_folder_path):
        print(f"Creating directory: {playlist_folder_path}")
        os.makedirs(playlist_folder_path)
    
    print(f"\nStarting download of {len(video_urls)} videos to '{playlist_folder_path}'...")

    # --- 5. Loop and download each video ---
    for i, video_url in enumerate(video_urls):
        print(f"\n--- Downloading video {i+1} of {len(video_urls)} ---")
        print(f"URL: {video_url}")

        # Format number with leading zeros (e.g., 001, 002) for better sorting
        if audio_format.lower() == "mp3":
            output_template = os.path.join(playlist_folder_path, f"{i+1:03d} - %(title)s.%(ext)s")
            command = [
                "yt-dlp",
                "--ignore-errors",
                "--extract-audio",
                "--audio-format", "mp3",
                "--audio-quality", "192K",
                "-o", output_template,
                video_url,
            ]
        else:
            output_template = os.path.join(playlist_folder_path, f"{i+1:03d} - %(title)s.%(ext)s")
            command = [
                "yt-dlp",
                "--ignore-errors",
                "--format", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "-o", output_template,
                video_url,
            ]

        try:
            process = subprocess.run(command, check=True, capture_output=True, text=True, encoding='utf-8')
            print("Download successful for this video.")

        except subprocess.CalledProcessError as e:
            print(f"\n--- ❌ An error occurred downloading {video_url} ---")
            print(e.stderr)
            print("--------------------------------------------------\n")
            print("Skipping to the next video.")
            continue

    print("\n✅ All downloads attempted. Playlist processing complete!")

def get_playlist_url_input():
    """
    Prompts the user to input a YouTube playlist URL during runtime.
    
    Returns:
        str: The YouTube playlist URL entered by the user.
    """
    while True:
        playlist_url = input("\nPlease enter the YouTube playlist URL: ").strip()
        if not playlist_url:
            print("Error: URL cannot be empty. Please try again.")
            continue
        
        # Basic URL validation
        if "youtube.com" not in playlist_url and "youtu.be" not in playlist_url:
            print("Error: Please enter a valid YouTube URL.")
            continue
            
        if "list=" not in playlist_url:
            print("Error: This doesn't appear to be a playlist URL. Please make sure it contains 'list=' parameter.")
            continue
            
        return playlist_url

def parse_arguments():
    """
    Parses command-line arguments for the playlist downloader.
    
    Returns:
        argparse.Namespace: Parsed command-line arguments.
    """
    parser = argparse.ArgumentParser(
        description="Download YouTube playlists as MP4 videos or MP3 audio files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python main.py --url "https://www.youtube.com/playlist?list=PLxxxxxx" --format mp3
  python main.py --output "My Music" --format mp4
  python main.py (interactive mode)"""
    )
    
    parser.add_argument(
        "--url", "-u",
        type=str,
        help="YouTube playlist URL to download"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="MyDownloadedMusic",
        help="Output directory for downloaded files (default: MyDownloadedMusic)"
    )
    
    parser.add_argument(
        "--format", "-f",
        type=str,
        choices=["mp4", "mp3"],
        default="mp4",
        help="Download format: mp4 for video, mp3 for audio only (default: mp4)"
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Enable interactive mode to input playlist URL during runtime"
    )
    
    return parser.parse_args()

def main():
    """
    Main function that orchestrates the playlist download process.
    Handles command-line arguments and interactive input.
    """
    args = parse_arguments()
    
    # Determine playlist URL
    if args.url:
        playlist_url = args.url
        print(f"Using playlist URL from command line: {playlist_url}")
    elif args.interactive or not args.url:
        print("Interactive mode: Please provide playlist URL")
        playlist_url = get_playlist_url_input()
    else:
        print("Error: No playlist URL provided. Use --url or --interactive flag.")
        sys.exit(1)
    
    # Display configuration
    print(f"\n--- Configuration ---")
    print(f"Playlist URL: {playlist_url}")
    print(f"Output Directory: {args.output}")
    print(f"Download Format: {args.format.upper()}")
    print(f"--- Starting Download ---")
    
    # Run the downloader
    try:
        download_playlist_videos(playlist_url, args.output, args.format)
    except KeyboardInterrupt:
        print("\n\n⚠️  Download interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
