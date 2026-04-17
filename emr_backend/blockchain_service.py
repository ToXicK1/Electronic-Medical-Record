import json
import hashlib
from web3 import Web3
from django.conf import settings

class BlockchainService:
    def __init__(self):
        # Connect to Ganache or Testnet
        self.w3 = Web3(Web3.HTTPProvider(settings.BLOCKCHAIN_NODE_URL))
        
        # Load Contract ABI and Address
        with open('blockchain/contract_abi.json', 'r') as f:
            self.contract_abi = json.load(f)
        
        self.contract_address = settings.CONTRACT_ADDRESS
        self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.contract_abi)
        
        # Admin/Doctor account for transactions (if automated)
        self.admin_account = settings.BLOCKCHAIN_ADMIN_ACCOUNT
        self.private_key = settings.BLOCKCHAIN_PRIVATE_KEY

    def generate_record_hash(self, record_data):
        """Generates a SHA-256 hash of the medical record data."""
        # Ensure data is sorted for consistent hashing
        record_string = json.dumps(record_data, sort_keys=True).encode()
        return hashlib.sha256(record_string).hexdigest()

    def add_record_to_blockchain(self, patient_id, record_hash):
        """Sends the record hash to the Ethereum blockchain."""
        nonce = self.w3.eth.get_transaction_count(self.admin_account)
        
        # Build transaction
        txn = self.contract.functions.addRecordHash(
            patient_id, 
            record_hash
        ).build_transaction({
            'chainId': 1337, # Ganache default
            'gas': 2000000,
            'gasPrice': self.w3.to_wei('50', 'gwei'),
            'nonce': nonce,
        })
        
        # Sign and send transaction
        signed_txn = self.w3.eth.account.sign_transaction(txn, private_key=self.private_key)
        txn_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        
        return self.w3.to_hex(txn_hash)

    def verify_record_on_blockchain(self, patient_id, record_hash):
        """Verifies if a hash exists for a given patient on-chain."""
        return self.contract.functions.verifyRecord(patient_id, record_hash).call()

    def get_history(self, patient_id):
        """Retrieves record history from blockchain."""
        return self.contract.functions.getRecordHistory(patient_id).call()
