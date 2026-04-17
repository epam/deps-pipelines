from pydantic import BaseModel


class BlobFileModel(BaseModel):
    blob_name: str
