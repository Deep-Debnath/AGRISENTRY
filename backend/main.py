
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from weather import get_coordinates, weather_risk

from rag.answer_generator import answer_question

from database.scan_service import (
    save_scan,
    get_scan_history,
    get_scans_by_crop,
    save_scan_diagnosis,
    get_scan_image,
    get_scan_by_id
)

# class QuestionRequest(BaseModel):
#     question: str
    
class ScanDiagnosisRequest(BaseModel):
    question: str
    language: str = "Bengali"

app = FastAPI(
    title="AGRISENTRY API",
    description="AI-powered agricultural assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8081",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "connected"}


# Crop image upload endpoint
# Crop image upload endpoint
@app.post("/api/scan")
async def scan_crop(
    image: UploadFile = File(...),
    crop: str = Form(...),
    location: str = Form(...)
):
    # 1. Validate image
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image")

    image_data = await image.read()

    if not image_data:
        raise HTTPException(status_code=400, detail="Uploaded image is empty")

    if len(image_data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image size must be under 5 MB")

    # 2. Get weather information
    latitude = None
    longitude = None
    weather_data = None

    try:
        latitude, longitude = get_coordinates(location)

        weather_data = weather_risk(latitude, longitude)

    except Exception as e:
        print(f"Weather data unavailable: {e}")

    # 3. Save scan + image + weather in MongoDB
    scan_id = save_scan(
        crop=crop,
        location=location,
        filename=image.filename or "crop_image",
        image_size=len(image_data),
        image_data=image_data,
        content_type=image.content_type,
        latitude=latitude,
        longitude=longitude,
        weather=weather_data
    )

    # 4. Return response
    return {
        "success": True,
        "message": "Image received and scan saved successfully",
        "scan_id": scan_id,
        "filename": image.filename,
        "crop": crop,
        "location": location,
        "latitude": latitude,
        "longitude": longitude,
        "weather": weather_data,
        "image_size": len(image_data)
    }
    
@app.get("/api/scans/{scan_id}/image")
def get_scan_image_endpoint(scan_id: str):

    image = get_scan_image(scan_id)

    if not image:
        raise HTTPException(
            status_code=404,
            detail="Image not found"
        )

    return Response(
        content=image["data"],
        media_type=image["content_type"],
        headers={
            "Content-Disposition": f'inline; filename="{image["filename"]}"'
        }
    )

@app.get("/api/scans")
def scan_history():
    history = get_scan_history()

    return {
        "success": True,
        "total": len(history),
        "scans": history
    }
    
@app.post("/api/scans/{scan_id}/diagnose")
def diagnose_scan(scan_id: str, data: ScanDiagnosisRequest):

    # 1. Find the scan record
    scan = get_scan_by_id(scan_id)

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    # 2. Retrieve the uploaded image from GridFS
    image = get_scan_image(scan_id)

    if not image:
        raise HTTPException(
            status_code=404,
            detail="Uploaded scan image not found"
        )

    # 3. Generate diagnosis in the selected language
    diagnosis = answer_question(
        question=data.question,
        crop=scan["crop"],
        location=scan["location"],
        image_data=image["data"],
        image_content_type=image["content_type"],
        weather=scan.get("weather"),
        language=data.language
    )

    # 4. Save diagnosis in MongoDB
    success = save_scan_diagnosis(
        scan_id=scan_id,
        diagnosis=diagnosis,
        question=data.question
    )

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Failed to save diagnosis"
        )

    return {
        "success": True,
        "scan_id": scan_id,
        "crop": scan["crop"],
        "location": scan["location"],
        "question": data.question,
        "language": data.language,
        "diagnosis": diagnosis,
    }
    
@app.get("/api/scans/crop/{crop}")
def crop_scan_history(crop: str):
    history = get_scans_by_crop(crop)

    return {
        "success": True,
        "crop": crop,
        "total": len(history),
        "scans": history
    }
    
@app.get("/api/scans/{scan_id}")
def get_scan_report(scan_id: str):

    scan = get_scan_by_id(scan_id)

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    return {
        "success": True,
        "scan": scan
    }
    
