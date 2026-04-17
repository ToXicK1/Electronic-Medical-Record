import React, { useState } from 'react';
import axios from 'axios';

const RecordVerification = ({ recordId }) => {
  const [verificationData, setVerificationData] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleVerify = async () => {
    setLoading(true);
    try {
      // Calls the Django backend verify-record API
      const response = await axios.get(`http://localhost:8000/api/verify-record/${recordId}/`);
      setVerificationData(response.data);
    } catch (error) {
      console.error("Verification failed", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="verification-container">
      <h3>Record Integrity Verification</h3>
      <button 
        onClick={handleVerify} 
        disabled={loading}
        className="verify-btn"
      >
        {loading ? "Verifying..." : "Verify with Blockchain"}
      </button>

      {verificationData && (
        <div className={`result-badge ${verificationData.is_verified ? 'verified' : 'tampered'}`}>
          {verificationData.is_verified ? (
            <span>Verified ✅ (Hash matches Blockchain)</span>
          ) : (
            <span>Tampered ❌ (Hash mismatch detected!)</span>
          )}
          <div className="hash-details">
            <small>DB Hash: {verificationData.db_hash}</small>
          </div>
        </div>
      )}
    </div>
  );
};

export default RecordVerification;
