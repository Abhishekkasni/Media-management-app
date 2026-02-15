import os
from dotenv import load_dotenv
from imagekitio import ImageKit

# You MUST call this to load variables from your .env file
load_dotenv()

# Following the doc screenshot exactly:
imagekit = ImageKit(
    private_key=os.environ.get("IMAGEKIT_PRIVATE_KEY")
)

# Store URL endpoint for reuse as shown in your docs
URL_ENDPOINT = os.environ.get("IMAGEKIT_URL_ENDPOINT")