// Optimized Content script - chỉ focus vào "How viewers find this video"
console.log('YouTube CTR Tracker: Optimized Content script loaded');

class OptimizedYouTubeCTRExtractor {
  constructor() {
    this.isExtractingData = false;
    this.init();
  }

  init() {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', () => this.startMonitoring());
    } else {
      this.startMonitoring();
    }
  }

  startMonitoring() {
    console.log('Starting focused YouTube Studio monitoring...');
    this.observeURLChanges();
    this.checkCurrentPage();
  }

  observeURLChanges() {
    let currentURL = location.href;
    
    new MutationObserver(() => {
      if (location.href !== currentURL) {
        currentURL = location.href;
        console.log('URL changed:', currentURL);
        setTimeout(() => this.checkCurrentPage(), 2000);
      }
    }).observe(document, { subtree: true, childList: true });
  }

  checkCurrentPage() {
    const url = window.location.href;
    
    if (url.includes('/analytics') || url.includes('/channel')) {
      console.log('Analytics page detected, extracting CTR data...');
      this.extractCTRData();
    }
  }

  extractCTRData() {
    if (this.isExtractingData) return;
    this.isExtractingData = true;

    setTimeout(() => {
      this.findCTRElements();
      this.isExtractingData = false;
    }, 3000);
  }

  findCTRElements() {
    console.log('🔍 Extracting focused CTR data...');
    
    const result = {
      timestamp: new Date().toISOString(),
      url: window.location.href,
      analytics: {
        impressions: this.extractImpressions(),
        clickThroughRate: this.extractCTRValue(),
        dateRange: this.extractDateRange(),
        videoUrl: this.extractVideoUrl(),
        trafficSources: this.extractTrafficSourcesFromSection()
      }
    };

    this.saveData(result);
    console.log('✅ Focused CTR data extracted:', result);
  }

  extractTrafficSourcesFromSection() {
    console.log('🚦 Finding traffic sources section...');
    
    // Debug: Log page text để kiểm tra
    const pageText = document.body.textContent;
    console.log('Page contains "How viewers find":', pageText.includes('How viewers find'));
    console.log('Page contains "Browse features":', pageText.includes('Browse features'));
    
    // Method 1: Tìm section có text "How viewers find this video"
    const allElements = document.querySelectorAll('*');
    let trafficSection = null;
    
    for (let element of allElements) {
      const text = element.textContent?.trim().toLowerCase() || '';
      if (text.includes('how viewers find this video') || text.includes('how viewers find')) {
        trafficSection = element;
        console.log('📍 Found traffic sources section via text');
        break;
      }
    }
    
    // Method 2: Tìm trực tiếp các traffic sources trong page
    if (!trafficSection) {
      console.log('⚡ Trying direct traffic sources search...');
      return this.extractTrafficSourcesDirectly();
    }
    
    // Tìm container chứa traffic sources data
    let container = trafficSection.parentElement;
    for (let i = 0; i < 8; i++) {
      if (!container) break;
      
      const sources = this.extractSourcesFromContainer(container);
      if (sources.length > 0) {
        console.log('📊 Found traffic sources in container:', sources);
        return sources;
      }
      
      container = container.parentElement;
    }
    
    // Method 3: Fallback - scan toàn bộ page
    console.log('🔍 Fallback: Scanning entire page...');
    return this.extractTrafficSourcesDirectly();
  }

  extractTrafficSourcesDirectly() {
    const sources = [];
    const allElements = document.querySelectorAll('*');
    
    // Tìm tất cả elements chứa traffic source names
    const trafficSourcePatterns = [
      { pattern: /browse features/i, name: 'Browse features' },
      { pattern: /suggested videos/i, name: 'Suggested videos' },
      { pattern: /other youtube features/i, name: 'Other YouTube features' },
      { pattern: /notifications/i, name: 'Notifications' },
      { pattern: /channel pages/i, name: 'Channel pages' },
      { pattern: /playlists/i, name: 'Playlists' },
      { pattern: /direct or unknown/i, name: 'Direct or unknown' },
      { pattern: /youtube search/i, name: 'YouTube search' },
      { pattern: /external/i, name: 'External' },
      { pattern: /others/i, name: 'Others' }
    ];
    
    for (let element of allElements) {
      const text = element.textContent?.trim() || '';
      
      // Skip quá dài hoặc quá ngắn
      if (text.length > 50 || text.length < 5) continue;
      
      for (let pattern of trafficSourcePatterns) {
        if (pattern.pattern.test(text)) {
          // Tìm percentage gần element này
          const percentage = this.findPercentageNear(element);
          if (percentage && !sources.find(s => s.source === pattern.name)) {
            sources.push({
              source: pattern.name,
              percentage: percentage
            });
            console.log(`✅ Direct found: ${pattern.name} = ${percentage}`);
            break;
          }
        }
      }
    }
    
    return this.sortTrafficSources(sources);
  }

  extractSourcesFromContainer(container) {
    const sources = [];
    const containerText = container.textContent || '';
    
    // Danh sách chính xác các traffic sources trong YouTube Studio
    const validSources = [
      { keywords: ['browse features'], name: 'Browse features' },
      { keywords: ['suggested videos'], name: 'Suggested videos' },
      { keywords: ['playlists'], name: 'Playlists' },
      { keywords: ['other youtube features'], name: 'Other YouTube features' },
      { keywords: ['direct or unknown'], name: 'Direct or unknown' },
      { keywords: ['youtube search'], name: 'YouTube search' },
      { keywords: ['channel pages'], name: 'Channel pages' },
      { keywords: ['notifications'], name: 'Notifications' },
      { keywords: ['external'], name: 'External' },
      { keywords: ['others'], name: 'Others' }
    ];
    
    const lowerText = containerText.toLowerCase();
    
    // Method 1: Tìm trong DOM elements có structured data
    const elements = container.querySelectorAll('*');
    elements.forEach(element => {
      const elementText = element.textContent?.trim() || '';
      const elementLower = elementText.toLowerCase();
      
      // Skip nếu element quá dài (container) hoặc quá ngắn
      if (elementText.length > 100 || elementText.length < 5) return;
      
      // Tìm source name và percentage trong cùng element hoặc siblings
      for (let source of validSources) {
        const hasKeywords = source.keywords.every(keyword => 
          elementLower.includes(keyword)
        );
        
        if (hasKeywords) {
          // Tìm percentage trong element này hoặc siblings
          const percentage = this.findPercentageNear(element);
          if (percentage && !sources.find(s => s.source === source.name)) {
            sources.push({
              source: source.name,
              percentage: percentage
            });
            console.log(`✅ Found: ${source.name} = ${percentage}`);
            break;
          }
        }
      }
    });
    
    // Method 2: Text-based search nếu DOM method không tìm được
    if (sources.length === 0) {
      for (let source of validSources) {
        const keyword = source.keywords[0];
        const keywordIndex = lowerText.indexOf(keyword);
        
        if (keywordIndex !== -1) {
          // Tìm percentage trong vùng gần keyword
          const searchArea = lowerText.substring(keywordIndex, keywordIndex + 150);
          const percentageMatch = searchArea.match(/(\d+\.?\d*)\s*%/);
          
          if (percentageMatch && !sources.find(s => s.source === source.name)) {
            sources.push({
              source: source.name,
              percentage: percentageMatch[1] + '%'
            });
            console.log(`✅ Text search: ${source.name} = ${percentageMatch[1]}%`);
          }
        }
      }
    }
    
    return this.sortTrafficSources(sources);
  }

  findPercentageNear(element) {
    // Tìm percentage trong element hiện tại
    const elementText = element.textContent?.trim() || '';
    let percentageMatch = elementText.match(/(\d+\.?\d*)\s*%/);
    if (percentageMatch) {
      return percentageMatch[1] + '%';
    }
    
    // Tìm trong next sibling
    let sibling = element.nextElementSibling;
    if (sibling) {
      const siblingText = sibling.textContent?.trim() || '';
      percentageMatch = siblingText.match(/(\d+\.?\d*)\s*%/);
      if (percentageMatch && siblingText.length < 20) {
        return percentageMatch[1] + '%';
      }
    }
    
    // Tìm trong previous sibling
    sibling = element.previousElementSibling;
    if (sibling) {
      const siblingText = sibling.textContent?.trim() || '';
      percentageMatch = siblingText.match(/(\d+\.?\d*)\s*%/);
      if (percentageMatch && siblingText.length < 20) {
        return percentageMatch[1] + '%';
      }
    }
    
    // Tìm trong parent container
    const parent = element.parentElement;
    if (parent) {
      const parentText = parent.textContent || '';
      const percentages = parentText.match(/(\d+\.?\d*)\s*%/g);
      // Chỉ lấy nếu parent chỉ có 1 percentage duy nhất
      if (percentages && percentages.length === 1) {
        return percentages[0];
      }
    }
    
    return null;
  }

  sortTrafficSources(sources) {
    return sources.sort((a, b) => {
      const aVal = parseFloat(a.percentage);
      const bVal = parseFloat(b.percentage);
      return bVal - aVal; // Sort descending
    });
  }

  extractVideoUrl() {
    const currentUrl = window.location.href;
    const videoIdMatch = currentUrl.match(/\/video\/([a-zA-Z0-9_-]+)\//);
    
    if (videoIdMatch && videoIdMatch[1]) {
      const videoId = videoIdMatch[1];
      const youtubeUrl = `https://youtu.be/${videoId}`;
      console.log('🎥 Video URL:', youtubeUrl);
      return youtubeUrl;
    }
    
    return null;
  }

  extractImpressions() {
    const elements = document.querySelectorAll('*');
    
    for (let element of elements) {
      const text = element.textContent?.trim() || '';
      
      // Tìm element có label "Impressions"
      if (text.toLowerCase().includes('impressions') && 
          !text.toLowerCase().includes('click-through') && 
          text.length < 50) {
        
        // Tìm số trong cùng element
        const numberMatch = text.match(/(\d+\.?\d*[KMB]?|\d{1,3}(?:,\d{3})*)/);
        if (numberMatch) {
          console.log('📊 Impressions:', numberMatch[1]);
          return numberMatch[1];
        }
        
        // Tìm trong siblings
        const siblings = element.parentElement?.children || [];
        for (let sibling of siblings) {
          if (sibling !== element) {
            const siblingText = sibling.textContent?.trim() || '';
            const siblingMatch = siblingText.match(/^(\d+\.?\d*[KMB]?|\d{1,3}(?:,\d{3})*)$/);
            if (siblingMatch && siblingText.length < 20) {
              console.log('📊 Impressions nearby:', siblingMatch[1]);
              return siblingMatch[1];
            }
          }
        }
      }
    }
    
    return null;
  }

  extractCTRValue() {
    const elements = document.querySelectorAll('*');
    
    for (let element of elements) {
      const text = element.textContent?.trim() || '';
      
      // Tìm "Click-through rate" hoặc "Impressions click-through rate"
      if ((text.toLowerCase().includes('click-through rate') || 
           text.toLowerCase().includes('impressions click-through rate')) && 
          text.length < 100) {
        
        // Tìm percentage trong cùng element
        const percentageMatch = text.match(/(\d+\.?\d*)\s*%/);
        if (percentageMatch) {
          console.log('🎯 CTR:', percentageMatch[1] + '%');
          return percentageMatch[1] + '%';
        }
        
        // Tìm trong siblings
        const siblings = element.parentElement?.children || [];
        for (let sibling of siblings) {
          if (sibling !== element) {
            const siblingText = sibling.textContent?.trim() || '';
            const siblingMatch = siblingText.match(/^(\d+\.?\d*)\s*%$/);
            if (siblingMatch && siblingText.length < 15) {
              console.log('🎯 CTR nearby:', siblingMatch[0]);
              return siblingMatch[0];
            }
          }
        }
      }
    }
    
    return null;
  }

  extractDateRange() {
    const elements = document.querySelectorAll('*');
    
    // Tìm pattern date range
    const datePatterns = [
      /([A-Z][a-z]{2}\s+\d{1,2},?\s+\d{4})\s*[—–-]\s*([A-Z][a-z]+|\d{1,2})/i,
      /Since\s+(published|yesterday)/i,
      /(\d{1,2})\s+days?/i
    ];

    for (let element of elements) {
      const text = element.textContent?.trim() || '';
      
      if (text.length > 100) continue;
      
      for (let pattern of datePatterns) {
        const match = text.match(pattern);
        if (match) {
          console.log('📅 Date range:', match[0]);
          return match[0];
        }
      }
    }
    
    return null;
  }

  saveData(data) {
    chrome.storage.local.get(['ctrHistory'], (result) => {
      const history = result.ctrHistory || [];
      history.push(data);
      
      // Giữ 50 records gần nhất
      if (history.length > 50) {
        history.splice(0, history.length - 50);
      }

      chrome.storage.local.set({ 
        ctrHistory: history,
        lastExtracted: data 
      });
    });

    chrome.runtime.sendMessage({
      type: 'CTR_DATA_EXTRACTED',
      data: data
    }).catch(err => {
      console.log('No popup open:', err);
    });
  }
}

// Khởi tạo extractor
const optimizedCtrExtractor = new OptimizedYouTubeCTRExtractor();

// Message handling
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === 'EXTRACT_CTR_NOW') {
    console.log('Manual extraction requested');
    optimizedCtrExtractor.extractCTRData();
    sendResponse({ status: 'started' });
  }
  
  if (request.type === 'GET_CURRENT_DATA') {
    chrome.storage.local.get(['lastExtracted'], (result) => {
      sendResponse({ data: result.lastExtracted || null });
    });
    return true;
  }
});