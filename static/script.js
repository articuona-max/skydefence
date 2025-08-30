// Project Sentinel - Frontend JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // DOM Elements
    const analyzeBtn = document.getElementById('analyze-btn');
    const profileUrlInput = document.getElementById('profile-url');
    const inputSection = document.getElementById('input-section');
    const resultsSection = document.getElementById('results-section');
    const errorMessage = document.getElementById('error-message');
    const errorText = document.getElementById('error-text');
    const scoreText = document.getElementById('score-text');
    const statusBadge = document.getElementById('status-badge');
    const radialProgress = document.getElementById('radial-progress');
    const analysisGrid = document.getElementById('analysis-grid');
    const newAnalysisBtn = document.getElementById('new-analysis-btn');
    const exportBtn = document.getElementById('export-btn');
    
    // Button states
    const buttonText = analyzeBtn.querySelector('.button-text');
    const loadingSpinner = analyzeBtn.querySelector('.loading-spinner');
    
    // Event Listeners
    analyzeBtn.addEventListener('click', handleAnalyze);
    newAnalysisBtn.addEventListener('click', resetToInput);
    exportBtn.addEventListener('click', exportReport);
    
    // Enter key support for input
    profileUrlInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            handleAnalyze();
        }
    });
    
    // Main analysis function
    async function handleAnalyze() {
        const url = profileUrlInput.value.trim();
        
        // Validation
        if (!url) {
            showError('Please enter a valid social media profile URL');
            return;
        }
        
        if (!isValidUrl(url)) {
            showError('Please enter a valid URL (e.g., https://twitter.com/username)');
            return;
        }
        
        // Hide error message if previously shown
        hideError();
        
        // Show loading state
        setLoadingState(true);
        
        try {
            // Make API call
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Analysis failed');
            }
            
            if (!data.success) {
                throw new Error(data.error || 'Analysis failed');
            }
            
            // Display results
            displayResults(data);
            
        } catch (error) {
            console.error('Analysis error:', error);
            showError(error.message || 'An error occurred during analysis. Please try again.');
        } finally {
            // Hide loading state
            setLoadingState(false);
        }
    }
    
    // Display analysis results
    function displayResults(data) {
        // Hide input section and show results
        inputSection.classList.add('hidden');
        resultsSection.classList.remove('hidden');
        
        // Update score with animation
        animateScore(data.authenticity_score);
        
        // Update status badge
        updateStatusBadge(data.status);
        
        // Populate analysis breakdown
        populateAnalysisBreakdown(data.analysis);
        
        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    // Animate score display
    function animateScore(targetScore) {
        let currentScore = 0;
        const duration = 1500; // 1.5 seconds
        const steps = 60;
        const increment = targetScore / steps;
        const stepDuration = duration / steps;
        
        const timer = setInterval(() => {
            currentScore += increment;
            if (currentScore >= targetScore) {
                currentScore = targetScore;
                clearInterval(timer);
            }
            
            // Update display
            scoreText.textContent = Math.round(currentScore);
            
            // Update radial progress
            radialProgress.style.setProperty('--progress', currentScore);
            
        }, stepDuration);
    }
    
    // Update status badge
    function updateStatusBadge(status) {
        // Remove existing classes
        statusBadge.classList.remove('authentic', 'suspicious', 'high-risk');
        
        // Add appropriate class and text
        statusBadge.textContent = status;
        statusBadge.classList.add(status.toLowerCase().replace(' ', '-'));
    }
    
    // Populate analysis breakdown
    function populateAnalysisBreakdown(analysis) {
        analysisGrid.innerHTML = '';
        
        Object.entries(analysis).forEach(([key, value]) => {
            const item = document.createElement('div');
            item.className = 'analysis-item';
            
            const label = document.createElement('span');
            label.className = 'analysis-label';
            label.textContent = key;
            
            const valueSpan = document.createElement('span');
            valueSpan.className = `analysis-value ${value.toLowerCase().replace(' ', '-')}`;
            valueSpan.textContent = value;
            
            item.appendChild(label);
            item.appendChild(valueSpan);
            analysisGrid.appendChild(item);
        });
    }
    
    // Set loading state
    function setLoadingState(isLoading) {
        if (isLoading) {
            analyzeBtn.disabled = true;
            buttonText.classList.add('hidden');
            loadingSpinner.classList.remove('hidden');
        } else {
            analyzeBtn.disabled = false;
            buttonText.classList.remove('hidden');
            loadingSpinner.classList.add('hidden');
        }
    }
    
    // Reset to input state
    function resetToInput() {
        // Clear input
        profileUrlInput.value = '';
        
        // Reset score
        scoreText.textContent = '0';
        radialProgress.style.setProperty('--progress', '0');
        
        // Reset status badge
        statusBadge.textContent = 'Analyzing...';
        statusBadge.classList.remove('authentic', 'suspicious', 'high-risk');
        
        // Clear analysis grid
        analysisGrid.innerHTML = '';
        
        // Show input section and hide results
        inputSection.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        
        // Hide any error messages
        hideError();
        
        // Focus on input
        profileUrlInput.focus();
    }
    
    // Export report functionality
    function exportReport() {
        const score = scoreText.textContent;
        const status = statusBadge.textContent;
        
        // Create report content
        const report = `
Project Sentinel - Authenticity Analysis Report
==============================================

URL Analyzed: ${profileUrlInput.value}
Authenticity Score: ${score}/100
Overall Status: ${status}

Analysis Breakdown:
${Array.from(analysisGrid.children).map(item => {
    const label = item.querySelector('.analysis-label').textContent;
    const value = item.querySelector('.analysis-value').textContent;
    return `- ${label}: ${value}`;
}).join('\n')}

Generated on: ${new Date().toLocaleString()}
        `.trim();
        
        // Create and download file
        const blob = new Blob([report], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `sentinel-report-${Date.now()}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }
    
    // Show error message
    function showError(message) {
        errorText.textContent = message;
        errorMessage.classList.remove('hidden');
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            hideError();
        }, 5000);
    }
    
    // Hide error message
    function hideError() {
        errorMessage.classList.add('hidden');
    }
    
    // URL validation
    function isValidUrl(string) {
        try {
            const url = new URL(string);
            return url.protocol === 'http:' || url.protocol === 'https:';
        } catch (_) {
            return false;
        }
    }
    
    // Initialize radial progress
    radialProgress.style.setProperty('--progress', '0');
    
    // Focus on input when page loads
    profileUrlInput.focus();
});
