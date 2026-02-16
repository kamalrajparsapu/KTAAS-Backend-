from moviepy.editor import AudioFileClip, VideoFileClip

# Custom imports
from utils import get_file_extension
from exceptions import GenaicoreMethodException

def extract_audio_from_video(video_file_path, output_audio_path):
    """Extract audio mp3 from mp4 Video

    Args:
        video_file_path (str): Path of the input mp4 file
        output_audio_path (str): Path of the output mp3 file

    Returns (Boolean): True or False

    Raises:
        idpcore.src.exceptions.IdpFileFormatException
    """
    audioclip = AudioFileClip(video_file_path)
    audioclip.write_audiofile(output_audio_path)
    return True
