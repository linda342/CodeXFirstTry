// Popup JavaScript for YouTube CTR Tracker
document.addEventListener('DOMContentLoaded', function() {
  console.log('Popup loaded');
  
  const app = new PopupApp();
  app.init();
});

class PopupApp {
  constructor() {
    this.elements = {
      statusIndicator: document.getElementById('statusIndicator'),
      statusText: document.getElementById('statusText'),
      extractBtn: document.getElementById('extractBtn'),
      refreshBtn: document.getElementById('refreshBtn'),
      dataContainer: document.getElementById('dataContainer'),
      historyContainer: document.getElementById('historyContainer'),
      clearHistoryBtn: document.getElementById('clearHistoryBtn'),
      exportBtn: document.getElementById('exportBtn')
    };
    
    this.isYouTubeStudio = false;
  }

  init() {
    this.setupEventListeners();
    this.checkCurrentTab();
    this.loadHistory();
    this.loadLatestData();
  }

  setupEventListeners() {
    // Extract button
    this.elements.extractBtn.addEventListener('click', () => {
      this.extractCTRData();
    });

    // Refresh button
    this.elements.refreshBtn.addEventListener('click', () => {
      this.refreshData();
    });

    // Clear history button
    this.elements.clearHistoryBtn.addEventListener('click', () => {
      this.clearHistory();
    });

    // Export button
    this.elements.exportBtn.addEventListener('click', () => {
      this.exportData();
    });

    // Listen for messages from content script
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
      if (message.type === 'CTR_DATA_EXTRACTED') {
        console.log('Received CTR data:', message.data);
        this.displayLatestData(message.data);
        this.loadHistory(); // Refresh history
      }
    });
  }

  async checkCurrentTab() {
    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      
      if (tab && tab.url) {
        this.isYouTubeStudio = tab.url.includes('studio.youtube.com');
        this.updateStatus();
      }
    } catch (error) {
      console.error('Error checking current tab:', error);
      this.updateStatus('error', 'Error checking current tab');
    }
  }

  updateStatus(type = 'default', message = '') {
    const statusDot = this.elements.statusIndicator.querySelector('.status-dot');
    
    // Reset classes
    statusDot.classList.remove('active', 'error');
    
    if (this.isYouTubeStudio) {
      statusDot.classList.add('active');
      this.elements.statusText.textContent = 'Ready - YouTube Studio detected';
      this.elements.extractBtn.disabled = false;
    } else {
      if (type === 'error') {
        statusDot.classList.add('error');
        this.elements.statusText.textContent = message || 'Error occurred';
      } else {
        this.elements.statusText.textContent = 'Please go to YouTube Studio first';
        this.elements.extractBtn.disabled = true;
      }
    }
  }

  async extractCTRData() {
    if (!this.isYouTubeStudio) {
      alert('Please navigate to YouTube Studio Analytics page first!');
      return;
    }

    try {
      // Update button state
      this.elements.extractBtn.textContent = '🔄 Extracting...';
      this.elements.extractBtn.disabled = true;

      // Get active tab
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      
      // Send message to content script
      const response = await chrome.tabs.sendMessage(tab.id, {
        type: 'EXTRACT_CTR_NOW'
      });

      console.log('Extract response:', response);

      // Wait a bit then check for new data
      setTimeout(() => {
        this.loadLatestData();
        this.elements.extractBtn.textContent = '🔍 Extract CTR Data';
        this.elements.extractBtn.disabled = false;
      }, 3000);

    } catch (error) {
      console.error('Error extracting CTR data:', error);
      alert('Error: Make sure you\'re on YouTube Studio Analytics page and refresh the page.');
      
      this.elements.extractBtn.textContent = '🔍 Extract CTR Data';
      this.elements.extractBtn.disabled = false;
    }
  }

  async refreshData() {
    this.elements.refreshBtn.textContent = '🔄';
    this.elements.refreshBtn.disabled = true;

    await this.checkCurrentTab();
    this.loadLatestData();
    this.loadHistory();

    setTimeout(() => {
      this.elements.refreshBtn.textContent = '🔄 Refresh';
      this.elements.refreshBtn.disabled = false;
    }, 1000);
  }

  loadLatestData() {
    chrome.storage.local.get(['lastExtracted'], (result) => {
      if (result.lastExtracted) {
        this.displayLatestData(result.lastExtracted);
      } else {
        this.displayNoData();
      }
    });
  }

  displayLatestData(data) {
    if (!data || !data.analytics) {
      this.displayNoData();
      return;
    }

    const analytics = data.analytics;
    const timestamp = new Date(data.timestamp).toLocaleString();

    // Check if we have any useful data
    if (!analytics.clickThroughRate && !analytics.impressions && !analytics.dateRange && 
        !analytics.videoUrl && (!analytics.trafficSources || analytics.trafficSources.length === 0)) {
      this.displayNoData();
      return;
    }

    let html = `<div class="data-item">`;
    html += `<div class="timestamp">✅ Extracted: ${timestamp}</div>`;

    // Display Video URL (if available)
    if (analytics.videoUrl) {
      html += `<div class="metric-row">`;
      html += `<span class="metric-label">🎥 Video:</span>`;
      html += `<a href="${analytics.videoUrl}" target="_blank" class="video-link">${analytics.videoUrl}</a>`;
      html += `</div>`;
    }

    // Display Impressions
    if (analytics.impressions) {
      html += `<div class="metric-row">`;
      html += `<span class="metric-label">📊 Impressions:</span>`;
      html += `<span class="metric-value">${analytics.impressions}</span>`;
      html += `</div>`;
    }

    // Display CTR (main metric)
    if (analytics.clickThroughRate) {
      html += `<div class="metric-row main-metric">`;
      html += `<span class="metric-label">🎯 Click-through rate:</span>`;
      html += `<span class="ctr-value">${analytics.clickThroughRate}</span>`;
      html += `</div>`;
    }

    // Display Date Range
    if (analytics.dateRange) {
      html += `<div class="metric-row">`;
      html += `<span class="metric-label">📅 Date range:</span>`;
      html += `<span class="metric-value">${analytics.dateRange}</span>`;
      html += `</div>`;
    }

    // Display Traffic Sources
    if (analytics.trafficSources && analytics.trafficSources.length > 0) {
      html += `<div class="traffic-sources-section">`;
      html += `<div class="traffic-sources-header">🚦 How viewers find this video:</div>`;
      
      analytics.trafficSources.forEach((source, index) => {
        const isTopSource = index === 0; // Highlight top source
        html += `<div class="traffic-source-item ${isTopSource ? 'top-source' : ''}">`;
        html += `<span class="source-name">${source.source}</span>`;
        html += `<span class="source-percentage">${source.percentage}</span>`;
        html += `</div>`;
      });
      
      html += `</div>`;
    }

    // Show what's missing (if any)
    const missing = [];
    if (!analytics.videoUrl) missing.push('Video URL');
    if (!analytics.impressions) missing.push('Impressions');
    if (!analytics.clickThroughRate) missing.push('CTR');
    if (!analytics.dateRange) missing.push('Date range');
    if (!analytics.trafficSources || analytics.trafficSources.length === 0) missing.push('Traffic sources');

    if (missing.length > 0) {
      html += `<div class="missing-data">`;
      html += `<small>⚠️ Could not find: ${missing.join(', ')}</small>`;
      html += `</div>`;
    }

    html += `</div>`;

    this.elements.dataContainer.innerHTML = html;
  }

  displayNoData() {
    this.elements.dataContainer.innerHTML = `
      <div class="no-data">
        <p>No data extracted yet</p>
        <p class="help-text">
          📝 Make sure you're on YouTube Studio Analytics page, then click "Extract CTR Data"
        </p>
      </div>
    `;
  }

  loadHistory() {
    chrome.storage.local.get(['ctrHistory'], (result) => {
      const history = result.ctrHistory || [];
      
      if (history.length === 0) {
        this.elements.historyContainer.innerHTML = '<p class="loading">No history yet</p>';
        return;
      }

      let html = '';
      history.slice(-10).reverse().forEach((item, index) => {
        const date = new Date(item.timestamp);
        const timeStr = date.toLocaleTimeString();
        const dateStr = date.toLocaleDateString();
        
        html += `
          <div class="history-item">
            <div class="time">${dateStr} ${timeStr}</div>
            <div>Extracted ${item.data.length} data points</div>
          </div>
        `;
      });

      this.elements.historyContainer.innerHTML = html;
    });
  }

  clearHistory() {
    if (confirm('Are you sure you want to clear all history?')) {
      chrome.storage.local.remove(['ctrHistory', 'lastExtracted'], () => {
        this.loadHistory();
        this.displayNoData();
        alert('History cleared!');
      });
    }
  }

  exportData() {
    chrome.storage.local.get(['ctrHistory'], (result) => {
      const history = result.ctrHistory || [];
      
      if (history.length === 0) {
        alert('No data to export');
        return;
      }

      const dataStr = JSON.stringify(history, null, 2);
      const dataBlob = new Blob([dataStr], { type: 'application/json' });
      
      const url = URL.createObjectURL(dataBlob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `youtube-ctr-data-${new Date().toISOString().split('T')[0]}.json`;
      a.click();
      
      URL.revokeObjectURL(url);
    });
  }
}