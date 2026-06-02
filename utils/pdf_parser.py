import io
from PyPDF2 import PdfReader

def extract_text_from_pdf(uploaded_file):
    """
    User ke upload kiye huye PDF se text nikalta hai.
    """
    text = ""
    try:
        # Streamlit uploaded_file directly file nahi hota, ek bytes object hota hai
        # Isliye hum usko io.BytesIO se read karne layak banate hain
        pdf_reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))
        
        # Har page par loop karke text extract karna
        for page in pdf_reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
                
        return text.strip()
    except Exception as e:
        return f"Error extracting PDF: {str(e)}"