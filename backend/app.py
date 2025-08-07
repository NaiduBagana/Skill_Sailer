import os
import streamlit as st
import PyPDF2 as pdf
from dotenv import load_dotenv
import openai


load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")


client = openai.OpenAI(api_key=api_key)


def input_pdf_text(uploaded_file):
    reader = pdf.PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def get_openai_response(prompt):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  
        messages=[
            {"role": "system", "content": "You are an expert ATS resume evaluator."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=1000
    )
    return response.choices[0].message.content

input_prompt_template = """
Hey Act Like a skilled or very experienced ATS (Application Tracking System)
with a deep understanding of the tech field of {jd}. Your task is to evaluate the resume based on the given job description.
You must consider the job market is very competitive and you should provide 
best assistance for improving their resumes. Assign the percentage Matching based 
on {jd} and the missing keywords with high accuracy. Be honest with the score, even if the score gets 0% match.
Also say if I am unfit for the job and suggest a better alternative job role based on my technical skills.

resume: {text}
description: {jd}
"""

st.set_page_config(page_title="Smart ATS")
st.title("Smart ATS")
st.text("📄 Improve Your Resume with AI-Powered Job Fit Evaluation")

jd = st.text_area("Paste the Job Description", placeholder="Enter the job description here...")

uploaded_file = st.file_uploader("Upload Your Resume (PDF)", type="pdf", help="Upload your resume as a PDF file")

submit = st.button("Submit")

if submit:
    if uploaded_file is not None and jd.strip() != "":
        with st.spinner("Analyzing your resume..."):
            try:
                text = input_pdf_text(uploaded_file)
                input_prompt = input_prompt_template.format(jd=jd, text=text)
                response = get_openai_response(input_prompt)
                st.subheader("📊 AI Evaluation Result")
                st.write(response)
            except Exception as e:
                st.error(f"❌ Something went wrong:\n\n{e}")
    else:
        st.warning("⚠️ Please provide both the job description and your resume.")