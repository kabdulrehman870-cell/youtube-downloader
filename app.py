"""
Internet Downloader - Flask Web Application (FIXED VERSION)
Main application file handling routes and request processing
"""

from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from downloader import download_media, cleanup_old_files
from datetime import datetime
import os
import threading
import time
import tempfile

# Initialize Flask application
app = Flask(__name__)

# Security: Change this to a random secret key in production
app.secret_key = "your-secret-key-change-this-in-production"

# Configure download folder - use system's temp folder for temporary storage
DOWNLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "internet_downloader_temp")

# Ensure download folder exists
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)
    print(f"Created temporary folder: {DOWNLOAD_FOLDER}")


@app.route("/")
def index():
    """Render the main page with download form"""
    return render_template("index.html")


@app.route("/download", methods=["POST"])
def download():
    """Handle download requests from the form"""
    try:
        # Extract form data
        url = request.form.get("url")
        platform = request.form.get("platform")
        format_choice = request.form.get("format")
        
        print("\n" + "="*70)
        print("🔵 NEW DOWNLOAD REQUEST RECEIVED")
        print("="*70)
        print(f"🔎 URL: {url}")
        print(f"🎬 Platform: {platform}")
        print(f"🔹 Format: {format_choice}")
        print(f"📁 Temp Folder: {DOWNLOAD_FOLDER}")
        
        # Validate required fields
        if not url or not platform or not format_choice:
            print("❌ Validation failed: Missing fields")
            flash("⚠️ Please fill in all fields correctly.")
            return redirect(url_for("index"))
        
        # Validate format
        if format_choice not in ["mp4", "mp3"]:
            print("❌ Validation failed: Invalid format")
            flash("⚠️ Invalid format selected.")
            return redirect(url_for("index"))
        
        # Validate platform
        valid_platforms = ["youtube", "instagram", "tiktok", "facebook", "twitter"]
        if platform not in valid_platforms:
            print("❌ Validation failed: Invalid platform")
            flash("⚠️ Invalid platform selected.")
            return redirect(url_for("index"))
        
        print("✅ Validation passed")
        print(f"🚀 Starting download process...\n")
        
        # Execute download
        success, result = download_media(url, platform, format_choice, DOWNLOAD_FOLDER)
        
        print(f"\n📊 Download Result:")
        print(f"   Success: {success}")
        print(f"   Result: {result}")
        
        if success:
            # Verify file exists
            if not os.path.exists(result):
                print(f"❌ ERROR: File doesn't exist at path: {result}")
                flash("❌ File was downloaded but not found!")
                return redirect(url_for("index"))
            
            # Get file info
            file_size = os.path.getsize(result)
            file_size_mb = file_size / (1024 * 1024)
            original_filename = os.path.basename(result)
            file_extension = os.path.splitext(original_filename)[1]
            
            print(f"\n📦 File Information:")
            print(f"   Original Name: {original_filename}")
            print(f"   Full Path: {result}")
            print(f"   Size: {file_size_mb:.2f} MB ({file_size} bytes)")
            print(f"   Extension: {file_extension}")
            print(f"   Exists: {os.path.exists(result)}")
            
            # Create download name with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_choice == "mp4":
                download_name = f"video_{timestamp}{file_extension}"
            else:
                download_name = f"audio_{timestamp}{file_extension}"
            
            print(f"\n📥 Sending to Browser:")
            print(f"   Download Name: {download_name}")
            print(f"   Will save to: User's Downloads folder")
            print(f"   File path being sent: {result}")
            print(f"🗑️ File will be auto-deleted by periodic cleanup (30 min)")
            print(f"📤 Sending file now...")
            print("="*70 + "\n")
            
            # Send file to browser - NO IMMEDIATE CLEANUP
            # Let the periodic cleanup handle file deletion
            return send_file(
                result,
                as_attachment=True,
                download_name=download_name,
                mimetype='video/mp4' if format_choice == 'mp4' else 'audio/mpeg'
            )
        else:
            # Download failed
            print(f"❌ Download failed: {result}")
            print("="*70 + "\n")
            flash(result)
            return redirect(url_for("index"))
            
    except Exception as e:
        # Catch any unexpected errors
        error_msg = str(e)
        print(f"\n❌ UNEXPECTED ERROR:")
        print(f"   Error: {error_msg}")
        print(f"   Type: {type(e).__name__}")
        import traceback
        print(f"   Traceback:\n{traceback.format_exc()}")
        print("="*70 + "\n")
        
        flash(f"❌ Unexpected error: {error_msg}")
        return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    flash("⚠️ Page not found.")
    return redirect(url_for("index"))


@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    flash("❌ Server error occurred. Please try again.")
    return redirect(url_for("index"))


# Clean up old files periodically
def periodic_cleanup():
    """Run cleanup every 10 minutes"""
    while True:
        time.sleep(600)  # 10 minutes
        try:
            print("\n🧹 Running periodic cleanup...")
            cleanup_old_files(DOWNLOAD_FOLDER, max_age_hours=0.5)
        except Exception as e:
            print(f"❌ Periodic cleanup error: {e}")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🌐 INTERNET DOWNLOADER - DEBUG MODE")
    print("="*70)
    print(f"📁 Temporary folder: {DOWNLOAD_FOLDER}")
    print(f"🖥️  System temp: {tempfile.gettempdir()}")
    
    # List existing files
    if os.path.exists(DOWNLOAD_FOLDER):
        files = os.listdir(DOWNLOAD_FOLDER)
        if files:
            print(f"\n⚠️ Found {len(files)} existing file(s) in temp folder:")
            for f in files:
                file_path = os.path.join(DOWNLOAD_FOLDER, f)
                size = os.path.getsize(file_path) / (1024 * 1024)
                print(f"   - {f} ({size:.2f} MB)")
        else:
            print(f"✅ Temp folder is empty")
    
    # Clean up old files
    print("\n🧹 Cleaning up old files...")
    cleanup_old_files(DOWNLOAD_FOLDER, max_age_hours=1)
    
    # Start periodic cleanup thread
    cleanup_thread = threading.Thread(target=periodic_cleanup, daemon=True)
    cleanup_thread.start()
    
    print("\n🚀 Starting server...")
    print("📱 Local access: http://127.0.0.1:5000")
    print("🌐 Network access: http://0.0.0.0:5000")
    print("\n💡 Debug logging is ENABLED")
    print("📝 Watch the console for detailed download information")
    print("\n⚠️  Press Ctrl+C to stop the server\n")
    print("="*70 + "\n")
    
    # Start Flask development server
    app.run(debug=True, host="0.0.0.0", port=5000, threaded=True)