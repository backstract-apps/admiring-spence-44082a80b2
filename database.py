

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-00d00959bd8c4af3b491b2fe7da35ad4-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE2OTQ1NzQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVkNTQ1LWE1MDEtN2U5Ny1hZGZjLWVjZTFmY2RhNzgwYyJdfSwicnciOnsibnMiOlsiMDE5ZWQ1NDUtYTUwMS03ZTk3LWFkZmMtZWNlMWZjZGE3ODBjIl19fSwicmlkIjoiYjhlZTgwZmEtNjQzNS00YWIzLWE2MGMtODdhZTA2YmMxYWQxIn0.-RWsN6umBtAl7eaLzt7Qy95A72Ksvudqu99_PesWdrZsnlEusOWLo6FHEOjA_1X7Pl64Ntf6qqZl8OddWK1pDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

