
from datetime import datetime, timezone
from database.connection import db
from bson import ObjectId
from bson.errors import InvalidId
from gridfs import GridFSBucket
from io import BytesIO

scans_collection = db["scans"]
images_bucket = GridFSBucket(db)



def save_scan(
    crop,
    location,
    filename,
    image_size,
    image_data,
    content_type,
    latitude=None,
    longitude=None,
    weather=None
):
    # Store the actual image in MongoDB GridFS
    image_id = images_bucket.upload_from_stream(
        filename,
        BytesIO(image_data),
        metadata={
            "crop": crop,
            "location": location,
            "content_type": content_type
        }
    )

    try:
        scan_data = {
            "crop": crop,
            "location": location,
            "filename": filename,
            "image_size": image_size,
            "image_id": str(image_id),
            "content_type": content_type,
            "latitude": latitude,
            "longitude": longitude,
            "weather": weather,
            "created_at": datetime.now(timezone.utc),
        }

        result = scans_collection.insert_one(scan_data)

        return str(result.inserted_id)

    except Exception:
        images_bucket.delete(image_id)
        raise


def get_scan_history(limit=20):
    scans = scans_collection.find().sort(
        "created_at", -1
    ).limit(limit)

    history = []

    for scan in scans:
        history.append({
            "scan_id": str(scan["_id"]),
            "crop": scan["crop"],
            "location": scan["location"],
            "filename": scan["filename"],
            "image_size": scan["image_size"],
            "created_at": scan["created_at"].isoformat(),
            "diagnosis": scan.get("diagnosis"),
            "latitude": scan.get("latitude"),
            "longitude": scan.get("longitude"),
            "weather": scan.get("weather"),
            "question": scan.get("question"),
            "diagnosis_updated_at": (
                scan["diagnosis_updated_at"].isoformat()
                if scan.get("diagnosis_updated_at") else None)
        })

    return history


def get_scans_by_crop(crop, limit=20):
    scans = scans_collection.find({
        "crop": {"$regex": f"^{crop}$", "$options": "i"}
    }).sort("created_at", -1).limit(limit)

    history = []

    for scan in scans:
        history.append({
            "scan_id": str(scan["_id"]),
            "crop": scan["crop"],
            "location": scan["location"],
            "filename": scan["filename"],
            "image_size": scan["image_size"],
            "created_at": scan["created_at"].isoformat(),
            "diagnosis": scan.get("diagnosis"),
            "latitude": scan.get("latitude"),
            "longitude": scan.get("longitude"),
            "weather": scan.get("weather"),
            "question": scan.get("question"),
            "diagnosis_updated_at": (
                scan["diagnosis_updated_at"].isoformat()
                if scan.get("diagnosis_updated_at") else None
)})

    return history

def save_scan_diagnosis(scan_id, diagnosis, question):
    try:
        object_id = ObjectId(scan_id)
    except (InvalidId, TypeError):
        return False

    result = scans_collection.update_one(
        {"_id": object_id},
        {
            "$set": {
                "question": question,
                "diagnosis": diagnosis,
                "diagnosis_updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.matched_count > 0


def get_scan_by_id(scan_id):
    try:
        object_id = ObjectId(scan_id)
    except (InvalidId, TypeError):
        return None

    scan = scans_collection.find_one({"_id": object_id})

    if not scan:
        return None

    return {
        "scan_id": str(scan["_id"]),
        "crop": scan.get("crop"),
        "location": scan.get("location"),
        "filename": scan.get("filename"),
        "image_size": scan.get("image_size"),

        # Weather information
        "latitude": scan.get("latitude"),
        "longitude": scan.get("longitude"),
        "weather": scan.get("weather"),

        # Diagnosis information
        "question": scan.get("question"),
        "diagnosis": scan.get("diagnosis"),

        "created_at": (
            scan["created_at"].isoformat()
            if scan.get("created_at") else None
        ),

        "diagnosis_updated_at": (
            scan["diagnosis_updated_at"].isoformat()
            if scan.get("diagnosis_updated_at") else None
        )
    }

def get_scan_image(scan_id):
    try:
        object_id = ObjectId(scan_id)
    except (InvalidId, TypeError):
        return None

    scan = scans_collection.find_one({"_id": object_id})

    if not scan or not scan.get("image_id"):
        return None

    try:
        image_file = images_bucket.open_download_stream(
            ObjectId(scan["image_id"])
        )

        return {
            "data": image_file.read(),
            "filename": image_file.filename,
            "content_type": (
                image_file.metadata.get("content_type", "application/octet-stream")
                if image_file.metadata else "application/octet-stream"
            )
        }

    except Exception:
        return None

def update_scan_diagnosis(scan_id, question, diagnosis):
    try:
        object_id = ObjectId(scan_id)
    except (InvalidId, TypeError):
        return False

    result = scans_collection.update_one(
        {"_id": object_id},
        {
            "$set": {
                "question": question,
                "diagnosis": diagnosis,
                "diagnosed_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.matched_count > 0