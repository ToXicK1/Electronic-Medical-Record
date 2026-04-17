from django.db import models
import uuid

class Patient(models.Model):
    patient_id = models.CharField(max_length=100, unique=True, default=uuid.uuid4)
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    # Other patient fields...

    def __str__(self):
        return self.name

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='records')
    doctor_id = models.CharField(max_length=100)
    diagnosis = models.TextField()
    medications = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    blockchain_txn_hash = models.CharField(max_length=255, blank=True, null=True)
    record_hash = models.CharField(max_length=64, blank=True, null=True)

    def __str__(self):
        return f"Record for {self.patient.name} - {self.timestamp}"
