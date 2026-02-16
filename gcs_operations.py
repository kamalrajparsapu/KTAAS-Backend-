from google.cloud import storage

# Instantiates a client
storage_client = storage.Client()


def list_gcs_buckets():
    """Lists all buckets."""
    buckets = storage_client.list_buckets()
    bucket_name_list = []
    for bucket in buckets:
        bucket_name_list.append(bucket.name)
    return bucket_name_list


def create_gcs_bucket(bucket_name):
    # Creates the new bucket
    storage_client.create_bucket(bucket_name)
    return True


def list_objects_gcs_bucket(bucket_name):
    """Lists all the blobs in the bucket."""
    blobs = storage_client.list_blobs(bucket_name)
    blob_name_list = []
    for blob in blobs:
        blob_name_list.append(blob.name)
    return blob_name_list


def upload_blob_gcs_bucket(bucket_name, source_file_name, destination_blob_name):
    """Uploads a file to the bucket."""
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)
    blob.upload_from_filename(source_file_name)
    return True


def download_blob_gcs_bucket(bucket_name, source_blob_name, destination_file_name):
    """Downloads a blob from the bucket."""
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(source_blob_name)
    blob.download_to_filename(destination_file_name)
    return True


def delete_blob(bucket_name, blob_name):
    """Deletes a blob from the bucket."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    blob.delete()
    return True
