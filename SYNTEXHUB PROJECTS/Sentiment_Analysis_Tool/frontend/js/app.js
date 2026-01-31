// Main Application Logic
import { VoiceCommander } from './voice.js';
import { WarRoomSimulation } from './simulation.js';

// 3D Scene Module (Dynamic Import)
let sceneModule = null;

// State
let currentSection = 'analyze';
let batchResultsData = null;
let voiceCommander = null;
let simulation = null;

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

/**
 * Initialize application
 */
async function initApp() {
    setupNavigation();
    setupAnalyzeSection();
    setupBatchSection();
    setupDashboard();
    setupHistory();
    loadInitialData();

    // Initialize 3D Scene (Robust Dynamic Import)
    await init3D();
}

async function init3D() {
    try {
        sceneModule = await import('./scene.js');
        if (typeof sceneModule.initScene === 'function') {
            await sceneModule.initScene();
            loadGalaxy(); // Initial load of history stars
        }
    } catch (e) {
        console.warn("3D Engine failed to initialize (continuing in 2D mode):", e);
        const container = document.getElementById('canvas-container');
        if (container) container.style.display = 'none'; // Hide broken canvas
        showToast("HOLOGRAPHIC CORE OFFLINE (Network/CDN Error)", "error");
    }
}

// Proxy functions for 3D calls to prevent crashes
function updateState3D(sentiment, confidence, intensity) {
    if (sceneModule && sceneModule.updateState) {
        sceneModule.updateState(sentiment, confidence, intensity);
    }
}

function updateGalaxy3D(history) {
    if (sceneModule && sceneModule.updateGalaxy) {
        sceneModule.updateGalaxy(history);
    }
}

function pulseCore3D(volume) {
    if (sceneModule && sceneModule.pulseCore) {
        sceneModule.pulseCore(volume);
    }
}

/**
 * Setup Navigation
 */
function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');

    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const section = link.dataset.section;
            switchSection(section);
        });
    });
}

/**
 * Switch between sections
 */
function switchSection(sectionName) {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });

    const activeLink = document.querySelector(`[data-section="${sectionName}"]`);
    if (activeLink) activeLink.classList.add('active');

    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(sectionName).classList.add('active');

    currentSection = sectionName;

    if (sectionName === 'dashboard') {
        loadDashboardData();
    } else if (sectionName === 'history') {
        loadHistory();
    }
}

/**
 * Setup Analyze Section
 */
function setupAnalyzeSection() {
    const textInput = document.getElementById('textInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const micBtn = document.getElementById('micBtn');
    const simBtn = document.getElementById('simBtn');

    // Voice Command
    if (micBtn) {
        voiceCommander = new VoiceCommander(
            (text, isFinal) => {
                textInput.value = text;
                if (isFinal) {
                    analyzeSingleText(text);
                    voiceCommander.stop();
                    micBtn.classList.remove('active', 'pulsing');
                }
            },
            (volume) => {
                pulseCore3D(volume); // Pulse 3D core with voice
            }
        );

        micBtn.addEventListener('click', () => {
            if (voiceCommander.isListening) {
                voiceCommander.stop();
                micBtn.classList.remove('active', 'pulsing');
            } else {
                voiceCommander.start();
                micBtn.classList.add('active', 'pulsing');
                textInput.placeholder = "Listening...";
            }
        });
    }

    // Simulation
    if (simBtn) {
        simulation = new WarRoomSimulation((text) => {
            textInput.value = text;
            analyzeSingleText(text); // No loading overlay for sim
        });

        simBtn.addEventListener('click', () => {
            if (simulation.isRunning) {
                simulation.stop();
                simBtn.classList.remove('active', 'pulsing');
            } else {
                simulation.start();
                simBtn.classList.add('active', 'pulsing');
            }
        });
    }

    // Analyze button
    analyzeBtn.addEventListener('click', async () => {
        const text = textInput.value.trim();

        if (!text) {
            showToast('DATA STREAM EMPTY', 'error');
            return;
        }

        await analyzeSingleText(text);
    });

    // Enter key
    textInput.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') {
            analyzeBtn.click();
        }
    });
}

/**
 * Analyze single text
 */
async function analyzeSingleText(text) {
    const isSimulating = simulation?.isRunning;
    if (!isSimulating) showLoading();

    try {
        const result = await api.predict(text);
        displayPredictionResult(result);

        // Update 3D Scene
        updateState3D(result.sentiment, result.confidence, result.intensity);
        loadGalaxy(); // Refresh stars

        await updateStats();
        if (!isSimulating) showToast('SCAN COMPLETE', 'success');
    } catch (error) {
        console.error('Analysis error:', error);
        if (!isSimulating) showToast(error.message, 'error');
    } finally {
        hideLoading();
    }
}

/**
 * Display prediction result
 */
function displayPredictionResult(result) {
    const resultCard = document.getElementById('resultCard');
    const sentimentBadge = document.getElementById('sentimentBadge');
    const confidenceScore = document.getElementById('confidenceScore');
    const confidenceBar = document.getElementById('confidenceBar');
    const intensityGauge = document.getElementById('intensityGauge');
    const emotionsGrid = document.getElementById('emotionsGrid');
    const entitiesList = document.getElementById('entitiesList');
    const reasoningText = document.getElementById('reasoningText');

    // Show cards
    resultCard.classList.remove('hidden');

    // Basic metrics
    sentimentBadge.textContent = result.sentiment.toUpperCase();
    sentimentBadge.className = `sentiment-badge ${result.sentiment}`;

    const confPercent = (result.confidence * 100).toFixed(1);
    confidenceScore.textContent = `${confPercent}%`;

    // Reasoning
    if (reasoningText) reasoningText.textContent = result.reasoning || "Logic Analyzing...";

    // Animating Bars
    setTimeout(() => {
        confidenceBar.style.width = `${confPercent}%`;
        intensityGauge.style.width = `${result.intensity}%`; // Using width for gauge fill in hologram css
    }, 100);

    // Emotions
    emotionsGrid.innerHTML = '';
    if (result.emotions) {
        // Sort by score
        const sortedEmotions = Object.entries(result.emotions)
            .sort(([, a], [, b]) => b - a);

        for (const [emotion, score] of sortedEmotions) {
            if (score > 0.05) { // Threshold
                const el = document.createElement('div');
                el.className = 'emotion-item';
                el.innerHTML = `
                    <span class="emotion-value">${(score * 100).toFixed(0)}%</span>
                    <span class="emotion-label">${emotion}</span>
                `;
                emotionsGrid.appendChild(el);
            }
        }
    }

    // Entities
    entitiesList.innerHTML = '';
    if (result.entities && result.entities.length > 0) {
        result.entities.forEach(ent => {
            const span = document.createElement('span');
            span.className = `keyword-tag ${ent.sentiment}`;
            span.innerHTML = `${ent.name} <small style="opacity:0.7; font-size:0.8em">(${ent.type})</small>`;
            entitiesList.appendChild(span);
        });
    } else {
        entitiesList.innerHTML = '<span class="text-muted" style="color:var(--text-secondary)">NO ENTITIES DETECTED</span>';
    }

    // Scroll (only if directly analyzing)
    if (!simulation?.isRunning) {
        resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
}

// Galaxy Helper
async function loadGalaxy() {
    try {
        const history = await api.getHistory(100);
        updateGalaxy3D(history);
    } catch (e) { console.error("Galaxy error", e); }
}

/**
 * Setup Batch
 */
function setupBatchSection() {
    const uploadZone = document.getElementById('uploadZone');
    const fileInput = document.getElementById('fileInput');
    const downloadBtn = document.getElementById('downloadBtn');

    uploadZone.addEventListener('click', () => fileInput.click());

    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.style.borderColor = 'var(--holo-primary)';
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.style.borderColor = 'var(--holo-border)';
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.style.borderColor = 'var(--holo-border)';
        if (e.dataTransfer.files.length) handleBatchFile(e.dataTransfer.files[0]);
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) handleBatchFile(e.target.files[0]);
    });

    if (downloadBtn) {
        downloadBtn.addEventListener('click', () => {
            if (batchResultsData) {
                downloadCSV(batchResultsData.results, 'neural_scan_results.csv');
                showToast('DATA EXPORTED', 'success');
            }
        });
    }
}

async function handleBatchFile(file) {
    if (!file.name.endsWith('.csv')) {
        showToast('INVALID FORMAT. REQUIRE CSV.', 'error');
        return;
    }

    showLoading();

    try {
        const result = await api.predictBatch(file);
        displayBatchResults(result);
        batchResultsData = result;
        await updateStats();
        showToast(`PROCESSED ${result.summary.total} ENTRIES`, 'success');
    } catch (error) {
        showToast(error.message, 'error');
    } finally {
        hideLoading();
    }
}

function displayBatchResults(result) {
    const batchResults = document.getElementById('batchResults');
    const { summary } = result;

    document.getElementById('batchTotal').textContent = summary.total;
    document.getElementById('batchPositive').textContent = summary.positive;
    document.getElementById('batchNegative').textContent = summary.negative;

    batchResults.classList.remove('hidden');

    initBatchChart(summary.positive, summary.negative);
}

/**
 * Dashboard & History
 */
async function loadDashboardData() {
    showLoading();
    try {
        const stats = await api.getStats();
        if (stats.trend.length > 0) initTrendChart(stats.trend);
        initConfidenceChart(stats.confidence_distribution);
    } catch (error) {
        console.error(error);
    } finally {
        hideLoading();
    }
}

function setupHistory() {
    const clearBtn = document.getElementById('clearHistoryBtn');
    if (!clearBtn) return;

    clearBtn.addEventListener('click', async () => {
        if (!confirm('CONFIRM PURGE?')) return;
        try {
            await api.clearHistory();
            await loadHistory();
            await updateStats();
            showToast('MEMORY PURGED', 'success');
        } catch (error) {
            showToast(error.message, 'error');
        }
    });
}

async function loadHistory() {
    try {
        const history = await api.getHistory(50);
        displayHistory(history);
    } catch (error) {
        console.error(error);
    }
}

function displayHistory(history) {
    const tbody = document.getElementById('historyBody');
    if (!tbody) return;

    if (history.length === 0) {
        tbody.innerHTML = `<tr><td colspan="5" style="text-align:center">NO LOGS FOUND</td></tr>`;
        return;
    }

    tbody.innerHTML = history.map(item => `
        <tr>
            <td>${truncateText(item.text, 60)}</td>
            <td><span class="sentiment-cell ${item.sentiment}">${item.sentiment}</span></td>
            <td>${item.confidence}%</td>
            <td>${formatDate(item.timestamp)}</td>
            <td>
                <button class="btn-primary" style="padding:5px 10px" onclick="window.deletePrediction(${item.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

// Global for inline onclick
window.deletePrediction = async function (id) {
    try {
        await api.deletePrediction(id);
        await loadHistory();
        await updateStats();
        showToast('ENTRY DELETED', 'success');
    } catch (error) {
        showToast(error.message, 'error');
    }
};

async function updateStats() {
    try {
        const stats = await api.getStats();
        const { overview } = stats;

        const totalEl = document.getElementById('statsTotal');
        if (totalEl) animateCounter(totalEl, overview.total_predictions);

        const avgEl = document.getElementById('statsAvgConf');
        if (avgEl) avgEl.textContent = `${overview.avg_confidence.toFixed(1)}%`;

    } catch (error) {
        console.error(error);
    }
}

async function loadInitialData() {
    await updateStats();
}
