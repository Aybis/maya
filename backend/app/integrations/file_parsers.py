from typing import Optional
import os


class FileParser:
    """Parse different file types and extract text."""

    @staticmethod
    async def parse_file(file_path: str) -> str:
        """Parse file based on extension and return text content."""
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()

        if ext == ".txt":
            return await FileParser.parse_txt(file_path)
        elif ext == ".pdf":
            return await FileParser.parse_pdf(file_path)
        elif ext == ".docx":
            return await FileParser.parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

    @staticmethod
    async def parse_txt(file_path: str) -> str:
        """Parse plain text file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            raise Exception(f"Error parsing TXT file: {str(e)}")

    @staticmethod
    async def parse_pdf(file_path: str) -> str:
        """Parse PDF file using PyPDF2."""
        try:
            from PyPDF2 import PdfReader

            text = []
            with open(file_path, "rb") as f:
                reader = PdfReader(f)
                for page in reader.pages:
                    text.append(page.extract_text())

            return "\n".join(text)

        except ImportError:
            raise Exception(
                "PyPDF2 not installed. Install with: pip install PyPDF2"
            )
        except Exception as e:
            raise Exception(f"Error parsing PDF file: {str(e)}")

    @staticmethod
    async def parse_docx(file_path: str) -> str:
        """Parse DOCX file using python-docx."""
        try:
            from docx import Document

            doc = Document(file_path)
            text = []

            for para in doc.paragraphs:
                if para.text.strip():
                    text.append(para.text)

            return "\n".join(text)

        except ImportError:
            raise Exception(
                "python-docx not installed. Install with: pip install python-docx"
            )
        except Exception as e:
            raise Exception(f"Error parsing DOCX file: {str(e)}")


file_parser = FileParser()
