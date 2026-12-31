import os

try:
    import boto3
except ImportError:
    boto3 = None

BUCKET_NAME = "your-bucket-name"
AWS_REGION = "ap-south-1"
AWS_ACCESS_KEY = os.environ.get("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")

def get_s3_client():

    if boto3 is None:
        return None

    if not AWS_ACCESS_KEY or not AWS_SECRET_KEY:
        return None

    try:
        s3 = boto3.client(
            "s3",
            region_name=AWS_REGION,
            aws_access_key_id=AWS_ACCESS_KEY,
            aws_secret_access_key=AWS_SECRET_KEY
        )
        return s3
    except Exception:
        return None

def upload_to_aws(file_path, filename, tier):

    s3 = get_s3_client()

    if s3 is None:
        return False

    try:
        key = tier + "/" + filename
        s3.upload_file(file_path, BUCKET_NAME, key)
        return True
    except Exception:
        return False

def delete_from_aws(filename, tier):

    s3 = get_s3_client()

    if s3 is None:
        return False

    try:
        key = tier + "/" + filename
        s3.delete_object(Bucket=BUCKET_NAME, Key=key)
        return True
    except Exception:
        return False

def move_in_aws(filename, old_tier, new_tier):

    s3 = get_s3_client()

    if s3 is None:
        return False

    try:
        old_key = old_tier + "/" + filename
        new_key = new_tier + "/" + filename

        s3.copy_object(
            Bucket=BUCKET_NAME,
            CopySource={"Bucket": BUCKET_NAME, "Key": old_key},
            Key=new_key
        )

        s3.delete_object(Bucket=BUCKET_NAME, Key=old_key)

        return True
    except Exception:
        return False

