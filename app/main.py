from fastapi import FastAPI


app = FastAPI(
    title="PRISM",
    description="Prerequisite-aware Retrieval for Individualized Student Mastery",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "name": "PRISM",
        "full_name": "Prerequisite-aware Retrieval for Individualized Student Mastery",
        "status": "running",
    }