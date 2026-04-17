// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract MedicalRecordContract {
    struct Record {
        string recordHash;
        uint256 timestamp;
        address doctorAddress;
        bool exists;
    }

    struct AccessLog {
        address accessor;
        uint256 timestamp;
        string action;
    }

    // Mapping from patientId to their record history
    mapping(string => Record[]) private patientRecords;
    
    // Mapping from patientId to access logs
    mapping(string => AccessLog[]) private accessLogs;

    // Access control: Authorized doctors
    mapping(address => bool) public authorizedDoctors;
    address public admin;

    event RecordAdded(string indexed patientId, string recordHash, address indexed doctor);
    event AccessLogged(string indexed patientId, address indexed accessor, string action);

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can perform this action");
        _;
    }

    modifier onlyDoctor() {
        require(authorizedDoctors[msg.sender], "Only authorized doctors can perform this action");
        _;
    }

    constructor() {
        admin = msg.sender;
        authorizedDoctors[msg.sender] = true; // Admin is also a doctor by default
    }

    function addDoctor(address _doctor) public onlyAdmin {
        authorizedDoctors[_doctor] = true;
    }

    function removeDoctor(address _doctor) public onlyAdmin {
        authorizedDoctors[_doctor] = false;
    }

    function addRecordHash(string memory _patientId, string memory _recordHash) public onlyDoctor {
        Record memory newRecord = Record({
            recordHash: _recordHash,
            timestamp: block.timestamp,
            doctorAddress: msg.sender,
            exists: true
        });

        patientRecords[_patientId].push(newRecord);
        
        logAccess(_patientId, "ADD_RECORD");
        
        emit RecordAdded(_patientId, _recordHash, msg.sender);
    }

    function verifyRecord(string memory _patientId, string memory _recordHash) public view returns (bool) {
        Record[] memory records = patientRecords[_patientId];
        for (uint i = 0; i < records.length; i++) {
            if (keccak256(abi.encodePacked(records[i].recordHash)) == keccak256(abi.encodePacked(_recordHash))) {
                return true;
            }
        }
        return false;
    }

    function logAccess(string memory _patientId, string memory _action) public {
        accessLogs[_patientId].push(AccessLog({
            accessor: msg.sender,
            timestamp: block.timestamp,
            action: _action
        }));
        
        emit AccessLogged(_patientId, msg.sender, _action);
    }

    function getRecordHistory(string memory _patientId) public view returns (Record[] memory) {
        return patientRecords[_patientId];
    }

    function getAccessLogs(string memory _patientId) public view returns (AccessLog[] memory) {
        return accessLogs[_patientId];
    }
}
