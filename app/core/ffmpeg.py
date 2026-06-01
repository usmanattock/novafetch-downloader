import shutil
import subprocess

def is_ffmpeg_installed():
    """Check if ffmpeg is available in the system path."""
    return shutil.which('ffmpeg') is not None

def get_ffmpeg_version():
    """Return the ffmpeg version if installed."""
    if not is_ffmpeg_installed():
        return "Not found"
    try:
        result = subprocess.run(['ffmpeg', '-version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return result.stdout.split('\n')[0]
    except Exception:
        return "Unknown"
