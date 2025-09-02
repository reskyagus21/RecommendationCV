import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from app.respon import llm_response

def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def screen_cv(qualif_path: str, cv_path: str, model: str = "llama3.2:3b"):
    qualifications = load_json(qualif_path)  
    cv_list = load_json(cv_path)

    qualif_embeddings = np.array([q["embedding"] for q in qualifications], dtype="float32")
    dim = len(qualif_embeddings[0])
    index = faiss.IndexFlatIP(dim) 
    faiss.normalize_L2(qualif_embeddings)
    index.add(qualif_embeddings)

    embedder = SentenceTransformer("model/bge-m3")

    results = []
    for cv in cv_list:
        cv_embedding = embedder.encode(cv["context"], normalize_embeddings=True)
        cv_embedding = np.array([cv_embedding], dtype="float32")
        faiss.normalize_L2(cv_embedding)

        scores, _ = index.search(cv_embedding, len(qualif_embeddings))
        mean_score = float(np.mean(scores))

        prompt = f"""
Anda adalah HR Assistant yang sangat ahli dalam menyeleksi kandidat.
Requirement pekerjaan:
{json.dumps([q["text"] for q in qualifications], indent=2)}

CV kandidat:
Filename: {cv["filename"]}
Isi ringkas: {cv["context"][:300]}

Berdasarkan requirement di atas, jelaskan secara singkat mengapa merekomendasikan CV ini sesuai data yang tersedia dan tidak menambah penjelasan yang tidak ada dalam data.
"""
        explanation = llm_response(prompt, model=model)

        results.append({
            "filename": cv["filename"],
            "score": mean_score,
            "explanation": explanation
        })

    results_sorted = sorted(results, key=lambda x: x["score"], reverse=True)
    top_cv = results_sorted[0]

    return {
        "ranking": results_sorted,
        "recommended": top_cv
    }
