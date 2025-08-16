import os
import cloudinary

cloudinary.config(
    cloud_name=os.getenv("CLOUD_NAME"),
    api_key=os.getenv("API_KEY"),
    api_secret=os.getenv("API_SECRET"),
    secure=True
)

def upload(path):

    result = cloudinary.uploader.upload_large(
        path,
        resource_type='video'
    )
    print(result['secure_url'])

    return result['secure_url']