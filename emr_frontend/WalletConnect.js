import React, { useState, useEffect } from 'react';
import { ethers } from 'ethers';

const WalletConnect = ({ onWalletConnected }) => {
  const [account, setAccount] = useState(null);
  const [isConnected, setIsConnected] = useState(false);

  const connectWallet = async () => {
    if (window.ethereum) {
      try {
        const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
        setAccount(accounts[0]);
        setIsConnected(true);
        onWalletConnected(accounts[0]);
      } catch (error) {
        console.error("Error connecting to MetaMask", error);
      }
    } else {
      alert("Please install MetaMask!");
    }
  };

  useEffect(() => {
    if (window.ethereum) {
      window.ethereum.on('accountsChanged', (accounts) => {
        if (accounts.length > 0) {
          setAccount(accounts[0]);
          setIsConnected(true);
        } else {
          setAccount(null);
          setIsConnected(false);
        }
      });
    }
  }, []);

  return (
    <div className="wallet-connect">
      {isConnected ? (
        <div className="connected-status">
          <span className="dot online"></span>
          Connected: {account.substring(0, 6)}...{account.substring(account.length - 4)}
        </div>
      ) : (
        <button onClick={connectWallet} className="btn-primary">
          Connect MetaMask Wallet
        </button>
      )}
    </div>
  );
};

export default WalletConnect;
