import json
from sentence_transformers import SentenceTransformer
from app.convert import pdf_to_text

embed_model = SentenceTransformer("model/bge-m3")

def load_qualifications(file=None, text_area: str = None, output_path: str = "dokument/json/qualification.json"):
    qualifications = []

    if file:
        text = pdf_to_text(file)
        qualifications.extend([line.strip() for line in text.split("\n") if line.strip()])

    if text_area:
        qualifications.extend([line.strip() for line in text_area.split("\n") if line.strip()])

    qualifications = list(set(qualifications))

    embeddings = embed_model.encode(qualifications, convert_to_tensor=False).tolist()

    qualification_data = []
    for qual, emb in zip(qualifications, embeddings):
        qualification_data.append({
            "text": qual,
            "embedding": emb
        })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(qualification_data, f, ensure_ascii=False, indent=4)

    return qualification_data
