
import os
import json

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

from retrieval import split_documents, generate_embeddings
from ingestion import load_documents


load_dotenv()


def get_connection():

    conn = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    required_variables = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    for var in required_variables:
        if not os.getenv(var):
            raise ValueError(f"Environment variable {var} is not set.")

    register_vector(conn)

    return conn



def store_policy_chunks():

  
    documents = load_documents()

    chunks = split_documents(documents)

    vectors = generate_embeddings(chunks)

    conn = get_connection()

    try:

        with conn.cursor() as cur:

            # Aha hum policy_chunks table ko clear kar rahe hai before inserting new chunks
            cur.execute("DELETE FROM policy_chunks")

            for chunk, vector in zip(chunks, vectors):

                metadata = chunk.metadata

                cur.execute(
                    """
                    INSERT INTO policy_chunks
                    (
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
                        json.dumps(metadata.get("office")),
                        json.dumps(metadata.get("employee_type")),
                        metadata.get("page"),
                        vector
                    )
                )

        conn.commit()

        print(f"\nSuccessfully inserted {len(chunks)} policy chunks!")

    except Exception as e:

        conn.rollback()
        print("Database insertion error:", e)
        raise

    finally:
        conn.close()


if __name__ == "__main__":

    store_policy_chunks()




