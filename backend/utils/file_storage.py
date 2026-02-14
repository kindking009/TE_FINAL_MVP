import os
import shutil
from pathlib import Path
from uuid import uuid4
from fastapi import UploadFile, HTTPException

from backend.config import settings

class FileStorage:
    """
    Handles file storage operations.
    Ensures safe saving and unique naming of uploaded files.
    """

    @staticmethod
    async def save_upload(file: UploadFile) -> str:
        """
        Saves an uploaded file to the configured upload directory.
        Generates a unique filename to prevent collisions.

        :param file: The FastAPI UploadFile object
        :return: The absolute path to the saved file as a string
        """
        if not file.filename:
            raise HTTPException(status_code=400, detail="Filename is missing")

        # Extract extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext != ".pdf":
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        # Generate unique filename (UUID)
        unique_name = f"{uuid4()}{file_ext}"
        file_path = settings.UPLOAD_DIR / unique_name

        try:
            # Write file in chunks to handle large files efficiently
            with open(file_path, "wb") as buffer:
                while content := await file.read(1024 * 1024):  # 1MB chunks
                    buffer.write(content)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

        return str(file_path)

    @staticmethod
    def delete_file(file_path: str) -> bool:
        """
        Deletes a file from the filesystem.
        """
        path = Path(file_path)
        if path.exists() and path.is_file():
            try:
                os.remove(path)
                return True
            except OSError:
                return False
        return False