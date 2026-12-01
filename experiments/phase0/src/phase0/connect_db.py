import psycopg
from pgvector.psycopg import register_vector

def connect_to_db():
    conn = psycopg.connect(
        dbname="homekb",
        user="homekb",
        password="homekb",
        host="localhost",
        port="5432"
    )
    register_vector(conn) 
    return conn