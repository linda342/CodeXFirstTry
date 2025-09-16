// Background script for YouTube CTR Tracker
console.log('YouTube CTR Tracker: Background script loaded');

class BackgroundService {
  constructor() {
    this.init();
  }

  init() {
    this.setupInstallHandler();
    this.setupMessageHandlers();
    this.setupTabHandlers();
  }

  setupInstallHandler() {
    chrome.runtime.onInstalled.addListener((details) => {
      console.log('Extension installed:', details);
      
      if (details.reason === 'install') {
        // First time install
        this.onFirstInstall();
      } else if (details.reason === 'update') {
        // Extension updated
        this.onUpdate(details.previousVersion);
      }
    });
  }

  onFirstInstall() {
    console.log('First time installation');
    
    // Initialize storage
    chrome.storage.local.set({
      ctrHistory: [],
      settings: {
        autoExtract: false,
        notifications: true,
        dataRetentionDays: 30
      },
      installDate: new Date().toISOString()
    });

    // Show welcome page (optional)
    // chrome.tabs.create({
    //   url: 'https://studio.youtube.com'
    // });
  }

  onUpdate(previousVersion) {
    console.log(`Updated from version ${previousVersion}`);
    
    // Handle version-specific updates if needed
    // Migration logic can go here
  }

  setupMessageHandlers() {
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
      console.log('Background received message:', message);

      switch (message.type) {
        case 'GET_EXTENSION_STATUS':
          this.getExtensionStatus(sendResponse);
          return true; // Will respond asynchronously

        case 'CLEAN_OLD_DATA':
          this.cleanOldData();
          sendResponse({ status: 'cleaned' });
          break;

        case 'GET_STATISTICS':
          this.getStatistics(sendResponse);
          return true;

        default:
          console.log('Unknown message type:', message.type);
      }
    });
  }

  setupTabHandlers() {
    // Monitor tab changes to detect YouTube Studio
    chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
      if (changeInfo.status === 'complete' && tab.url) {
        this.handleTabUpdate(tab);
      }
    });

    chrome.tabs.onActivated.addListener((activeInfo) => {
      chrome.tabs.get(activeInfo.tabId, (tab) => {
        if (tab.url) {
          this.handleTabActivated(tab);
        }
      });
    });
  }

  handleTabUpdate(tab) {
    if (tab.url.includes('studio.youtube.com')) {
      console.log('YouTube Studio tab detected:', tab.url);
      
      // Badge to show extension is active
      chrome.action.setBadgeText({
        text: '●',
        tabId: tab.id
      });
      
      chrome.action.setBadgeBackgroundColor({
        color: '#4CAF50',
        tabId: tab.id
      });
    } else {
      // Clear badge for non-YouTube Studio tabs
      chrome.action.setBadgeText({
        text: '',
        tabId: tab.id
      });
    }
  }

  handleTabActivated(tab) {
    // Update badge when switching tabs
    this.handleTabUpdate(tab);
  }

  getExtensionStatus(sendResponse) {
    chrome.storage.local.get(['ctrHistory', 'settings', 'installDate'], (result) => {
      const status = {
        isInstalled: true,
        version: chrome.runtime.getManifest().version,
        installDate: result.installDate,
        totalExtractions: result.ctrHistory ? result.ctrHistory.length : 0,
        settings: result.settings || {},
        lastExtraction: result.ctrHistory && result.ctrHistory.length > 0 
          ? result.ctrHistory[result.ctrHistory.length - 1].timestamp 
          : null
      };
      
      sendResponse(status);
    });
  }

  cleanOldData() {
    chrome.storage.local.get(['ctrHistory', 'settings'], (result) => {
      const history = result.ctrHistory || [];
      const settings = result.settings || {};
      const retentionDays = settings.dataRetentionDays || 30;
      
      const cutoffDate = new Date();
      cutoffDate.setDate(cutoffDate.getDate() - retentionDays);
      
      const filteredHistory = history.filter(item => {
        const itemDate = new Date(item.timestamp);
        return itemDate > cutoffDate;
      });

      if (filteredHistory.length !== history.length) {
        chrome.storage.local.set({ ctrHistory: filteredHistory });
        console.log(`Cleaned ${history.length - filteredHistory.length} old records`);
      }
    });
  }

  getStatistics(sendResponse) {
    chrome.storage.local.get(['ctrHistory'], (result) => {
      const history = result.ctrHistory || [];
      
      const stats = {
        totalExtractions: history.length,
        firstExtraction: history.length > 0 ? history[0].timestamp : null,
        lastExtraction: history.length > 0 ? history[history.length - 1].timestamp : null,
        extractionsThisWeek: this.countExtractionsInPeriod(history, 7),
        extractionsThisMonth: this.countExtractionsInPeriod(history, 30),
        averagePerDay: this.calculateAveragePerDay(history)
      };

      sendResponse(stats);
    });
  }

  countExtractionsInPeriod(history, days) {
    const cutoffDate = new Date();
    cutoffDate.setDate(cutoffDate.getDate() - days);
    
    return history.filter(item => {
      const itemDate = new Date(item.timestamp);
      return itemDate > cutoffDate;
    }).length;
  }

  calculateAveragePerDay(history) {
    if (history.length === 0) return 0;
    
    const firstDate = new Date(history[0].timestamp);
    const lastDate = new Date(history[history.length - 1].timestamp);
    const daysDiff = Math.max(1, Math.ceil((lastDate - firstDate) / (1000 * 60 * 60 * 24)));
    
    return (history.length / daysDiff).toFixed(2);
  }
}

// Initialize background service
const backgroundService = new BackgroundService();

// Cleanup old data daily
chrome.alarms.create('cleanupOldData', { 
  delayInMinutes: 60, // First cleanup after 1 hour
  periodInMinutes: 1440 // Then every 24 hours
});

chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === 'cleanupOldData') {
    backgroundService.cleanOldData();
  }
});