from pydub import AudioSegment

AUDIO_FRAME_PER_SECOND = 16000

def convert_mp3_to_wav(input_audio_path, output_audio_path):
    """Convert mp3 to wav

    Args:
        input_audio_path (str): Path of the input mp3 file
        output_audio_path (str): Path of the output wav file

    Returns (Boolean): True or False

    Raises:
        idpcore.src.exceptions.IdpGeneratorException
    """
    sound = AudioSegment.from_mp3(input_audio_path)
    sound = sound.set_frame_rate(AUDIO_FRAME_PER_SECOND)
    sound = sound.set_channels(1)
    sound.export(output_audio_path, format="wav")
    return True
