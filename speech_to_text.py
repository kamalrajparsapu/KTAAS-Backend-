# -*- coding: utf-8 -*

import os
from langchain.docstore.document import Document

from gcs_operations import (
    upload_blob_gcs_bucket,
    delete_blob,
)

AUDIO_FRAME_PER_SECOND = 16000


def google_speech_to_text(file_path, language_code):
    from google.cloud import speech

    GCS_BUCKET_NAME = "genai-platform"
    documents_list = []
    client = speech.SpeechClient()
    bucket_name = GCS_BUCKET_NAME
    source_file_name = file_path
    destination_blob_name = os.path.basename(file_path)
    upload_blob_gcs_bucket(bucket_name, source_file_name, destination_blob_name)

    storage_uri = "gs://" + bucket_name + "/" + destination_blob_name
    audio = speech.RecognitionAudio(uri=storage_uri)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=AUDIO_FRAME_PER_SECOND,
        language_code=language_code,
    )
    operation = client.long_running_recognize(config=config, audio=audio)
    print("Waiting for GCP Speech to text operation to complete")
    response = operation.result(timeout=3600)
    #print(response._pb)

    result_count = 0
    start = 0
    for result in response.results:
        if result_count != len(response.results):
            result_count += 1
            end = result.result_end_time.seconds
            
            documents_list.append(
                Document(
                    page_content=result.alternatives[0].transcript,
                    metadata={
                        "source" : file_path,
                        "start": start,
                        "end": end
                        }
                    )
                )
            start = end
    delete_blob(bucket_name, destination_blob_name)
    return documents_list
