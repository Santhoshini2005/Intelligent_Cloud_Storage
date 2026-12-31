import os
import shutil

from aws_storage import upload_to_aws, delete_from_aws, move_in_aws

BASE_FOLDER = "uploads"

def create_folders():

    for tier in ["Hot", "Warm", "Cold"]:

        folder = os.path.join(BASE_FOLDER, tier)

        os.makedirs(folder, exist_ok=True)

def save_to_cloud(file, filename, tier):

    create_folders()

    path = os.path.join(BASE_FOLDER, tier, filename)

    file.save(path)

    upload_to_aws(path, filename, tier)

    return path

def move_file(filename, old_tier, new_tier):

    create_folders()

    old_path = os.path.join(BASE_FOLDER, old_tier, filename)
    new_path = os.path.join(BASE_FOLDER, new_tier, filename)

    if os.path.exists(old_path):
        shutil.move(old_path, new_path)

    move_in_aws(filename, old_tier, new_tier)

def delete_from_cloud(filename, tier):

    path = os.path.join(BASE_FOLDER, tier, filename)

    if os.path.exists(path):
        os.remove(path)

    delete_from_aws(filename, tier)

def get_file_path(filename, tier):

    path = os.path.join(BASE_FOLDER, tier, filename)

    return path

