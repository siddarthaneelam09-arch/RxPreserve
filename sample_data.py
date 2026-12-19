
from datetime import date, timedelta


def get_demo_patients():
    """Return synthetic patient records for demonstration."""

    return [
        {
            "patient_id": "RX001",
            "name": "Arjun Kumar",
            "age": 25,
            "gender": "Male",
            "blood_group": "O+",
            "phone": "9000000001",
            "condition": "Vitamin D deficiency",
            "created_at": str(date.today())
        },
        {
            "patient_id": "RX002",
            "name": "Priya Sharma",
            "age": 32,
            "gender": "Female",
            "blood_group": "B+",
            "phone": "9000000002",
            "condition": "Iron deficiency",
            "created_at": str(date.today())
        },
        {
            "patient_id": "RX003",
            "name": "Rahul Verma",
            "age": 45,
            "gender": "Male",
            "blood_group": "A+",
            "phone": "9000000003",
            "condition": "Hypertension",
            "created_at": str(date.today())
        }
    ]


def get_demo_medications():
    """Return synthetic medication records."""

    return [
        {
            "patient_id": "RX001",
            "medicine": "Vitamin D3",
            "dosage": "1000 IU",
            "frequency": "Once daily",
            "duration": "30 days",
            "status": "Active"
        },
        {
            "patient_id": "RX002",
            "medicine": "Iron supplement",
            "dosage": "One tablet",
            "frequency": "Once daily",
            "duration": "30 days",
            "status": "Active"
        },
        {
            "patient_id": "RX003",
            "medicine": "Demo medication",
            "dosage": "As prescribed",
            "frequency": "As prescribed",
            "duration": "30 days",
            "status": "Active"
        }
    ]


def get_demo_timeline():
    """Return synthetic medical timeline events."""

    today = date.today()

    return [
        {
            "patient_id": "RX001",
            "event": "Initial consultation",
            "details": "Demo consultation record",
            "event_date": str(today - timedelta(days=10))
        },
        {
            "patient_id": "RX001",
            "event": "Medical report uploaded",
            "details": "Demo blood test report",
            "event_date": str(today - timedelta(days=5))
        },
        {
            "patient_id": "RX002",
            "event": "Medication started",
            "details": "Demo iron supplement entry",
            "event_date": str(today)
        }
    ]
