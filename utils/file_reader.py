from pypdf import PdfReader
from docx import Document


def extract_from_pdf(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n".join(pages)


def extract_from_docx(uploaded_file):
    doc = Document(uploaded_file)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def extract_text(uploaded_file):
    """Detect the file type from its name and extract plain text."""
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        return extract_from_pdf(uploaded_file)
    elif filename.endswith(".docx"):
        return extract_from_docx(uploaded_file)
    elif filename.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")
    else:
        return ""