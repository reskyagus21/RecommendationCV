import streamlit as st
import requests

API_URL = "http://localhost:8000"  

st.set_page_config(
    page_title="HR Assistant",
    layout="wide"
)

st.title("HR Assistant – CV Screening")

st.header("1. Upload CV (PDF)")
uploaded_cvs = st.file_uploader(
    "Pilih file CV dalam format PDF",
    type=["pdf"],
    accept_multiple_files=True
)

if st.button("Upload & Convert CV"):
    if uploaded_cvs:
        files = [("files", (cv.name, cv, "application/pdf")) for cv in uploaded_cvs]
        response = requests.post(f"{API_URL}/convert", files=files)
        if response.status_code == 200:
            st.success("CV berhasil diupload dan dikonversi ✅")
            st.json(response.json())
        else:
            st.error(f"Error: {response.text}")
    else:
        st.warning("⚠️ Harap upload minimal 1 file CV (PDF)!")


st.header("2. Upload / Input Qualification")

qual_files = st.file_uploader(
    "Upload file requirement (txt/json/pdf)", 
    type=["txt", "json", "pdf"], 
    accept_multiple_files=True
)
qual_text = st.text_area("Atau tulis requirement langsung di sini")

if st.button("Upload Requirement"):
    files = None
    if qual_files:
        files = [("files", (qf.name, qf, "application/octet-stream")) for qf in qual_files]

    data = {"qualification_text": qual_text} if qual_text else {}

    response = requests.post(f"{API_URL}/qualifications", files=files, data=data)
    if response.status_code == 200:
        st.success("Requirement berhasil disimpan ✅")
        st.json(response.json())
    else:
        st.error(f"Error: {response.text}")


st.header("3. Hasil Rekomendasi CV")
top_n = st.number_input("Mau ambil berapa kandidat terbaik?", min_value=1, max_value=100, value=3)

if st.button("Lihat Rekomendasi"):
    response = requests.post(f"{API_URL}/result", params={"top_n": top_n})
    if response.status_code == 200:
        result = response.json()
        st.success("Hasil seleksi berhasil didapat ✅")

        st.subheader("Ranking Kandidat")
        st.table(result["ranking"])

        st.subheader("Kandidat Terbaik")
        if isinstance(result["recommended"], list):
            for idx, kandidat in enumerate(result["recommended"], start=1):
                st.markdown(f"**{idx}. {kandidat}**")
        else:
            st.write(result["recommended"])

        st.subheader("File CV yang Terpilih")
        for f in result["selected_files"]:
            st.write(f"✅ {f}")
    else:
        st.error(f"Error: {response.text}")
