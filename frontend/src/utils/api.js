// frontend/src/utils/api.js

export const analyzeResumeAPI = async (pdfFile, jobDescription) => {
  const formData = new FormData();
  formData.append('resume', pdfFile);
  formData.append('job_description', jobDescription);

  try {
    // Calling our FastAPI backend
    const response = await fetch('http://127.0.0.1:8000/api/analyze', {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Analysis failed on the server.');
    }

    return await response.json();
  } catch (error) {
    console.error("API Fetch Error:", error);
    throw error;
  }
};