import React, { useEffect, useState } from 'react';
import styled from 'styled-components';
import MainTemplate from '../components/templates/MainTemplate';
import Header from '../components/molecules/Header';
import Button from '../components/atoms/Button';
import Card from '../components/atoms/Card';
import Typography from '../components/atoms/Typography';
import { useAuth } from '../context/AuthContext';
import { accountService, contractService } from '../services/api';
import { THEME, CONTRACTS } from '../constants';

// Dashboard layout
const DashboardLayout = styled.div`
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 1.5rem;
  margin-top: 1.5rem;
  
  @media (max-width: ${THEME.BREAKPOINTS.MD}) {
    grid-template-columns: 1fr;
  }
`;

// Main content area
const MainContent = styled.div`
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
`;

// Sidebar for account info
const Sidebar = styled.div`
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
`;

// Strategy section
const StrategySection = styled(Card)`
  padding: 1.5rem;
`;

// Control section with bot controls
const ControlSection = styled(Card)`
  padding: 1.5rem;
`;

// Performance metrics section
const PerformanceSection = styled(Card)`
  padding: 1.5rem;
`;

// Recent trades/orders section
const TradesSection = styled(Card)`
  padding: 1.5rem;
`;

// Account summary card
const AccountSummaryCard = styled(Card)`
  padding: 1.5rem;
`;

// Account selector at the top
const AccountSelector = styled.div`
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 1rem;
`;

// Select dropdown styling
const Select = styled.select`
  padding: 0.5rem 1rem;
  border-radius: 4px;
  border: 1px solid ${THEME.COLORS.BORDER};
  background-color: ${THEME.COLORS.INPUT_BG};
  color: ${THEME.COLORS.TEXT};
  font-size: 1rem;
  min-width: 200px;
  
  &:focus {
    outline: none;
    border-color: ${THEME.COLORS.PRIMARY};
    box-shadow: 0 0 0 2px ${THEME.COLORS.PRIMARY}30;
  }
  
  option {
    background-color: ${THEME.COLORS.DARK};
    color: ${THEME.COLORS.TEXT};
  }
`;

// Form input styling
const Input = styled.input`
  padding: 0.5rem 1rem;
  border-radius: 4px;
  border: 1px solid ${THEME.COLORS.BORDER};
  background-color: ${THEME.COLORS.INPUT_BG};
  color: ${THEME.COLORS.TEXT};
  font-size: 1rem;
  width: 100px;
  
  &:focus {
    outline: none;
    border-color: ${THEME.COLORS.PRIMARY};
    box-shadow: 0 0 0 2px ${THEME.COLORS.PRIMARY}30;
  }
`;

// Form field container
const FormField = styled.div`
  margin-bottom: 0.5rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  
  label {
    font-weight: 500;
    margin-right: 0.75rem;
    font-size: 0.9rem;
    color: ${THEME.COLORS.TEXT};
  }
`;

// Stats within the performance section
const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  margin-top: 1rem;
`;

// Individual stat item
const StatItem = styled.div`
  display: flex;
  flex-direction: column;
  padding: 0.75rem;
  background-color: ${THEME.COLORS.INPUT_BG};
  border-radius: 4px;
  border: 1px solid ${THEME.COLORS.BORDER};
`;

// Status indicator dot
const StatusDot = styled.div`
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background-color: ${props => props.active ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER};
  box-shadow: 0 0 5px ${props => props.active ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER};
`;

// Trade list styling
const TradeList = styled.div`
  margin-top: 1rem;
`;

// Individual trade item
const TradeItem = styled.div`
  padding: 0.75rem 0;
  border-bottom: 1px solid ${THEME.COLORS.BORDER};
  display: flex;
  justify-content: space-between;
  
  &:last-child {
    border-bottom: none;
  }
`;

// Strategy list styling
const StrategyList = styled.div`
  margin-top: 1rem;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  
  @media (max-width: ${THEME.BREAKPOINTS.SM}) {
    grid-template-columns: 1fr;
  }
`;

// Strategy card
const StrategyCard = styled.div`
  padding: 1rem;
  border: 1px solid ${THEME.COLORS.BORDER};
  border-radius: 4px;
  background-color: ${THEME.COLORS.INPUT_BG};
  cursor: pointer;
  transition: all 0.2s ease;
  
  ${props => props.selected && `
    border-color: ${THEME.COLORS.PRIMARY};
    background-color: ${THEME.COLORS.PRIMARY}20;
    box-shadow: 0 0 0 2px ${THEME.COLORS.PRIMARY}30;
  `}
  
  &:hover {
    border-color: ${THEME.COLORS.PRIMARY};
    background-color: ${THEME.COLORS.HOVER};
  }
`;

// Account info item
const AccountInfo = styled.div`
  display: flex;
  justify-content: space-between;
  padding: 0.5rem 0;
  border-bottom: 1px solid ${THEME.COLORS.BORDER};
  
  &:last-child {
    border-bottom: none;
  }
`;

// Parameter container
const ParameterContainer = styled.div`
  margin-top: 1rem; 
  padding: 0.75rem; 
  background-color: ${THEME.COLORS.INPUT_BG}; 
  border-radius: 4px;
  border: 1px solid ${THEME.COLORS.BORDER};
`;

// Error message container
const ErrorMessage = styled.div`
  padding: 0.5rem 0.75rem;
  margin: 0.5rem 0;
  background-color: ${THEME.COLORS.DANGER}15;
  border-left: 4px solid ${THEME.COLORS.DANGER};
  border-radius: 4px;
`;

const Dashboard = () => {
  const { user, logout } = useAuth();
  const [accounts, setAccounts] = useState([]);
  const [contracts, setContracts] = useState([]);
  const [selectedAccount, setSelectedAccount] = useState(null);
  const [selectedContract, setSelectedContract] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Debug selected account on every render
  console.log('Rendering dashboard with selectedAccount:', selectedAccount);
  
  // Bot-specific states
  const [selectedStrategy, setSelectedStrategy] = useState('scalping');
  const [isBotRunning, setIsBotRunning] = useState(false);
  
  // Trading state
  const [currentPosition, setCurrentPosition] = useState(null);  // Current open position
  const [tradingState, setTradingState] = useState({
    consecutiveLosses: 0,
    lastTradeTime: null,
    currentMarketPrice: 0,
    marketDirection: null,  // 'up', 'down', or null
    entryPrice: null,
    stopLossPrice: null,
    takeProfitPrice: null
  });
  
  // Simulated trading stats
  const [tradingStats, setTradingStats] = useState({
    totalTrades: 0,
    winRate: 0,
    profitLoss: 0,
    drawdown: 0
  });
  
  // Simulated recent trades
  const [recentTrades, setRecentTrades] = useState([]);
  
  // Trading strategy state
  const [strategyParams, setStrategyParams] = useState({
    scalping: {
      ticksToProfit: 3,         // Number of ticks for take profit
      ticksToLoss: 5,           // Number of ticks for stop loss
      tradeSize: 1,             // Number of contracts to trade
      consecutiveLossLimit: 3,  // Max consecutive losses before pausing
      timeBetweenTrades: 10,    // Seconds between trades
      trendStrengthThreshold: 0.6, // Threshold for trend strength (0.0-1.0)
      volatilityFactor: 0.5,    // How much volatility affects entry (0.0-1.0)
      enableTrailingStop: true, // Whether to use trailing stop
      partialProfitTicks: 2,    // Ticks for partial profit taking
      partialProfitSize: 0.5,   // Portion of position to exit at partial profit
      maxTradeTimeSeconds: 60,  // Maximum time to stay in a trade
      useBreakEvenStop: true,   // Move stop to break-even after partial profit
      entryConfirmation: 'momentum' // Entry confirmation method: 'momentum', 'volume', 'both'
    }
  });

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        // Fetch accounts
        const accountsResponse = await accountService.searchAccounts(true);
        if (accountsResponse.data.success) {
          const fetchedAccounts = accountsResponse.data.accounts || [];
          
          // Debug the accounts data structure
          console.log('Fetched accounts:', fetchedAccounts);
          
          // Ensure each account has an id property
          const validatedAccounts = fetchedAccounts.map(account => {
            // If the account doesn't have an id property but has another identifier,
            // add the id property
            if (!account.id && account._id) {
              return { ...account, id: account._id };
            }
            return account;
          });
          
          setAccounts(validatedAccounts);
          
          // Select the first account by default
          if (validatedAccounts.length > 0) {
            console.log('Setting default selected account:', validatedAccounts[0]);
            setSelectedAccount(validatedAccounts[0]);
          }
        } else {
          setError(accountsResponse.data.errorMessage || 'Failed to fetch accounts');
        }
        
        // Fetch contracts from API or use predefined contracts
        try {
          const contractsResponse = await contractService.getAvailableContracts(true);
          if (contractsResponse.data.success) {
            const fetchedContracts = contractsResponse.data.contracts || [];
            
            // Debug contracts data
            console.log('Fetched contracts from API:', fetchedContracts);
            
            // Check if required contracts are in the API response
            const mnqContract = fetchedContracts.find(c => c.id === CONTRACTS.MNQ_U25.id);
            
            if (fetchedContracts.length > 0) {
              // If MNQ_U25 exists in the API response, use all API contracts
              setContracts(fetchedContracts);
              
              // Select MNQ_U25 by default if available, otherwise select first contract
              setSelectedContract(mnqContract || fetchedContracts[0]);
            } else {
              // If API returned empty array, use our predefined contracts
              setupPresetContracts();
            }
          } else {
            // If API call was not successful, use our predefined contracts
            setupPresetContracts();
          }
        } catch (err) {
          console.warn('Contract service not available or failed:', err);
          setupPresetContracts();
        }
        
        // Helper function to set up predefined contracts from constants
        function setupPresetContracts() {
          // Use the contracts defined in constants
          const predefinedContracts = Object.values(CONTRACTS);
          console.log('Using predefined contracts:', predefinedContracts);
          
          setContracts(predefinedContracts);
          
          // Select MNQ_U25 as the default contract
          const mnqContract = predefinedContracts.find(c => c.id === CONTRACTS.MNQ_U25.id);
          setSelectedContract(mnqContract || predefinedContracts[0]);
        }
      } catch (err) {
        console.error('Error fetching data:', err);
        setError('Failed to load data. Please try again.');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);
  
  // Utility functions for the trading strategy
  const generateMarketPrice = (prevPrice, volatility = 0.5) => {
    // Start with a base price if none exists
    const basePrice = prevPrice || 17000;
    
    // Volatility factor affects the price movement range
    const maxMove = volatility * 4;
    
    // Random price movement with slight bias based on current market direction
    const direction = tradingState.marketDirection === 'up' ? 0.55 : 
                      tradingState.marketDirection === 'down' ? 0.45 : 0.5;
                      
    const moveDirection = Math.random() < direction ? 1 : -1;
    const moveAmount = Math.random() * maxMove;
    
    // Calculate new price
    let newPrice = basePrice + (moveDirection * moveAmount);
    
    // Round to 2 decimal places (tick size)
    return Math.round(newPrice * 4) / 4;
  };
  
  // Maintain market data history for analysis
  const [marketDataHistory, setMarketDataHistory] = useState([]);
  const [volumeProfile, setVolumeProfile] = useState({});
  
  // Add current price to the market data history
  const updateMarketDataHistory = (price) => {
    const timestamp = Date.now();
    const newDataPoint = { price, timestamp };
    
    setMarketDataHistory(prevData => {
      // Keep only the last 100 data points to avoid memory bloat
      const updatedData = [...prevData, newDataPoint].slice(-100);
      return updatedData;
    });
    
    // Update volume profile (simulated)
    setVolumeProfile(prevProfile => {
      const priceKey = Math.round(price / 0.25) * 0.25;
      const newProfile = { ...prevProfile };
      newProfile[priceKey] = (newProfile[priceKey] || 0) + (Math.random() * 10 + 5);
      return newProfile;
    });
  };
  
  // Calculate price momentum based on recent price changes
  const calculateMomentum = () => {
    if (marketDataHistory.length < 10) return 0;
    
    const recentPrices = marketDataHistory.slice(-10);
    let momentumScore = 0;
    
    // Calculate price changes and weight more recent changes higher
    for (let i = 1; i < recentPrices.length; i++) {
      const priceDiff = recentPrices[i].price - recentPrices[i-1].price;
      const weight = i / recentPrices.length; // More recent = higher weight
      momentumScore += priceDiff * weight;
    }
    
    // Normalize the momentum score
    return momentumScore * 5; // Scale the score for better readability
  };
  
  // Detect significant price levels from volume profile
  const detectPriceLevels = () => {
    if (Object.keys(volumeProfile).length < 5) return { support: null, resistance: null };
    
    // Convert volume profile to array and sort by volume
    const volumeArray = Object.entries(volumeProfile)
      .map(([price, volume]) => ({ price: parseFloat(price), volume }))
      .sort((a, b) => b.volume - a.volume);
    
    // Get top 3 volume levels as significant price levels
    const significantLevels = volumeArray.slice(0, 3).map(item => item.price);
    
    // Current price
    const currentPrice = tradingState.currentMarketPrice;
    
    // Find levels below and above current price
    const levelsBelow = significantLevels.filter(price => price < currentPrice).sort((a, b) => b - a);
    const levelsAbove = significantLevels.filter(price => price > currentPrice).sort((a, b) => a - b);
    
    return {
      support: levelsBelow[0] || null,
      resistance: levelsAbove[0] || null
    };
  };
  
  // Analyze market and determine whether to enter a trade
  const analyzeMarket = (currentPrice) => {
    // If there's already an open position, don't enter a new one
    if (currentPosition) return null;
    
    // Update market data history
    updateMarketDataHistory(currentPrice);
    
    // If we've reached consecutive loss limit, don't trade
    if (tradingState.consecutiveLosses >= strategyParams.scalping.consecutiveLossLimit) {
      console.log('Reached consecutive loss limit - not trading');
      return null;
    }
    
    // Check if enough time has passed since last trade
    const now = Date.now();
    if (tradingState.lastTradeTime && 
        (now - tradingState.lastTradeTime) < (strategyParams.scalping.timeBetweenTrades * 1000)) {
      return null;
    }
    
    // Calculate price momentum
    const momentum = calculateMomentum();
    
    // Detect support/resistance levels
    const { support, resistance } = detectPriceLevels();
    
    // Determine if we're near support or resistance
    const tickSize = selectedContract?.tickSize || 0.25;
    const nearSupport = support && Math.abs(currentPrice - support) < (3 * tickSize);
    const nearResistance = resistance && Math.abs(currentPrice - resistance) < (3 * tickSize);
    
    // Scalping strategy logic: 
    // 1. Trade in the direction of momentum
    // 2. Buy near support or sell near resistance
    // 3. Use market direction as confirmation
    
    let tradeDirection = null;
    
    // Only enter if momentum is significant
    if (Math.abs(momentum) < strategyParams.scalping.trendStrengthThreshold) {
      return null;
    }
    
    // Directional bias based on momentum, support/resistance, and market direction
    if (momentum > 0) {
      // Bullish momentum
      if (nearSupport || tradingState.marketDirection === 'up') {
        tradeDirection = 'BUY';
      }
    } else if (momentum < 0) {
      // Bearish momentum
      if (nearResistance || tradingState.marketDirection === 'down') {
        tradeDirection = 'SELL';
      }
    }
    
    // No valid setup found
    if (!tradeDirection) return null;
    
    // Calculate entry price (includes a small slippage)
    const slippage = (Math.random() * 0.25) * (tradeDirection === 'BUY' ? 1 : -1);
    const entryPrice = currentPrice + slippage;
    
    // Calculate stop loss and take profit levels based on ticks
    const stopLossDistance = strategyParams.scalping.ticksToLoss * tickSize;
    const takeProfitDistance = strategyParams.scalping.ticksToProfit * tickSize;
    
    const stopLossPrice = tradeDirection === 'BUY' ? 
      entryPrice - stopLossDistance : 
      entryPrice + stopLossDistance;
      
    const takeProfitPrice = tradeDirection === 'BUY' ? 
      entryPrice + takeProfitDistance : 
      entryPrice - takeProfitDistance;
    
    // Log the trade decision for debugging
    console.log('Trade signal generated:', {
      direction: tradeDirection,
      momentum,
      nearSupport,
      nearResistance,
      marketDirection: tradingState.marketDirection,
      price: entryPrice.toFixed(2),
      stop: stopLossPrice.toFixed(2),
      target: takeProfitPrice.toFixed(2)
    });
    
    // Return the trade decision
    return {
      direction: tradeDirection,
      size: strategyParams.scalping.tradeSize,
      entryPrice: entryPrice,
      stopLossPrice: stopLossPrice,
      takeProfitPrice: takeProfitPrice
    };
  };
  
  // Check if existing position should be exited
  const checkPositionExit = (currentPrice) => {
    if (!currentPosition) return null;
    
    // Get the relevant prices
    const { direction, entryPrice, stopLossPrice, takeProfitPrice, entryTime } = currentPosition;
    
    // Calculate time in position in seconds
    const timeInPosition = (Date.now() - entryTime) / 1000;
    
    // Check for take profit condition
    if (direction === 'BUY' && currentPrice >= takeProfitPrice) {
      return { exitReason: 'Take Profit', isWin: true };
    } 
    else if (direction === 'SELL' && currentPrice <= takeProfitPrice) {
      return { exitReason: 'Take Profit', isWin: true };
    }
    
    // Check for stop loss condition
    if (direction === 'BUY' && currentPrice <= stopLossPrice) {
      return { exitReason: 'Stop Loss', isWin: false };
    } 
    else if (direction === 'SELL' && currentPrice >= stopLossPrice) {
      return { exitReason: 'Stop Loss', isWin: false };
    }
    
    // Time-based exit - quick exit if we're in profit but momentum is weakening
    if (timeInPosition > 5) {
      // Check if we're in profit
      const inProfit = (direction === 'BUY' && currentPrice > entryPrice) || 
                      (direction === 'SELL' && currentPrice < entryPrice);
      
      // Calculate momentum
      const momentum = calculateMomentum();
      
      // If we're in profit but momentum is against us, exit
      if (inProfit && 
          ((direction === 'BUY' && momentum < 0) || 
           (direction === 'SELL' && momentum > 0))) {
        return { exitReason: 'Momentum Shift', isWin: true };
      }
      
      // Time-based exit if we've been in the trade too long (scalping should be quick)
      if (timeInPosition > 45) {
        const isWin = (direction === 'BUY' && currentPrice > entryPrice) || 
                     (direction === 'SELL' && currentPrice < entryPrice);
        return { exitReason: 'Time Exit', isWin };
      }
    }
    
    // Apply advanced trailing stop logic if enabled
    if (strategyParams.scalping.enableTrailingStop) {
      const tickSize = selectedContract?.tickSize || 0.25;
      
      // Initialize highest/lowest price tracking if not already done
      if (direction === 'BUY' && !currentPosition.highestPrice) {
        currentPosition.highestPrice = entryPrice;
      } 
      else if (direction === 'SELL' && !currentPosition.lowestPrice) {
        currentPosition.lowestPrice = entryPrice;
      }
      
      // Progressive trailing stop - tighten as profit increases
      if (direction === 'BUY') {
        // Update highest price reached
        if (currentPrice > currentPosition.highestPrice) {
          currentPosition.highestPrice = currentPrice;
          
          // Calculate profit in ticks
          const profitInTicks = (currentPrice - entryPrice) / tickSize;
          
          // Adjust trailing distance based on profit
          let trailDistanceInTicks;
          if (profitInTicks >= strategyParams.scalping.ticksToProfit) {
            // Tighter stop once take profit level is reached
            trailDistanceInTicks = Math.max(1, Math.floor(strategyParams.scalping.ticksToLoss / 3));
          } else if (profitInTicks >= Math.floor(strategyParams.scalping.ticksToProfit / 2)) {
            // Tighten stop at half way to take profit
            trailDistanceInTicks = Math.floor(strategyParams.scalping.ticksToLoss / 2);
          } else {
            // Regular stop distance
            trailDistanceInTicks = strategyParams.scalping.ticksToLoss;
          }
          
          const trailDistance = trailDistanceInTicks * tickSize;
          
          // Move stop loss up if the price has moved enough
          const newStopLoss = currentPrice - trailDistance;
          if (newStopLoss > currentPosition.stopLossPrice) {
            currentPosition.stopLossPrice = newStopLoss;
            console.log(`Trailing stop updated to: ${newStopLoss.toFixed(2)}`);
          }
        }
        
        // Breakeven stop logic - once we have some profit, move stop to entry
        const breakEvenThresholdTicks = Math.floor(strategyParams.scalping.ticksToProfit / 2);
        const breakEvenThreshold = entryPrice + (breakEvenThresholdTicks * tickSize);
        
        if (currentPrice >= breakEvenThreshold && stopLossPrice < entryPrice) {
          currentPosition.stopLossPrice = entryPrice;
          console.log('Stop moved to breakeven');
        }
      } 
      else if (direction === 'SELL') {
        // Update lowest price reached
        if (currentPrice < currentPosition.lowestPrice) {
          currentPosition.lowestPrice = currentPrice;
          
          // Calculate profit in ticks
          const profitInTicks = (entryPrice - currentPrice) / tickSize;
          
          // Adjust trailing distance based on profit
          let trailDistanceInTicks;
          if (profitInTicks >= strategyParams.scalping.ticksToProfit) {
            // Tighter stop once take profit level is reached
            trailDistanceInTicks = Math.max(1, Math.floor(strategyParams.scalping.ticksToLoss / 3));
          } else if (profitInTicks >= Math.floor(strategyParams.scalping.ticksToProfit / 2)) {
            // Tighten stop at half way to take profit
            trailDistanceInTicks = Math.floor(strategyParams.scalping.ticksToLoss / 2);
          } else {
            // Regular stop distance
            trailDistanceInTicks = strategyParams.scalping.ticksToLoss;
          }
          
          const trailDistance = trailDistanceInTicks * tickSize;
          
          // Move stop loss down if the price has moved enough
          const newStopLoss = currentPrice + trailDistance;
          if (newStopLoss < currentPosition.stopLossPrice) {
            currentPosition.stopLossPrice = newStopLoss;
            console.log(`Trailing stop updated to: ${newStopLoss.toFixed(2)}`);
          }
        }
        
        // Breakeven stop logic - once we have some profit, move stop to entry
        const breakEvenThresholdTicks = Math.floor(strategyParams.scalping.ticksToProfit / 2);
        const breakEvenThreshold = entryPrice - (breakEvenThresholdTicks * tickSize);
        
        if (currentPrice <= breakEvenThreshold && stopLossPrice > entryPrice) {
          currentPosition.stopLossPrice = entryPrice;
          console.log('Stop moved to breakeven');
        }
      }
      
      // Check if price hit updated stop loss
      if ((direction === 'BUY' && currentPrice <= currentPosition.stopLossPrice) ||
          (direction === 'SELL' && currentPrice >= currentPosition.stopLossPrice)) {
        // Determine if it's a win based on entry price
        const isWin = (direction === 'BUY' && currentPosition.stopLossPrice >= entryPrice) || 
                     (direction === 'SELL' && currentPosition.stopLossPrice <= entryPrice);
        return {
          exitReason: isWin ? 'Trailing Profit' : 'Trailing Stop',
          isWin
        };
      }
    }
    
    // No exit condition met
    return null;
  };
  
  // Calculate profit/loss from a trade
  const calculateTradePnL = (exitPrice, position) => {
    if (!position) return 0;
    
    const { direction, entryPrice, size, partialExits = [] } = position;
    const tickSize = selectedContract?.tickSize || 0.25;
    const tickValue = selectedContract?.tickValue || 0.50;
    
    // Calculate P&L from the main position close
    const priceDiff = direction === 'BUY' ? 
      exitPrice - entryPrice : 
      entryPrice - exitPrice;
    
    const ticks = priceDiff / tickSize;
    let pnl = ticks * tickValue * size;
    
    // Add P&L from any partial exits
    if (partialExits.length > 0) {
      partialExits.forEach(exit => {
        const exitPriceDiff = direction === 'BUY' ? 
          exit.price - entryPrice : 
          entryPrice - exit.price;
        
        const exitTicks = exitPriceDiff / tickSize;
        pnl += exitTicks * tickValue * exit.size;
      });
    }
    
    return Math.round(pnl);
  };
  
  // Handle partial profit exit
  const handlePartialExit = (currentPrice, position) => {
    if (!position || !strategyParams.scalping.partialProfitSize) return position;
    
    const { direction, entryPrice, size, partialExits = [] } = position;
    const tickSize = selectedContract?.tickSize || 0.25;
    
    // Calculate price level for partial profit
    const partialProfitTicks = strategyParams.scalping.partialProfitTicks;
    const partialProfitPrice = direction === 'BUY' ? 
      entryPrice + (partialProfitTicks * tickSize) : 
      entryPrice - (partialProfitTicks * tickSize);
    
    // Check if price has hit partial profit level
    const hitPartialTarget = direction === 'BUY' ? 
      currentPrice >= partialProfitPrice : 
      currentPrice <= partialProfitPrice;
    
    // If we hit partial profit target and haven't taken partial profit yet
    if (hitPartialTarget && partialExits.length === 0) {
      const partialSize = Math.round(size * strategyParams.scalping.partialProfitSize);
      
      // Ensure we're not closing more than the position size
      if (partialSize >= size) return position;
      if (partialSize <= 0) return position;
      
      // Create partial exit record
      const partialExit = {
        size: partialSize,
        price: currentPrice,
        time: Date.now()
      };
      
      // Log the partial exit
      console.log(`Taking partial profit: ${partialSize} at ${currentPrice.toFixed(2)}`);
      
      // Create updated position with partial exits and reduced size
      const updatedPosition = {
        ...position,
        size: size - partialSize,
        partialExits: [...partialExits, partialExit]
      };
      
      // If breakeven stop is enabled, move stop loss to entry price
      if (strategyParams.scalping.useBreakEvenStop) {
        updatedPosition.stopLossPrice = entryPrice;
        console.log('Moving stop loss to breakeven after partial exit');
      }
      
      return updatedPosition;
    }
    
    // No partial exit taken
    return position;
  };
  
  // Start the trading bot
  const handleStartBot = () => {
    if (!selectedAccount) {
      setError('Please select an account to start trading');
      return;
    }
    
    if (!selectedContract) {
      setError('Please select a contract to trade');
      return;
    }
    
    setIsBotRunning(true);
    setError(null);
    
    // Reset trading state
    setTradingState({
      consecutiveLosses: 0,
      lastTradeTime: null,
      currentMarketPrice: 17000 + (Math.random() * 100),  // Starting price
      marketDirection: Math.random() > 0.5 ? 'up' : 'down',
      entryPrice: null,
      stopLossPrice: null,
      takeProfitPrice: null
    });
    
    // Initialize price and volume data for simulation
    const historicalPrices = [];
    for (let i = 0; i < 20; i++) {
      historicalPrices.push(17000 + (Math.random() * 100 - 50));
    }
    
    // Initialize market data with some history
    setMarketDataHistory(
      historicalPrices.map((price, index) => ({
        price,
        timestamp: Date.now() - (20 - index) * 1000
      }))
    );
    
    // Start the trading loop
    const interval = setInterval(() => {
      // Update market price with more realistic movement patterns
      const prevPrice = tradingState.currentMarketPrice;
      const volatility = strategyParams.scalping.volatilityFactor;
      
      // Use previous market direction to create price momentum
      let directionBias;
      if (tradingState.marketDirection === 'up') {
        directionBias = 0.60; // 60% chance of continuing up
      } else if (tradingState.marketDirection === 'down') {
        directionBias = 0.40; // 40% chance of continuing up (60% down)
      } else {
        directionBias = 0.50; // Neutral
      }
      
      // Apply some mean reversion if price moves too far from starting point
      const startingPoint = 17000;
      const distanceFromStart = prevPrice - startingPoint;
      if (Math.abs(distanceFromStart) > 100) {
        // Adjust bias to pull back toward starting point
        directionBias += (distanceFromStart > 0) ? -0.15 : 0.15;
      }
      
      // Generate new price with directional bias
      const moveDirection = Math.random() < directionBias ? 1 : -1;
      const moveAmount = (Math.random() * volatility * 2) + 0.05; // Min movement of 0.05
      const newPrice = prevPrice + (moveDirection * moveAmount);
      
      // Round to tick size (0.25 for many futures)
      const tickSize = selectedContract?.tickSize || 0.25;
      const roundedPrice = Math.round(newPrice / tickSize) * tickSize;
      
      // Determine market direction based on price change and momentum
      let newDirection;
      if (marketDataHistory.length >= 5) {
        // Calculate short-term momentum over last 5 data points
        let sumChanges = 0;
        const recentData = marketDataHistory.slice(-5);
        for (let i = 1; i < recentData.length; i++) {
          sumChanges += recentData[i].price - recentData[i-1].price;
        }
        
        // Determine direction based on sum of recent changes
        if (sumChanges > tickSize) {
          newDirection = 'up';
        } else if (sumChanges < -tickSize) {
          newDirection = 'down';
        } else {
          newDirection = null; // Neutral
        }
      } else {
        // Simple direction based on last price change
        newDirection = roundedPrice > prevPrice ? 'up' : 
                      roundedPrice < prevPrice ? 'down' : 
                      tradingState.marketDirection;
      }
      
      // Update trading state with new price and direction
      setTradingState(prev => ({
        ...prev,
        currentMarketPrice: roundedPrice,
        marketDirection: newDirection
      }));
      
      // First check if we need to exit any existing position
      if (currentPosition) {
        // Check for partial profit taking opportunities
        const updatedPosition = handlePartialExit(roundedPrice, currentPosition);
        if (updatedPosition !== currentPosition) {
          // If the position was updated with a partial exit
          setCurrentPosition(updatedPosition);
        }
        
        const exitSignal = checkPositionExit(roundedPrice);
        
        if (exitSignal) {
          // Calculate PnL including any partial exits
          const pnl = calculateTradePnL(roundedPrice, currentPosition);
          const isWin = exitSignal.isWin;
          
          // Create details for partial exits if any
          let partialExitInfo = '';
          if (currentPosition.partialExits && currentPosition.partialExits.length > 0) {
            const partialCount = currentPosition.partialExits.length;
            const totalPartialSize = currentPosition.partialExits.reduce((sum, exit) => sum + exit.size, 0);
            partialExitInfo = ` (${partialCount} partial exit${partialCount > 1 ? 's' : ''}, ${totalPartialSize} contract${totalPartialSize > 1 ? 's' : ''})`;
          }
          
          // Create trade record
          const trade = {
            id: Date.now(),
            time: new Date().toLocaleTimeString(),
            contract: selectedContract?.name || 'MNQ',
            direction: currentPosition.direction,
            size: currentPosition.size + (currentPosition.partialExits?.reduce((sum, exit) => sum + exit.size, 0) || 0),
            entry: currentPosition.entryPrice.toFixed(2),
            exit: roundedPrice.toFixed(2),
            exitReason: exitSignal.exitReason + partialExitInfo,
            amount: pnl,
            isWin
          };
          
          // Add to recent trades
          setRecentTrades(prev => [trade, ...prev].slice(0, 10));
          
          // Update trading stats
          setTradingStats(prev => {
            const newTotal = prev.totalTrades + 1;
            const newWins = prev.totalTrades * (prev.winRate / 100) + (isWin ? 1 : 0);
            const newWinRate = Math.round((newWins / newTotal) * 100);
            const newPL = prev.profitLoss + pnl;
            // Calculate drawdown as minimum of current drawdown or new drawdown if PL drops
            const newDrawdown = Math.min(prev.drawdown, newPL < 0 ? newPL : 0);
            
            return {
              totalTrades: newTotal,
              winRate: newWinRate,
              profitLoss: newPL,
              drawdown: newDrawdown
            };
          });
          
          // Update trading state with cooldown period
          setTradingState(prev => ({
            ...prev,
            lastTradeTime: Date.now(),
            consecutiveLosses: isWin ? 0 : prev.consecutiveLosses + 1
          }));
          
          // Log the trade details
          console.log(`Position closed: ${exitSignal.exitReason}, P/L: $${pnl}, Win: ${isWin}`);
          
          // Close position
          setCurrentPosition(null);
        }
      }
      // If no position, check if we should enter a new one
      else {
        const tradeSignal = analyzeMarket(roundedPrice);
        
        if (tradeSignal) {
          // Enter new position
          const newPosition = {
            ...tradeSignal,
            entryTime: Date.now(),
            highestPrice: tradeSignal.direction === 'BUY' ? tradeSignal.entryPrice : undefined,
            lowestPrice: tradeSignal.direction === 'SELL' ? tradeSignal.entryPrice : undefined
          };
          
          setCurrentPosition(newPosition);
          
          // Log entry for debugging
          console.log('Entering new trade:', {
            direction: tradeSignal.direction,
            price: tradeSignal.entryPrice.toFixed(2),
            stop: tradeSignal.stopLossPrice.toFixed(2),
            target: tradeSignal.takeProfitPrice.toFixed(2),
            time: new Date().toLocaleTimeString()
          });
        }
      }
      
    }, 1000); // Run the strategy loop every second
    
    // Store the interval ID for cleanup
    window.botInterval = interval;
  };
  
  // Stop the trading bot
  const handleStopBot = () => {
    setIsBotRunning(false);
    if (window.botInterval) {
      clearInterval(window.botInterval);
    }
    
    // Close any open position at market
    if (currentPosition) {
      const exitPrice = tradingState.currentMarketPrice;
      const pnl = calculateTradePnL(exitPrice, currentPosition);
      
      // Create trade record for the closed position
      const trade = {
        id: Date.now(),
        time: new Date().toLocaleTimeString(),
        contract: selectedContract.name,
        direction: currentPosition.direction,
        size: currentPosition.size,
        entry: currentPosition.entryPrice.toFixed(2),
        exit: exitPrice.toFixed(2),
        exitReason: 'Bot Stopped',
        amount: pnl,
        isWin: pnl > 0
      };
      
      // Add to recent trades
      setRecentTrades(prev => [trade, ...prev].slice(0, 10));
      
      // Update stats
      setTradingStats(prev => {
        const newTotal = prev.totalTrades + 1;
        const newWins = prev.totalTrades * (prev.winRate / 100) + (pnl > 0 ? 1 : 0);
        const newWinRate = Math.round((newWins / newTotal) * 100);
        const newPL = prev.profitLoss + pnl;
        const newDrawdown = Math.min(prev.drawdown, newPL < 0 ? newPL : 0);
        
        return {
          totalTrades: newTotal,
          winRate: newWinRate,
          profitLoss: newPL,
          drawdown: newDrawdown
        };
      });
      
      // Clear position
      setCurrentPosition(null);
    }
  };

  const handleLogout = () => {
    logout();
  };
  
  // Handle account selection change
  const handleAccountChange = (e) => {
    const selectedId = e.target.value;
    
    console.log('Account selection changed. Selected ID:', selectedId);
    
    // If empty selection, set to null
    if (!selectedId) {
      setSelectedAccount(null);
      console.log('Account cleared - setting to null');
      return;
    }
    
    // Find the complete account object by ID
    // Use string comparison to ensure numeric IDs are properly matched
    const account = accounts.find(acc => String(acc.id) === String(selectedId));
    
    if (!account) {
      console.error('Could not find account with ID:', selectedId);
      console.log('Available accounts:', accounts);
      return;
    }
    
    // Update the selected account with the full account object
    console.log('Setting selected account to:', account);
    setSelectedAccount(account);
  };
  
  // Handle contract selection change
  const handleContractChange = (e) => {
    const selectedId = e.target.value;
    
    // If empty selection, set to null
    if (!selectedId) {
      setSelectedContract(null);
      console.log('Contract changed: No contract selected');
      return;
    }
    
    // Find the complete contract object by ID
    // Use string comparison to ensure numeric IDs are properly matched
    const contract = contracts.find(c => String(c.id) === String(selectedId));
    
    if (!contract) {
      console.error('Could not find contract with ID:', selectedId);
      console.log('Available contracts:', contracts);
      return;
    }
    
    // Update the selected contract with the full contract object
    console.log('Setting selected contract to:', contract);
    setSelectedContract(contract);
  };
  
  // Handle strategy selection
  const handleStrategySelect = (strategy) => {
    setSelectedStrategy(strategy);
  };
  
  // Handle parameter change
  const handleParamChange = (strategy, param, value) => {
    setStrategyParams(prev => ({
      ...prev,
      [strategy]: {
        ...prev[strategy],
        [param]: Number(value)
      }
    }));
  };

  const renderHeader = () => (
    <Header title="Topstep Trading Bot">
      <Typography variant="body1">
        Welcome, {user?.userName}
      </Typography>
      <Button variant="secondary" onClick={handleLogout}>
        Logout
      </Button>
    </Header>
  );
  
  // Handle checkbox parameter change
  const handleCheckboxParamChange = (strategy, param, checked) => {
    setStrategyParams(prev => ({
      ...prev,
      [strategy]: {
        ...prev[strategy],
        [param]: checked
      }
    }));
  };
  
  // Handle select parameter change
  const handleSelectParamChange = (strategy, param, value) => {
    setStrategyParams(prev => ({
      ...prev,
      [strategy]: {
        ...prev[strategy],
        [param]: value
      }
    }));
  };

  // Render strategy parameters for scalping
  const renderStrategyParams = () => {
    return (
      <div>
        <div style={{ 
          display: 'flex',
          justifyContent: 'space-between',
          marginBottom: '0.5rem'
        }}>
          <Typography variant="body2" fontWeight={600} color={THEME.COLORS.SECONDARY}>Price Targets</Typography>
          <Typography variant="body2" fontWeight={600} color={THEME.COLORS.SECONDARY}>Position Management</Typography>
        </div>
        
        {/* Two-column layout for parameters */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          {/* Left column - Price Targets */}
          <div style={{ display: 'grid', gridTemplateRows: 'repeat(auto-fill, minmax(30px, auto))', gap: '0.5rem' }}>
            <FormField>
              <label>Ticks to Profit:</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.ticksToProfit}
                onChange={(e) => handleParamChange('scalping', 'ticksToProfit', e.target.value)}
                min="1"
                max="10"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField>
              <label>Ticks to Loss:</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.ticksToLoss}
                onChange={(e) => handleParamChange('scalping', 'ticksToLoss', e.target.value)}
                min="2"
                max="15"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField>
              <label>Partial TP (ticks):</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.partialProfitTicks}
                onChange={(e) => handleParamChange('scalping', 'partialProfitTicks', e.target.value)}
                min="1"
                max="5"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField>
              <label>Partial Size (%):</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.partialProfitSize * 100}
                onChange={(e) => handleParamChange('scalping', 'partialProfitSize', e.target.value / 100)}
                min="10"
                max="90"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <label style={{ margin: 0 }}>Breakeven Stop:</label>
              <input 
                type="checkbox" 
                checked={strategyParams.scalping.useBreakEvenStop}
                onChange={(e) => handleCheckboxParamChange('scalping', 'useBreakEvenStop', e.target.checked)}
                disabled={isBotRunning}
                style={{ width: 'auto', marginLeft: '5px' }}
              />
            </FormField>
          </div>
          
          {/* Right column - Position Management */}
          <div style={{ display: 'grid', gridTemplateRows: 'repeat(auto-fill, minmax(30px, auto))', gap: '0.5rem' }}>
            <FormField>
              <label>Trade Size:</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.tradeSize}
                onChange={(e) => handleParamChange('scalping', 'tradeSize', e.target.value)}
                min="1"
                max="10"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField>
              <label>Loss Limit:</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.consecutiveLossLimit}
                onChange={(e) => handleParamChange('scalping', 'consecutiveLossLimit', e.target.value)}
                min="1"
                max="10"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField>
              <label>Max Time (sec):</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.maxTradeTimeSeconds}
                onChange={(e) => handleParamChange('scalping', 'maxTradeTimeSeconds', e.target.value)}
                min="10"
                max="300"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField>
              <label>Cooldown (sec):</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.timeBetweenTrades}
                onChange={(e) => handleParamChange('scalping', 'timeBetweenTrades', e.target.value)}
                min="1"
                max="60"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <label style={{ margin: 0 }}>Trailing Stop:</label>
              <input 
                type="checkbox" 
                checked={strategyParams.scalping.enableTrailingStop}
                onChange={(e) => handleCheckboxParamChange('scalping', 'enableTrailingStop', e.target.checked)}
                disabled={isBotRunning}
                style={{ width: 'auto', marginLeft: '5px' }}
              />
            </FormField>
          </div>
        </div>
        
        <div style={{ 
          marginTop: '0.75rem',
          padding: '0.5rem 0',
          borderTop: `1px solid ${THEME.COLORS.BORDER}`
        }}>
          <Typography variant="body2" fontWeight={600} color={THEME.COLORS.SECONDARY}>Entry Settings</Typography>
          
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(2, 1fr)', 
            gap: '0.75rem',
            marginTop: '0.5rem' 
          }}>
            <FormField>
              <label>Trend Threshold:</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.trendStrengthThreshold}
                onChange={(e) => handleParamChange('scalping', 'trendStrengthThreshold', e.target.value)}
                min="0.1"
                max="0.9"
                step="0.1"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField>
              <label>Volatility:</label>
              <Input 
                type="number" 
                value={strategyParams.scalping.volatilityFactor}
                onChange={(e) => handleParamChange('scalping', 'volatilityFactor', e.target.value)}
                min="0.1"
                max="1"
                step="0.1"
                disabled={isBotRunning}
                style={{ width: '60px' }}
              />
            </FormField>
            
            <FormField>
              <label>Entry Confirm:</label>
              <select
                value={strategyParams.scalping.entryConfirmation}
                onChange={(e) => handleSelectParamChange('scalping', 'entryConfirmation', e.target.value)}
                disabled={isBotRunning}
                style={{ 
                  width: '90px',
                  padding: '0.35rem',
                  borderRadius: '4px',
                  border: `1px solid ${THEME.COLORS.BORDER}`,
                  backgroundColor: THEME.COLORS.INPUT_BG,
                  color: THEME.COLORS.TEXT
                }}
              >
                <option value="momentum">Momentum</option>
                <option value="volume">Volume</option>
                <option value="both">Both</option>
              </select>
            </FormField>
          </div>
        </div>
      </div>
    );
  };

  return (
    <MainTemplate header={renderHeader()}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h3">Trading Bot</Typography>
        
        {/* Top-level controls */}
        {!loading && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div style={{ 
              display: 'flex', 
              alignItems: 'center', 
              height: '36px',
              padding: '0 0.75rem',
              backgroundColor: THEME.COLORS.CARD_BG,
              border: `1px solid ${THEME.COLORS.BORDER}`,
              borderRadius: THEME.BORDER_RADIUS.DEFAULT
            }}>
              <StatusDot active={isBotRunning} />
              <Typography 
                variant="body1" 
                style={{ 
                  marginLeft: '0.5rem',
                  fontWeight: 500,
                  color: isBotRunning ? THEME.COLORS.SUCCESS : THEME.COLORS.SECONDARY
                }}
              >
                {isBotRunning ? 'Running' : 'Stopped'}
              </Typography>
            </div>
            
            <div>
              {!isBotRunning ? (
                <Button 
                  variant="primary" 
                  onClick={handleStartBot}
                  disabled={!selectedAccount || !selectedContract}
                >
                  Start Bot
                </Button>
              ) : (
                <Button 
                  variant="danger" 
                  onClick={handleStopBot}
                >
                  Stop Bot
                </Button>
              )}
            </div>
          </div>
        )}
      </div>
      
      {error && (
        <ErrorMessage>
          <Typography color={THEME.COLORS.DANGER}>{error}</Typography>
        </ErrorMessage>
      )}
      
      {loading ? (
        <Typography margin="2rem 0">Loading data...</Typography>
      ) : (
        <DashboardLayout>
          <MainContent>
            {/* Integrated Configuration Panel */}
            <Card>
              <div style={{ padding: '1rem', display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                <div style={{ flex: '1', minWidth: '280px' }}>
                  <Typography variant="h5">Trading Settings</Typography>
                  
                  {/* Account and Contract selectors in a compact row */}
                  <div style={{ display: 'flex', gap: '1rem', marginTop: '0.75rem', flexWrap: 'wrap' }}>
                    <div style={{ flex: 1, minWidth: '130px' }}>
                      <Typography variant="body2" color={THEME.COLORS.SECONDARY} margin="0 0 0.25rem">Account</Typography>
                      <Select 
                        value={selectedAccount?.id || ''}
                        onChange={handleAccountChange}
                        disabled={isBotRunning}
                        style={{ width: '100%' }}
                      >
                        <option value="">Select Account</option>
                        {accounts.map((account, index) => {
                          // Ensure account has an id, if not use index as fallback
                          const accountId = account.id || `temp-${index}`;
                          const displayName = account.name || `Account ${index + 1}`;
                          const displayBalance = account.balance?.toLocaleString() || 0;
                          
                          console.log(`Rendering account option: id=${accountId}, name=${displayName}`);
                          
                          return (
                            <option key={accountId} value={accountId}>
                              {displayName} (${displayBalance})
                            </option>
                          );
                        })}
                      </Select>
                    </div>
                    <div style={{ flex: 1, minWidth: '180px' }}>
                      <Typography variant="body2" color={THEME.COLORS.SECONDARY} margin="0 0 0.25rem">Contract</Typography>
                      <Select 
                        value={selectedContract?.id || ''}
                        onChange={handleContractChange}
                        disabled={isBotRunning}
                        style={{ width: '100%' }}
                      >
                        <option value="">Select Contract</option>
                        {contracts.map((contract, index) => {
                          const contractId = contract.id || `contract-${index}`;
                          const displayName = contract.name || `Contract ${index + 1}`;
                          const displayDescription = contract.description ? ` - ${contract.description.split(' ')[0]}` : '';
                          
                          return (
                            <option key={contractId} value={contractId}>
                              {displayName}{displayDescription}
                            </option>
                          );
                        })}
                      </Select>
                    </div>
                  </div>
                  
                  {/* Strategy selector */}
                  <Typography variant="body2" color={THEME.COLORS.SECONDARY} margin="1rem 0 0.25rem">Strategy</Typography>
                  <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                    <Button 
                      variant="primary"
                      size="small"
                      disabled={true}
                    >
                      Scalping
                    </Button>
                    <div style={{ 
                      display: 'inline-flex',
                      alignItems: 'center',
                      height: '28px',
                      padding: '0 8px',
                      backgroundColor: THEME.COLORS.INFO + '20',
                      borderRadius: '4px',
                      fontSize: '0.75rem',
                      color: THEME.COLORS.INFO
                    }}>
                      High-Frequency
                    </div>
                  </div>
                </div>
                
                {/* Strategy parameters */}
                <div style={{ flex: '1', minWidth: '280px' }}>
                  <Typography variant="h5">Parameters</Typography>
                  <div style={{ marginTop: '0.75rem' }}>
                    {renderStrategyParams()}
                  </div>
                </div>
              </div>
            </Card>
            
            {/* Performance metrics and trades in a unified card */}
            <Card>
              <div style={{ padding: '1rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="h5">Performance</Typography>
                  <Typography variant="body2" fontWeight={500}>
                    Balance: ${selectedAccount?.balance?.toLocaleString() || 0}
                  </Typography>
                </div>
                
                {/* Stats in a single row */}
                <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.75rem', flexWrap: 'wrap' }}>
                  <StatItem style={{ flex: '1', minWidth: '100px' }}>
                    <Typography variant="body2" color={THEME.COLORS.SECONDARY}>
                      Trades
                    </Typography>
                    <Typography variant="h5" margin="0.1rem 0 0">
                      {tradingStats.totalTrades}
                    </Typography>
                  </StatItem>
                  
                  <StatItem style={{ flex: '1', minWidth: '100px' }}>
                    <Typography variant="body2" color={THEME.COLORS.SECONDARY}>
                      Win Rate
                    </Typography>
                    <Typography variant="h5" margin="0.1rem 0 0">
                      {tradingStats.winRate}%
                    </Typography>
                  </StatItem>
                  
                  <StatItem style={{ flex: '1', minWidth: '100px' }}>
                    <Typography variant="body2" color={THEME.COLORS.SECONDARY}>
                      P&L
                    </Typography>
                    <Typography 
                      variant="h5" 
                      margin="0.1rem 0 0"
                      color={tradingStats.profitLoss >= 0 ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER}
                    >
                      ${tradingStats.profitLoss.toLocaleString()}
                    </Typography>
                  </StatItem>
                  
                  <StatItem style={{ flex: '1', minWidth: '100px' }}>
                    <Typography variant="body2" color={THEME.COLORS.SECONDARY}>
                      Drawdown
                    </Typography>
                    <Typography 
                      variant="h5" 
                      margin="0.1rem 0 0"
                      color={THEME.COLORS.DANGER}
                    >
                      ${Math.abs(tradingStats.drawdown).toLocaleString()}
                    </Typography>
                  </StatItem>
                </div>
                
                {/* Recent trades */}
                <Typography variant="h5" margin="1rem 0 0.5rem">Recent Trades</Typography>
                <div style={{ maxHeight: '200px', overflowY: 'auto' }}>
                  <TradeList>
                    {recentTrades.length > 0 ? (
                      recentTrades.map((trade) => (
                        <TradeItem key={trade.id}>
                          <div>
                            <Typography variant="body2" color={THEME.COLORS.SECONDARY}>
                              {trade.time}
                            </Typography>
                            <Typography variant="body1">
                              {trade.direction} {trade.contract}
                            </Typography>
                          </div>
                          <Typography 
                            variant="body1" 
                            fontWeight={500}
                            color={trade.isWin ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER}
                          >
                            {trade.amount > 0 ? '+' : ''}${Math.abs(trade.amount).toLocaleString()}
                          </Typography>
                        </TradeItem>
                      ))
                    ) : (
                      <Typography variant="body2" color={THEME.COLORS.SECONDARY}>
                        No trades yet. Start the bot to begin trading.
                      </Typography>
                    )}
                  </TradeList>
                </div>
              </div>
            </Card>
          </MainContent>
          
          <Sidebar>
            {/* Account Summary with collapsed info - always shown */}
            <AccountSummaryCard>
              {!selectedAccount ? (
                <div style={{ padding: '1rem', textAlign: 'center' }}>
                  <Typography variant="body1">No account selected</Typography>
                  <Typography variant="body2" color={THEME.COLORS.SECONDARY} margin="0.5rem 0 0">
                    Please select an account from the dropdown above
                  </Typography>
                </div>
              ) : (
                <>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Typography variant="h5">{selectedAccount?.name}</Typography>
                    <div style={{ 
                      padding: '0.25rem 0.5rem', 
                      borderRadius: '4px', 
                      backgroundColor: selectedAccount?.canTrade ? `${THEME.COLORS.SUCCESS}20` : `${THEME.COLORS.SECONDARY}20`,
                      color: selectedAccount?.canTrade ? THEME.COLORS.SUCCESS : THEME.COLORS.SECONDARY,
                      fontSize: '0.8rem',
                      fontWeight: 600
                    }}>
                      {selectedAccount?.canTrade ? 'Active' : 'Inactive'}
                    </div>
                  </div>
                  
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.5rem', marginTop: '0.75rem' }}>
                    <div>
                      <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Balance</Typography>
                      <Typography variant="body1" fontWeight={500}>
                        ${selectedAccount?.balance?.toLocaleString() || 0}
                      </Typography>
                    </div>
                    <div>
                      <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Daily P&L</Typography>
                      <Typography 
                        variant="body1" 
                        fontWeight={500}
                        color={(selectedAccount?.dailyPnl || 0) >= 0 ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER}
                      >
                        ${selectedAccount?.dailyPnl?.toLocaleString() || 0}
                      </Typography>
                    </div>
                    <div>
                      <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Overall P&L</Typography>
                      <Typography 
                        variant="body1" 
                        fontWeight={500}
                        color={(selectedAccount?.overallPnl || 0) >= 0 ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER}
                      >
                        ${selectedAccount?.overallPnl?.toLocaleString() || 0}
                      </Typography>
                    </div>
                    <div>
                      <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Loss Limit</Typography>
                      <Typography variant="body1" fontWeight={500}>
                        ${selectedAccount?.dailyLossLimit?.toLocaleString() || 0}
                      </Typography>
                    </div>
                  </div>
                </>
              )}
            </AccountSummaryCard>
            
            {/* Strategy Info and Market Data */}
            <Card>
              <div style={{ padding: '1rem' }}>
                <Typography variant="h5">Scalping Strategy</Typography>
                
                <div style={{ marginTop: '0.75rem' }}>
                  <Typography variant="body1" fontWeight={500}>High-Frequency Scalping</Typography>
                  <Typography variant="body2" margin="0.25rem 0 0.5rem">
                    Fast-paced trades with tight stops and quick profit targets, leveraging small price movements.
                  </Typography>
                </div>
                
                {/* Current Market Data */}
                <Typography variant="h5" margin="1rem 0 0.5rem">Market Data</Typography>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.5rem' }}>
                  <div>
                    <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Current Price</Typography>
                    <Typography variant="body1" fontWeight={500}>
                      ${tradingState.currentMarketPrice.toFixed(2)}
                    </Typography>
                  </div>
                  <div>
                    <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Market Direction</Typography>
                    <Typography 
                      variant="body1" 
                      fontWeight={500}
                      color={tradingState.marketDirection === 'up' ? THEME.COLORS.SUCCESS : 
                             tradingState.marketDirection === 'down' ? THEME.COLORS.DANGER : 
                             THEME.COLORS.TEXT}
                    >
                      {tradingState.marketDirection === 'up' ? '↑ Bullish' : 
                       tradingState.marketDirection === 'down' ? '↓ Bearish' : 'Neutral'}
                    </Typography>
                  </div>
                </div>
                
                {/* Current Position Info */}
                <Typography variant="h5" margin="1rem 0 0.5rem">Position</Typography>
                {!currentPosition ? (
                  <div style={{ padding: '0.5rem', backgroundColor: THEME.COLORS.CARD_BG, borderRadius: '4px', border: `1px dashed ${THEME.COLORS.BORDER}` }}>
                    <Typography variant="body2" align="center" color={THEME.COLORS.SECONDARY}>
                      No active position
                    </Typography>
                  </div>
                ) : (
                  <div style={{ 
                    padding: '0.75rem',
                    backgroundColor: currentPosition.direction === 'BUY' ? `${THEME.COLORS.SUCCESS}15` : `${THEME.COLORS.DANGER}15`,
                    borderRadius: '4px',
                    border: `1px solid ${currentPosition.direction === 'BUY' ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER}20`
                  }}>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.5rem' }}>
                      <div>
                        <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Direction</Typography>
                        <Typography 
                          variant="body1" 
                          fontWeight={600}
                          color={currentPosition.direction === 'BUY' ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER}
                        >
                          {currentPosition.direction} {currentPosition.size}
                          {currentPosition.partialExits && currentPosition.partialExits.length > 0 && (
                            <span style={{ 
                              fontSize: '0.75rem', 
                              marginLeft: '4px', 
                              opacity: 0.8 
                            }}>
                              (partial exit: {currentPosition.partialExits.reduce((sum, exit) => sum + exit.size, 0)})
                            </span>
                          )}
                        </Typography>
                      </div>
                      <div>
                        <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Entry Price</Typography>
                        <Typography variant="body1" fontWeight={500}>
                          ${currentPosition.entryPrice.toFixed(2)}
                        </Typography>
                      </div>
                      <div>
                        <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Stop Loss</Typography>
                        <Typography 
                          variant="body1" 
                          fontWeight={500} 
                          color={THEME.COLORS.DANGER}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '4px'
                          }}
                        >
                          ${currentPosition.stopLossPrice.toFixed(2)}
                          {currentPosition.stopLossPrice === currentPosition.entryPrice && (
                            <span style={{ 
                              fontSize: '0.75rem', 
                              color: THEME.COLORS.WARNING,
                              backgroundColor: `${THEME.COLORS.WARNING}25`,
                              padding: '0 4px',
                              borderRadius: '2px'
                            }}>
                              BE
                            </span>
                          )}
                        </Typography>
                      </div>
                      <div>
                        <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Take Profit</Typography>
                        <Typography variant="body1" fontWeight={500} color={THEME.COLORS.SUCCESS}>
                          ${currentPosition.takeProfitPrice.toFixed(2)}
                        </Typography>
                      </div>
                      <div>
                        <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Current P/L</Typography>
                        {(() => {
                          const pnl = calculateTradePnL(tradingState.currentMarketPrice, currentPosition);
                          return (
                            <Typography 
                              variant="body1" 
                              fontWeight={600}
                              color={pnl > 0 ? THEME.COLORS.SUCCESS : pnl < 0 ? THEME.COLORS.DANGER : THEME.COLORS.TEXT}
                            >
                              ${pnl}
                            </Typography>
                          );
                        })()}
                      </div>
                      <div>
                        <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Time in Trade</Typography>
                        {(() => {
                          const timeInMs = Date.now() - currentPosition.entryTime;
                          const seconds = Math.floor(timeInMs / 1000);
                          const maxTime = strategyParams.scalping.maxTradeTimeSeconds;
                          
                          return (
                            <Typography 
                              variant="body1" 
                              fontWeight={500}
                              color={seconds > maxTime * 0.8 ? THEME.COLORS.WARNING : THEME.COLORS.TEXT}
                            >
                              {seconds} secs
                              {seconds > maxTime * 0.8 && (
                                <span style={{ 
                                  fontSize: '0.75rem', 
                                  marginLeft: '4px',
                                  color: THEME.COLORS.WARNING
                                }}>
                                  (max: {maxTime})
                                </span>
                              )}
                            </Typography>
                          );
                        })()}
                      </div>
                    </div>
                    
                    {currentPosition.partialExits && currentPosition.partialExits.length > 0 && (
                      <div style={{
                        marginTop: '0.5rem',
                        padding: '0.5rem 0 0',
                        borderTop: `1px dashed ${currentPosition.direction === 'BUY' ? THEME.COLORS.SUCCESS : THEME.COLORS.DANGER}30`
                      }}>
                        <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Partial Exits</Typography>
                        <div style={{ display: 'flex', gap: '1rem', marginTop: '0.25rem' }}>
                          {currentPosition.partialExits.map((exit, index) => (
                            <div key={index} style={{ fontSize: '0.8rem' }}>
                              <span style={{ fontWeight: 500 }}>{exit.size} @ ${exit.price.toFixed(2)}</span>
                              <span style={{ opacity: 0.7, marginLeft: '4px' }}>
                                ({Math.floor((Date.now() - exit.time) / 1000)}s ago)
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
                
                {/* Risk Management */}
                <Typography variant="h5" margin="1rem 0 0.5rem">Risk Status</Typography>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.5rem' }}>
                  <div>
                    <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Consecutive Losses</Typography>
                    <Typography 
                      variant="body1" 
                      fontWeight={500}
                      color={tradingState.consecutiveLosses > 0 ? THEME.COLORS.WARNING : THEME.COLORS.TEXT}
                    >
                      {tradingState.consecutiveLosses} / {strategyParams.scalping.consecutiveLossLimit}
                    </Typography>
                  </div>
                  <div>
                    <Typography variant="body2" color={THEME.COLORS.SECONDARY}>Risk Per Trade</Typography>
                    <Typography variant="body1" fontWeight={500}>
                      {selectedAccount?.balance ? 
                        `$${(strategyParams.scalping.ticksToLoss * (selectedContract?.tickValue || 0.50) * strategyParams.scalping.tradeSize).toFixed(2)}` : 
                        '$0'}
                    </Typography>
                  </div>
                </div>
              </div>
            </Card>
          </Sidebar>
        </DashboardLayout>
      )}
    </MainTemplate>
  );
};

export default Dashboard;
