import fitz  # PyMuPDF
from pathlib import Path
from fastapi import HTTPException

class PDFParser:
    """
    Service responsible for extracting raw text from PDF files.
    """

    @staticmethod
    def extract_text(file_path: str) -> str:
        """
        Extracts text from a given PDF file path.

        :param file_path: Absolute path to the PDF file.
        :return: Extracted text as a string.
        """
        path = Path(file_path)

        if not path.exists():
            raise HTTPException(status_code=404, detail="File not found")

        try:
            # Open the document
            doc = fitz.open(path)
            text = ""

            # Iterate through pages
            for page in doc:
                text += page.get_text() + "\n"

            return text.strip()

        except Exception as e:
            # Log error internally in a real app
            raise HTTPException(status_code=500, detail=f"Failed to parse PDF: {str(e)}")