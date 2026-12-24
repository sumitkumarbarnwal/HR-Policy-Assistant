
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from psycopg.types.json import Jsonb

load_dotenv()

from src.ingestion import load_documents


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""]
    )

    return splitter.split_documents(documents)


def generate_embeddings(chunks):

    model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    texts = [chunk.page_content for chunk in chunks]

    vectors = model.embed_documents(texts)

    return model, vectors



def get_connection():

    conn = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    register_vector(conn)

    return conn

def ingest_policy_documents():

    documents = load_documents()

    chunks = split_documents(documents)

    model, vectors = generate_embeddings(chunks)

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # Replace existing policy chunks with freshly ingested data
            cur.execute("DELETE FROM policy_chunks")

            for chunk, vector in zip(chunks, vectors):

                metadata = chunk.metadata

                cur.execute(
                    """
                    INSERT INTO policy_chunks (
                        content,
                        source,
                        doc_id,
                        version,
                        effective_date,
                        office,
                        employee_type,
                        page,
                        embedding
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        chunk.page_content,
                        metadata.get("source"),
                        metadata.get("doc_id"),
                        metadata.get("version"),
                        metadata.get("effective_date"),
                        Jsonb(metadata["office"]) if metadata.get("office") is not None else None,
                        Jsonb(metadata["employee_type"]) if metadata.get("employee_type") is not None else None,
                        metadata.get("page"),
                        vector
                    )
                )

        conn.commit()

        return {
            "success": True,
            "documents": len(documents),
            "chunks": len(chunks),
            "message": "Policy documents ingested successfully."
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()



def keyword_search(question, conn, office, employee_type, top_k=5):

    with conn.cursor() as cur:

        cur.execute(
            """
            SELECT id, content, source, version, effective_date, page
            FROM policy_chunks
            WHERE
                (office IS NULL OR office @> jsonb_build_array(%s::text))
                AND
                (employee_type IS NULL OR employee_type @> jsonb_build_array(%s::text))
                AND NOT (
                    source = 'Leave_Policy_v1_2025.pdf'
                    AND EXISTS (
                        SELECT 1
                        FROM policy_chunks newer
                        WHERE newer.source = 'Leave_Policy_v2_2027.pdf'
                    )
                )
                AND to_tsvector('english', content)
                    @@ websearch_to_tsquery('english', %s)
            ORDER BY ts_rank_cd(
                to_tsvector('english', content),
                websearch_to_tsquery('english', %s)
            ) DESC
            LIMIT %s
            """,
            (office, employee_type, question, question, top_k)
        )

        rows = cur.fetchall()

        return [
            {
                "id": row[0],
                "content": row[1],
                "source": row[2],
                "version": row[3],
                "effective_date": row[4],
                "page": row[5]
            }
            for row in rows
        ]


def vector_search(question, model, conn, office, employee_type, top_k=5):

    query_vector = model.embed_query(question)

    with conn.cursor() as cur:

        cur.execute(
            """
            SELECT id, content, source, version, effective_date, page
            FROM policy_chunks
            WHERE
                (office IS NULL OR office @> jsonb_build_array(%s::text))
                AND
                (employee_type IS NULL OR employee_type @> jsonb_build_array(%s::text))
                AND NOT (
                    source = 'Leave_Policy_v1_2025.pdf'
                    AND EXISTS (
                        SELECT 1
                        FROM policy_chunks newer
                        WHERE newer.source = 'Leave_Policy_v2_2027.pdf'
                    )
                )
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (office, employee_type, query_vector, top_k)
        )

        rows = cur.fetchall()

        return [
            {
                "id": row[0],
                "content": row[1],
                "source": row[2],
                "version": row[3],
                "effective_date": row[4],
                "page": row[5]
            }
            for row in rows
        ]


def hybrid_search(
    question,
    model,
    conn,
    office,
    employee_type,
    top_k=5
):
    # Convert question into embedding
    query_vector = model.embed_query(question)

    # Common filters for both keyword and vector search
    filters = """
    (office IS NULL OR office @> jsonb_build_array(%s::text))
    AND
    (employee_type IS NULL OR employee_type @> jsonb_build_array(%s::text))
    AND NOT (
        source = 'Leave_Policy_v1_2025.pdf'
        AND EXISTS (
            SELECT 1
            FROM policy_chunks newer
            WHERE newer.source = 'Leave_Policy_v2_2027.pdf'
        )
    )
"""


    with conn.cursor() as cur:

        #  Keyword search kar rahe hai aha 
        cur.execute(
            f"""
            SELECT id
            FROM policy_chunks
            WHERE {filters}
            AND to_tsvector('english', content)
                @@ websearch_to_tsquery('english', %s)
            ORDER BY ts_rank_cd(
                to_tsvector('english', content),
                websearch_to_tsquery('english', %s)
            ) DESC
            LIMIT 10
            """,
            (office, employee_type, question, question)
        )

        keyword_results = cur.fetchall()

        #  Vector search is happeining here 
        cur.execute(
            f"""
            SELECT id
            FROM policy_chunks
            WHERE {filters}
            ORDER BY embedding <=> %s::vector
            LIMIT 10
            """,
            (office, employee_type, query_vector)
        )

        vector_results = cur.fetchall()

        #  Reciprocal Rank Fusion iska matlab hai ki dono search results ko combine kar rahe hai ranking ke liye
        rrf_scores = {}
        k = 60

        for rank, row in enumerate(keyword_results, start=1):
            chunk_id = row[0]
            rrf_scores[chunk_id] = (
                rrf_scores.get(chunk_id, 0) + 1 / (k + rank)
            )

        for rank, row in enumerate(vector_results, start=1):
            chunk_id = row[0]
            rrf_scores[chunk_id] = (
                rrf_scores.get(chunk_id, 0) + 1 / (k + rank)
            )

        #Sort kar rahe hai RRF score ke basis pe 
        ranked_ids = sorted(
            rrf_scores,
            key=rrf_scores.get,
            reverse=True
        )

        if not ranked_ids:
            return []

        # ab aha hum Final results fetch kar rahe hain
        cur.execute(
            """
            SELECT id, content, source, version,
                   effective_date, page
            FROM policy_chunks
            WHERE id = ANY(%s)
            """,
            (ranked_ids[:top_k],)
        )

        results = cur.fetchall()
        result_map = {row[0]: row for row in results}

        return [
            {
                "id": chunk_id,
                "content": result_map[chunk_id][1],
                "source": result_map[chunk_id][2],
                "version": result_map[chunk_id][3],
                "effective_date": result_map[chunk_id][4],
                "page": result_map[chunk_id][5],
                "rrf_score": rrf_scores[chunk_id]
            }
            for chunk_id in ranked_ids[:top_k]
            if chunk_id in result_map
        ]



    



if __name__ == "__main__":

    model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    conn = get_connection()

    question = "How many sick leaves can an intern take?"

    results = hybrid_search(
        question=question,
        model=model,
        conn=conn,
        office="Bengaluru",
        employee_type="intern",
        top_k=10
    )

    for result in results:

        print("\n" + "=" * 60)
        print("SOURCE:", result["source"])
        print("CHUNK ID:", result["id"])
        print("RRF SCORE:", result["rrf_score"])
        print("=" * 60)

        print(result["content"])

    conn.close()




    question = "What is the effective date of the latest leave policy?"
    results = hybrid_search(
        question=question,
        model=model,
        conn=conn,
        office="Chennai",
        employee_type="Full-time",
        top_k=10
    )

    for result in results:

        print("\n" + "=" * 60)
        print("SOURCE:", result["source"])
        print("CHUNK ID:", result["id"])
        print("RRF SCORE:", result["rrf_score"])
        print("=" * 60)

        print(result["content"])

    conn.close()


