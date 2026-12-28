# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb"]
# ///
"""Building footprints around the route from Overture Maps (OSM + Microsoft + Google
open buildings, conflated). Writes data-cache/overture-buildings.json:
[{id, sources, class, height, levels, roof_material, ring:[[lon,lat],...]}].
Run: uv run tools/route/overture_buildings.py"""
import json, sys
from pathlib import Path
import duckdb
OUT = Path(__file__).resolve().parents[2] / 'data-cache' / 'overture-buildings.json'
RELEASE = sys.argv[1] if len(sys.argv) > 1 else '2026-12-16.0'
W, S, E, N = -74.08, 4.50, -73.90, 4.62
con = duckdb.connect()
con.execute("INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2';")
q = f"""
SELECT id, list_transform(sources, lambda s: s.dataset) AS src, class, height, num_floors, roof_material,
       ST_AsGeoJSON(geometry) AS g
FROM read_parquet('s3://overturemaps-us-west-2/release/{RELEASE}/theme=buildings/type=building/*', hive_partitioning=1)
WHERE bbox.xmin BETWEEN {W} AND {E} AND bbox.ymin BETWEEN {S} AND {N}
"""
rows = con.execute(q).fetchall()
out = []
for id_, src, cls, h, fl, roof, g in rows:
    gj = json.loads(g)
    ring = gj['coordinates'][0] if gj['type'] == 'Polygon' else gj['coordinates'][0][0]
    out.append({'id': id_, 'sources': src, 'class': cls, 'height': h, 'levels': fl, 'roof_material': roof,
                'ring': [[round(x, 7), round(y, 7)] for x, y in ring]})
OUT.write_text(json.dumps(out))
from collections import Counter
print(len(out), 'buildings', Counter(tuple(o['sources']) for o in out).most_common(5))
