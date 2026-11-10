from fastapi import FastAPI

app = FastAPI(title="SmartAir")

@app.get("/")
def home():
    return {
        "message": "Welcome to SmartAir - Room Air Quality Monitoring System"
    }

@app.get("/health")
def health_check():
    return {
        "status": "SmartAir is running"
    }

@app.get("/api/readings")
def get_readings():
    return {
        "message": "This is where sensor readings will be displayed"
    }