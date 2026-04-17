from django.http import JsonResponse
from rest_framework.decorators import api_view
from .models import Patient, MedicalRecord
from .blockchain_service import BlockchainService
import json

blockchain_service = BlockchainService()

@api_view(['POST'])
def add_medical_record(request):
    """
    API to add a medical record.
    1. Saves full data to PostgreSQL.
    2. Generates hash.
    3. Pushes hash to Ethereum.
    """
    try:
        data = request.data
        patient_id = data.get('patient_id')
        doctor_id = data.get('doctor_id')
        
        patient = Patient.objects.get(patient_id=patient_id)
        
        # 1. Prepare record data for hashing
        record_content = {
            "diagnosis": data.get('diagnosis'),
            "medications": data.get('medications'),
            "patient_id": patient_id,
            "doctor_id": doctor_id
        }
        
        # 2. Generate Hash
        record_hash = blockchain_service.generate_record_hash(record_content)
        
        # 3. Save to PostgreSQL
        record = MedicalRecord.objects.create(
            patient=patient,
            doctor_id=doctor_id,
            diagnosis=data.get('diagnosis'),
            medications=data.get('medications'),
            record_hash=record_hash
        )
        
        # 4. Push to Blockchain
        txn_hash = blockchain_service.add_record_to_blockchain(patient_id, record_hash)
        
        # 5. Update record with transaction hash
        record.blockchain_txn_hash = txn_hash
        record.save()
        
        return JsonResponse({
            "status": "success", 
            "message": "Record saved and hashed on-chain",
            "blockchain_txn": txn_hash
        }, status=201)
        
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)

@api_view(['GET'])
def verify_medical_record(request, record_id):
    """
    API to verify record integrity.
    Compares hash in DB with hash on Blockchain.
    """
    try:
        record = MedicalRecord.objects.get(id=record_id)
        
        # Get hash from DB
        db_hash = record.record_hash
        
        # Check on-chain
        is_verified = blockchain_service.verify_record_on_blockchain(
            record.patient.patient_id, 
            db_hash
        )
        
        return JsonResponse({
            "record_id": record_id,
            "is_verified": is_verified,
            "db_hash": db_hash,
            "timestamp": record.timestamp
        })
        
    except MedicalRecord.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Record not found"}, status=404)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)
