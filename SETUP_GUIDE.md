# 🛠️ Hybrid Web2 + Web3 EMR Setup Guide

This guide explains how to set up and deploy the hybrid EMR system with Ethereum blockchain integration.

## 1. Prerequisites
- **Node.js & npm** (for React and Truffle)
- **Python 3.9+** (for Django)
- **Ganache** (Local Ethereum Blockchain)
- **MetaMask** (Browser Wallet Extension)
- **PostgreSQL** (Off-chain Database)

## 2. Blockchain Setup (Ganache & Truffle)
1. **Install Truffle globally**:
   ```bash
   npm install -g truffle
   ```
2. **Launch Ganache**:
   - Create a "New Workspace".
   - Set server port to `7545` (default).
3. **Deploy Smart Contract**:
   - Compile: `truffle compile`
   - Migrate: `truffle migrate --network development`
   - Copy the **Contract Address** and **ABI** (found in `build/contracts/MedicalRecordContract.json`).

## 3. MetaMask Configuration
1. **Add Custom RPC Network**:
   - Network Name: `Ganache`
   - RPC URL: `http://127.0.0.1:7545`
   - Chain ID: `1337`
2. **Import Account**:
   - Copy a private key from one of the Ganache accounts.
   - Import it into MetaMask.

## 4. Backend Setup (Django)
1. **Install Dependencies**:
   ```bash
   pip install django djangorestframework web3 psycopg2-binary
   ```
2. **Configure `settings.py`**:
   - Add `BLOCKCHAIN_NODE_URL = "http://127.0.0.1:7545"`
   - Add `CONTRACT_ADDRESS = "your_deployed_contract_address"`
   - Add `BLOCKCHAIN_ADMIN_ACCOUNT = "your_ganache_account_address"`
   - Add `BLOCKCHAIN_PRIVATE_KEY = "your_ganache_private_key"`
3. **Run Migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
4. **Start Server**:
   ```bash
   python manage.py runserver
   ```

## 5. Frontend Setup (React)
1. **Install Dependencies**:
   ```bash
   npm install ethers axios
   ```
2. **Environment Variables**:
   - Create `.env` file with `REACT_APP_CONTRACT_ADDRESS` and `REACT_APP_API_URL`.
3. **Start React App**:
   ```bash
   npm start
   ```

## 6. How it Works (Verification Flow)
1. **Doctor adds record**: React UI captures data → Django API.
2. **Hashing**: Django generates SHA-256 hash → Saves to PostgreSQL.
3. **Blockchain Anchor**: Django sends hash to `MedicalRecordContract.sol` via `web3.py`.
4. **Verification**: React UI calls Django `verify` API → Django checks if DB hash matches the hash stored in the Ethereum contract.
