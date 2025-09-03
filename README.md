# YouTube Playlist Downloader

A Python script that downloads entire YouTube playlists as MP4 videos or MP3 audio files using the YouTube Data API v3 and yt-dlp.

## Features

- Download entire YouTube playlists as MP4 videos or MP3 audio files
- Automatic playlist title detection and folder creation
- Sequential numbering of downloaded files for proper ordering
- Command-line interface with multiple options
- Interactive mode for runtime URL input
- Error handling and progress tracking
- Sanitized file names for cross-platform compatibility

## Prerequisites

### 1. YouTube Data API v3 Key

You need to obtain a YouTube Data API v3 key:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the "YouTube Data API v3" for your project
4. Create credentials → API key
5. Copy the API key and add it to your `.env` file or set it as an environment variable

**Important:** Keep your API key private and do not share it publicly.

### 2. Required Dependencies

Install the required Python packages:

```bash
pip install google-api-python-client yt-dlp python-dotenv
```

**Note:** The script will automatically install `python-dotenv` if it's not already installed.

## Installation

1. Clone or download this repository
2. Install the required dependencies (see above)
3. Create a `.env` file in the project directory and add your API key:
   ```
   YOUTUBE_API_KEY=your_actual_api_key_here
   ```
4. **Alternative:** Set the environment variable directly:
   ```bash
   export YOUTUBE_API_KEY=your_actual_api_key_here
   ```

**Security Note:** Using environment variables keeps your API key secure and prevents accidental exposure in version control.

### .env File Setup

Create a `.env` file in the same directory as `main.py` with the following content:

```
YOUTUBE_API_KEY=your_actual_api_key_here
```

**Important:** Add `.env` to your `.gitignore` file to prevent accidentally committing your API key to version control.

## Usage

### Command Line Options

```bash
python main.py [OPTIONS]
```

#### Available Options:

- `--url`, `-u`: YouTube playlist URL to download
- `--output`, `-o`: Output directory for downloaded files (default: "MyDownloadedMusic")
- `--format`, `-f`: Download format - `mp4` for video, `mp3` for audio only (default: mp4)
- `--interactive`, `-i`: Enable interactive mode to input playlist URL during runtime
- `--help`, `-h`: Show help message

### Usage Examples

#### Download playlist as MP4 videos:
```bash
python main.py --url "https://www.youtube.com/playlist?list=PLxxxxxx" --format mp4
```

#### Download playlist as MP3 audio files:
```bash
python main.py --url "https://www.youtube.com/playlist?list=PLxxxxxx" --format mp3
```

#### Specify custom output directory:
```bash
python main.py --url "https://www.youtube.com/playlist?list=PLxxxxxx" --output "My Music Collection"
```

#### Interactive mode (prompts for URL):
```bash
python main.py --interactive
```

#### Simple interactive mode (no URL provided):
```bash
python main.py
```

## How It Works

1. **API Integration**: Uses YouTube Data API v3 to fetch playlist information and video URLs
2. **Playlist Processing**: Extracts playlist title and creates a sanitized folder name
3. **Sequential Download**: Downloads each video individually using yt-dlp with sequential numbering
4. **Format Handling**: 
   - MP4: Downloads best quality video with audio
   - MP3: Extracts audio at 192K quality
5. **Error Handling**: Continues downloading remaining videos if individual downloads fail

## File Organization

Downloaded files are organized as follows:

```
Output Directory/
└── Playlist Name/
    ├── 001 - Video Title 1.mp4
    ├── 002 - Video Title 2.mp4
    └── 003 - Video Title 3.mp4
```

## Requirements

- Python 3.6+
- `google-api-python-client` library
- `yt-dlp` command-line tool
- `python-dotenv` library (auto-installed if missing)
- Valid YouTube Data API v3 key
- Internet connection

## Error Handling

The script includes comprehensive error handling for:

- Missing or invalid API keys
- Network connectivity issues
- Invalid playlist URLs
- Private or non-existent playlists
- Individual video download failures
- API quota limitations

## Limitations

- Requires a valid YouTube Data API v3 key
- Subject to YouTube API quota limits
- Cannot download private playlists (unless you have access)
- Download speed depends on your internet connection
- Some videos may be geo-restricted or unavailable

## Troubleshooting

### Common Issues:

1. **"yt-dlp not found"**: Install yt-dlp using `pip install yt-dlp`
2. **"YOUTUBE_API_KEY environment variable not set"**: Create a `.env` file with your API key or set the environment variable
3. **API key errors**: Ensure your API key is valid and the YouTube Data API v3 is enabled
4. **Quota exceeded**: Wait for quota reset or increase your API limits
5. **Permission errors**: Ensure you have write permissions to the output directory
6. **Missing .env file**: Make sure the `.env` file is in the same directory as `main.py`

## License

This project is for educational purposes. Please respect YouTube's Terms of Service and copyright laws when downloading content.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve this tool.