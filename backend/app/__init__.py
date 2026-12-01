from fastapi import FastAPI

app = FastAPI(
    title="Project Dronacharya API",
    description="Proprietary Global Tuition-Free LMS, Country K-12, IKS & AI Tutoring API",
    version="1.0.0",
)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "platform": "Project Dronacharya",
        "tuition_free": True,
    }
