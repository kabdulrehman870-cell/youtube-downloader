"""
Internet Downloader - Media Download Module (FIXED)
Fixed file detection logic
"""

import os
import uuid
import time
import glob
from yt_dlp import YoutubeDL


# ==========================================
# MAIN DOWNLOAD FUNCTION
# ==========================================
def download_media(url, platform, format_choice, download_folder):
    """
    Download media from various platforms
    
    Args:
        url (str): Media URL
        platform (str): Platform name (youtube, instagram, etc.)
        format_choice (str): Output format ('mp4' or 'mp3')
        download_folder (str): Directory where file will be saved

    Returns:
        tuple(bool, str): (success, file_path or error message)
    """
    try:
        if not os.path.exists(download_folder):
            os.makedirs(download_folder)
            print(f"📁 Created download folder: {download_folder}")

        # Generate unique filename
        unique_id = str(uuid.uuid4())[:8]
        base_filename = f"{unique_id}"
        output_template = os.path.join(download_folder, f"{base_filename}.%(ext)s")

        print(f"🆔 Generated unique ID: {unique_id}")
        print(f"📝 Output template: {output_template}")

        # Base yt-dlp options with YouTube-friendly settings
        ydl_opts = {
            "outtmpl": output_template,
            "quiet": False,
            "no_warnings": False,
            "extract_flat": False,
            "nocheckcertificate": True,
            "noplaylist": True,
            "ignoreerrors": False,
            "overwrites": True,
            # Add cookies and user agent for better YouTube compatibility
            "cookiefile": None,
            "http_headers": {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-us,en;q=0.5",
                "Sec-Fetch-Mode": "navigate",
            }
        }

        # Format-specific setup
        if format_choice == "mp3":
            print("🎧 Configuring for MP3 audio extraction...")
            ydl_opts.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            })
            expected_extension = ".mp3"
        else:
            print("🎬 Configuring for MP4 video download...")
            ydl_opts.update({
                "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "merge_output_format": "mp4",
            })
            expected_extension = ".mp4"

        # Add headers for social media sites
        if platform.lower() in ["instagram", "tiktok", "facebook", "twitter"]:
            print(f"🌐 Adding platform-specific headers for {platform}...")
            ydl_opts["http_headers"] = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/115.0.0.0 Safari/537.36"
                ),
                "Accept-Language": "en-US,en;q=0.9",
            }

        print(f"🚀 Starting download from {platform}...")
        print(f"🔗 URL: {url}")

        # Download the file
        with YoutubeDL(ydl_opts) as ydl:
            print("📥 Extracting info and downloading...")
            info = ydl.extract_info(url, download=True)
            
            if not info:
                print("❌ yt-dlp returned no info.")
                return False, "❌ Download failed (no info returned)."

            title = info.get("title", "Unknown")
            print(f"🎵 Title: {title}")
            
            # Get the expected filename from yt-dlp
            expected_file = ydl.prepare_filename(info)
            print(f"📄 yt-dlp expected filename: {expected_file}")

        # Now find the actual downloaded file
        print(f"\n🔍 Searching for downloaded file...")
        print(f"   Looking for files matching: {base_filename}*")
        
        # Search for files with our unique ID
        search_pattern = os.path.join(download_folder, f"{base_filename}*")
        matching_files = glob.glob(search_pattern)
        
        print(f"   Found {len(matching_files)} matching file(s):")
        for f in matching_files:
            print(f"      - {os.path.basename(f)}")
        
        downloaded_file = None
        
        # Try to find the correct file
        if format_choice == "mp3":
            # For MP3, look for .mp3 extension
            for file in matching_files:
                if file.endswith(".mp3"):
                    downloaded_file = file
                    print(f"   ✅ Found MP3 file: {os.path.basename(downloaded_file)}")
                    break
        else:
            # For MP4, look for .mp4 extension
            for file in matching_files:
                if file.endswith(".mp4"):
                    downloaded_file = file
                    print(f"   ✅ Found MP4 file: {os.path.basename(downloaded_file)}")
                    break
        
        # If still not found, try the expected file path
        if not downloaded_file and os.path.exists(expected_file):
            downloaded_file = expected_file
            print(f"   ✅ Using expected file: {os.path.basename(downloaded_file)}")
        
        # If still not found, take the first matching file
        if not downloaded_file and matching_files:
            downloaded_file = matching_files[0]
            print(f"   ⚠️ Using first match: {os.path.basename(downloaded_file)}")

        # Verify we found a file
        if not downloaded_file:
            print("❌ Could not locate downloaded file")
            print(f"\n📂 All files in download folder:")
            for f in os.listdir(download_folder):
                print(f"   - {f}")
            return False, "❌ File not found after download."
        
        if not os.path.exists(downloaded_file):
            print(f"❌ File path exists in variable but not on disk: {downloaded_file}")
            return False, "❌ File not found after download."

        # Success!
        file_size = os.path.getsize(downloaded_file) / (1024 * 1024)
        print(f"\n✅ Download successful!")
        print(f"📦 File: {os.path.basename(downloaded_file)}")
        print(f"📍 Full path: {downloaded_file}")
        print(f"💾 Size: {file_size:.2f} MB")

        return True, downloaded_file

    except Exception as e:
        err = str(e)
        print(f"❌ Download error: {err}")
        import traceback
        print(f"   Full traceback:\n{traceback.format_exc()}")

        # Friendly error messages
        if "Unsupported URL" in err:
            return False, "❌ Unsupported or invalid URL."
        if "Private video" in err or "not available" in err:
            return False, "❌ Video is private or unavailable."
        if "HTTP Error 429" in err:
            return False, "❌ Too many requests – please wait and retry."
        if "HTTP Error 403" in err:
            return False, "❌ Access forbidden – video may be region-locked."
        if "HTTP Error 404" in err:
            return False, "❌ Video not found."
        if "ffmpeg" in err.lower() or "avconv" in err.lower():
            return False, "❌ FFmpeg not installed or not in PATH. Required for video/audio processing."

        return False, f"❌ Unexpected error: {err[:200]}"


# ==========================================
# CLEANUP OLD FILES
# ==========================================
def cleanup_old_files(download_folder, max_age_hours=1):
    """
    Deletes files older than 'max_age_hours' in download_folder
    """
    if not os.path.exists(download_folder):
        os.makedirs(download_folder)
        print(f"📂 Created download folder: {download_folder}")
        return

    try:
        now = time.time()
        cutoff = max_age_hours * 3600
        deleted_count = 0
        deleted_size = 0

        print(f"🧹 Cleaning files older than {max_age_hours} hour(s)...")

        for filename in os.listdir(download_folder):
            file_path = os.path.join(download_folder, filename)

            if not os.path.isfile(file_path):
                continue

            try:
                age = now - os.path.getmtime(file_path)
                if age > cutoff:
                    file_size = os.path.getsize(file_path)
                    os.remove(file_path)
                    deleted_count += 1
                    deleted_size += file_size
                    print(f"🗑️ Deleted: {filename} ({file_size / (1024 * 1024):.2f} MB)")
            except Exception as e:
                print(f"⚠️ Could not remove {filename}: {e}")

        if deleted_count:
            print(f"✅ Cleanup done: {deleted_count} file(s), {deleted_size / (1024 * 1024):.2f} MB freed.")
        else:
            print("✅ No old files to delete.")

    except Exception as e:
        print(f"❌ Cleanup error: {e}")