import json, os

# 输入目录（包含 GEE 导出的文件）
d = "/output_data_GEE/"

manifest = []
records = []

years = [2021,2022,2023]

for y in years:
    tif = f"AGBD_{y}.tif"
    zs = f"zonal_stats_{y}.csv"
    samples = f"sample_points_{y}.csv"
    hotspots = f"hotspots_{y}.geojson"
    # summary record for year-level raster
    rec = {
        "id": f"agbd_{y}",
        "type": "raster",
        "year": y,
        "path": os.path.join(d, tif),
        "summary_text": f"AGBD map for {y}. Use to compute per-pixel Mg/ha. Derived from embeddings + GEDI L4A.",
        "keywords":["agbd","raster","{y}"],
        "provenance": {"file": tif}
    }
    records.append(rec)
    manifest.append({"file_id":rec["id"], "file_type":"tif", "path":rec["path"], "year":y, "summary_text":rec["summary_text"]})

    # zonal record (aggregates)
    recz = {
      "id": f"zonal_{y}",
      "type": "table",
      "year": y,
      "path": os.path.join(d, zs),
      "summary_text": f"Zonal stats per admin for {y} (total_agb_Mg, mean_agbd_Mg_ha, area_ha, std).",
      "provenance": {"file": zs}
    }
    records.append(recz)
    manifest.append({"file_id":recz["id"], "file_type":"csv", "path":recz["path"], "year":y, "summary_text":recz["summary_text"]})

    # hotspots
    rechead = {
      "id": f"hotspots_{y}",
      "type": "geojson",
      "year": y,
      "path": os.path.join(d, hotspots),
      "summary_text": f"Hotspot polygons for {y} (polygons with mean_agbd_Mg_ha, total_agb_Mg, area_ha).",
      "provenance": {"file":hotspots}
    }
    records.append(rechead)
    manifest.append({"file_id":rechead["id"], "file_type":"geojson", "path":rechead["path"], "year":y, "summary_text":rechead["summary_text"]})

# add provenance file
prov_path = os.path.join(d,"model_provenance.csv")
manifest.append({"file_id":"provenance","file_type":"csv","path":prov_path,"year":None,"summary_text":"Model provenance and metrics"})

# dump manifest and records
with open(os.path.join(d,"manifest.json"),"w") as f:
    json.dump(manifest,f,indent=2)

with open(os.path.join(d,"records.jsonl"),"w") as f:
    for r in records:
        f.write(json.dumps(r,ensure_ascii=False)+"\n")

print("manifest.json and records.jsonl created.")
