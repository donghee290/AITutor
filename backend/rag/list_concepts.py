import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from graph.knowledge_graph import KnowledgeGraph

def list_c():
    kg = KnowledgeGraph()
    try:
        with kg._driver.session() as s:
            res = s.run("MATCH (c:Concept) RETURN c.id as cid")
            ids = [r["cid"] for r in res]
            print(f"Total concepts: {len(ids)}")
            for cid in ids:
                print(f"- {cid}")
    finally:
        kg.close()

if __name__ == "__main__":
    list_c()
