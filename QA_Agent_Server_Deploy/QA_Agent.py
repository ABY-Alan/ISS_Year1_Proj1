# Cell: ingest_records_to_pinecone
import os, json
from tqdm import tqdm
import openai
from pinecone import Pinecone, ServerlessSpec

# ========== 配置 ==========
OPENAI_API_KEY = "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" 
PINECONE_API_KEY = "pcsk_5TvZ2h_4cdTazL1WWFCyejBSyxBwQNMBU2rpe3crChgnvSRESh8KW5M2VtdFF1xNdWgSm6"
INDEX_NAME = "biomass-records"
EMBED_MODEL = "text-embedding-3-small"   # 或 "text-embedding-3-large"
BATCH_SIZE = 50

openai.api_key = OPENAI_API_KEY

# ✅ 新写法：初始化 Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)

# 如果没有 index 就创建一个（serverless 方式）
dim = 1536  # text-embedding-3-small 的维度

# 获取 index 句柄
index = pc.Index(INDEX_NAME)

# ========== 读取 records.jsonl ==========
records = []

with open("output_data_GEE/records.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        obj = json.loads(line)
        # Ensure required fields exist
        # Normalize metadata: ensure id, summary_text, year, file_type, path
        obj.setdefault("id", obj.get("file_id") or obj.get("id") or None)
        obj.setdefault("summary_text", obj.get("summary_text") or "")
        obj.setdefault("year", obj.get("year") or None)
        obj.setdefault("file_type", obj.get("type") or obj.get("file_type") or "")
        records.append(obj)

print(f"Loaded {len(records)} records.")

# ========== Helper: embed texts in batches ==========
from openai import OpenAI
client = OpenAI(api_key=OPENAI_API_KEY)

def embed_texts(texts):
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [r.embedding for r in resp.data]
    
def clean_metadata(d):
    """Remove None values so Pinecone accepts metadata"""
    return {k: v for k, v in d.items() if v is not None}

# ========== Batch upsert to Pinecone ==========
def upsert_records(records, batch_size=BATCH_SIZE):
    for i in tqdm(range(0, len(records), batch_size)):
        batch = records[i:i+batch_size]
        texts = [r["summary_text"] for r in batch]
        # Optionally add a short metadata text to summary_text (e.g., year, file type)
        # texts = [f"{r['summary_text']} (year:{r.get('year')})" for r in batch]
        embeddings = embed_texts(texts)
        to_upsert = []
        for rec, emb in zip(batch, embeddings):
            # Choose metadata fields to store directly for filtering
            metadata = clean_metadata ({
                "id": rec.get("id"),
                "year": rec.get("year"),
                "file_type": rec.get("file_type"),
                "path": rec.get("path"),
                # include numeric fields if exist so we can filter on them (strings ok)
                # e.g. mean_agbd_Mg_ha, total_agb_Mg, area_ha, rmse
                "mean_agbd_Mg_ha": rec.get("mean_agbd_Mg_ha"),
                "total_agb_Mg": rec.get("total_agb_Mg"),
                "area_ha": rec.get("area_ha"),
                "source_summary": rec.get("summary_text")[:1000]  # truncated copy in metadata
            })
            to_upsert.append((rec["id"], emb, metadata))
        index.upsert(vectors=to_upsert)
    print("Upsert completed.")

upsert_records(records)




from openai import OpenAI
from typing import List

# 初始化 OpenAI 客户端
client = OpenAI(api_key=OPENAI_API_KEY)

OPENAI_MODEL_CHAT = "gpt-4o"   # 你想用的对话模型
TOP_K = 5

# -------- Embedding 查询 --------
def embed_query(q):
    resp = client.embeddings.create(model=EMBED_MODEL, input=q)
    return resp.data[0].embedding

# -------- 从 Pinecone 检索 --------
def retrieve_records(query: str, top_k=TOP_K, filter_metadata: dict = None):
    vec = embed_query(query)
    if filter_metadata:
        res = index.query(vector=vec, top_k=top_k, include_metadata=True, filter=filter_metadata)
    else:
        res = index.query(vector=vec, top_k=top_k, include_metadata=True)

    matches = res["matches"]
    records = []
    for m in matches:
        rec = {
            "id": m["id"],
            "score": m["score"],
            "metadata": m.get("metadata", {}),
            "summary_text": m["metadata"].get("source_summary", "")
        }
        records.append(rec)
    return records

# -------- 构建提示 --------
def build_prompt_from_records(query, records: List[dict]):
    context_lines = []
    for i, r in enumerate(records):
        md = r["metadata"]
        line = (f"[{i+1}] id={r['id']}, score={r['score']:.3f}, "
                f"year={md.get('year')}, type={md.get('file_type')}, path={md.get('path')}\n"
                f"summary: {r.get('summary_text')}")
        context_lines.append(line)
    context = "\n\n".join(context_lines)

    prompt = f"""You are given the following contextual records (extracted from biomass datasets). 
Use them to answer the question exactly, and list sources.

Context records:
{context}

Question: {query}

Answer constraints:
- Give a short direct numeric answer (if applicable).
- Provide a one-sentence explanation of confidence (use model_provenance if needed).
- List the records used as sources with their ids and a one-line note.
"""
    return prompt

# -------- 调用 ChatCompletion --------
def answer_query(query, filter_metadata=None):
    recs = retrieve_records(query, top_k=TOP_K, filter_metadata=filter_metadata)
    prompt = build_prompt_from_records(query, recs)

    resp = client.chat.completions.create(
        model=OPENAI_MODEL_CHAT,
        messages=[
            {"role": "system", "content": "You are a precise domain assistant for forest biomass."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.0,
        max_tokens=512
    )

    ans = resp.choices[0].message.content
    provenance = [{"id": r["id"], "path": r["metadata"].get("path"), "score": r["score"]} for r in recs]
    return ans, provenance

# -------- 示例 --------
# q = "What was the total aboveground biomass in Singapore in 2023 (Mg)?"
# ans, prov = answer_query(q, filter_metadata={"year": {"$eq": 2023}})
# print(ans)
# print("Provenance:", prov)

