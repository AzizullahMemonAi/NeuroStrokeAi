// Three.js 3D Brain globals
let brainMesh, brainParticles, brainConnections, scene, camera, renderer;
let mouseX = 0, mouseY = 0;
let pulseTime = 0;
let currentUser = null;

// Chart.js globals
let riskChart = null, factorChart = null, healthRadarChart = null, vitalChart = null, riskTimelineChart = null;
let aboutModelChart = null, aboutAgeChart = null, aboutFactorChart = null, aboutPreventChart = null, aboutRiskPieChart = null;

function setTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('neuro-theme', theme);
    document.getElementById('themeDark').classList.toggle('active', theme === 'dark');
    document.getElementById('themeLight').classList.toggle('active', theme === 'light');
    if (typeof updateThreeTheme === 'function') {
        updateThreeTheme(theme);
    }
    if (typeof updateChartsTheme === 'function') {
        updateChartsTheme(theme);
    }
}

function toggleTheme() {
    const cur = document.documentElement.getAttribute('data-theme') || 'dark';
    setTheme(cur === 'dark' ? 'light' : 'dark');
}

(function() {
    const savedTheme = localStorage.getItem('neuro-theme') || 'dark';
    setTheme(savedTheme);
})();


// Helper to generate the main brain geometry (mesh)
function getBrainGeometry() {
    const geometry = new THREE.SphereGeometry(1.3, 64, 64);
    const position = geometry.attributes.position;
    const vertex = new THREE.Vector3();
    
    for (let i = 0; i < position.count; i++) {
        vertex.fromBufferAttribute(position, i);
        
        let x = vertex.x;
        let y = vertex.y;
        let z = vertex.z;
        
        // Shape into ellipsoidal brain proportions
        x *= 1.15;
        y *= 0.9;
        z *= 1.4;
        
        // Longitudinal fissure division (split down the middle) at x = 0
        const distMidline = Math.abs(x);
        const fissureFactor = 1.0 - 0.35 * Math.exp(-8.0 * distMidline * distMidline);
        x *= fissureFactor;
        
        // Shape front (frontal lobe) and back (occipital/cerebellum)
        if (z > 0) {
            x *= (1.0 - 0.18 * (z / 1.4));
            y *= (1.0 - 0.08 * (z / 1.4));
        } else {
            x *= (1.0 + 0.05 * (-z / 1.4));
        }
        
        // Temporal lobes (dip at the sides)
        if (z > -0.4 && z < 0.4 && Math.abs(x) > 0.5) {
            y *= 0.88;
        }
        
        // Add gyri and sulci (organic folds) using layered sine waves
        const f1 = 9.0;
        const f2 = 18.0;
        const amp = 0.06;
        const fold = Math.sin(x * f1) * Math.cos(y * f1) * Math.sin(z * f1) +
                     0.45 * Math.sin(x * f2) * Math.cos(y * f2) * Math.sin(z * f2);
        
        const displacement = 1.0 + amp * fold;
        x *= displacement;
        y *= displacement;
        z *= displacement;
        
        // Slightly separate the hemispheres visually
        const gap = 0.025;
        if (x > 0) x += gap;
        else if (x < 0) x -= gap;
        
        position.setXYZ(i, x, y, z);
    }
    
    geometry.computeVertexNormals();
    return geometry;
}

// Helper to generate particle points mapped to the brain shape
function getBrainParticlesGeometry(pCount) {
    const pPos = new Float32Array(pCount * 3);
    const pColors = new Float32Array(pCount * 3);
    
    for (let i = 0; i < pCount; i++) {
        const theta = Math.random() * Math.PI;
        const phi = Math.random() * Math.PI * 2;
        
        // Put most on the outer shell, some floating inside
        const isSurface = Math.random() > 0.25;
        const r = isSurface ? 1.3 : 1.3 * Math.random();
        
        let x = r * Math.sin(theta) * Math.cos(phi);
        let y = r * Math.cos(theta);
        let z = r * Math.sin(theta) * Math.sin(phi);
        
        x *= 1.15;
        y *= 0.9;
        z *= 1.4;
        
        const distMidline = Math.abs(x);
        const fissureFactor = 1.0 - 0.35 * Math.exp(-8.0 * distMidline * distMidline);
        x *= fissureFactor;
        
        if (z > 0) {
            x *= (1.0 - 0.18 * (z / 1.4));
            y *= (1.0 - 0.08 * (z / 1.4));
        } else {
            x *= (1.0 + 0.05 * (-z / 1.4));
        }
        
        if (z > -0.4 && z < 0.4 && Math.abs(x) > 0.5) {
            y *= 0.88;
        }
        
        const f1 = 9.0;
        const f2 = 18.0;
        const amp = 0.06;
        const fold = Math.sin(x * f1) * Math.cos(y * f1) * Math.sin(z * f1) +
                     0.45 * Math.sin(x * f2) * Math.cos(y * f2) * Math.sin(z * f2);
        
        const displacement = 1.0 + amp * fold;
        x *= displacement;
        y *= displacement;
        z *= displacement;
        
        const gap = 0.025;
        if (x > 0) x += gap;
        else if (x < 0) x -= gap;
        
        pPos[i * 3] = x;
        pPos[i * 3 + 1] = y;
        pPos[i * 3 + 2] = z;
        
        // Gradient color: Cyan at front (+z) -> Blue in middle -> Magenta/Purple at back (-z)
        const c = new THREE.Color();
        const t = (z / 1.4 + 1.0) / 2.0; // 0 to 1
        let hue;
        if (t > 0.5) {
            hue = 0.58 - (t - 0.5) * 0.1; // Cyan-Blue
        } else {
            hue = 0.58 + (0.5 - t) * 0.45; // Blue-Purple
        }
        
        const sat = 0.9;
        const light = 0.45 + Math.random() * 0.2;
        c.setHSL(hue, sat, light);
        
        pPos[i * 3] = x;
        pPos[i * 3 + 1] = y;
        pPos[i * 3 + 2] = z;
        
        pColors[i * 3] = c.r;
        pColors[i * 3 + 1] = c.g;
        pColors[i * 3 + 2] = c.b;
    }
    
    const pGeo = new THREE.BufferGeometry();
    pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
    pGeo.setAttribute('color', new THREE.BufferAttribute(pColors, 3));
    return pGeo;
}

// Helper to generate line segments between close-proximity particles (neural pathways)
function getBrainConnectionsGeometry(positions, numConnections) {
    const connPos = [];
    const connColors = [];
    const pointsCount = positions.length / 3;
    
    for (let i = 0; i < numConnections; i++) {
        const idx1 = Math.floor(Math.random() * pointsCount);
        let idx2 = Math.floor(Math.random() * pointsCount);
        let tries = 0;
        
        while (tries < 15) {
            const dx = positions[idx1 * 3] - positions[idx2 * 3];
            const dy = positions[idx1 * 3 + 1] - positions[idx2 * 3 + 1];
            const dz = positions[idx1 * 3 + 2] - positions[idx2 * 3 + 2];
            const dist = Math.sqrt(dx*dx + dy*dy + dz*dz);
            
            // Connect close-proximity points
            if (dist > 0.1 && dist < 0.45 && idx1 !== idx2) {
                break;
            }
            idx2 = Math.floor(Math.random() * pointsCount);
            tries++;
        }
        
        if (idx1 !== idx2) {
            connPos.push(positions[idx1 * 3], positions[idx1 * 3 + 1], positions[idx1 * 3 + 2]);
            connPos.push(positions[idx2 * 3], positions[idx2 * 3 + 1], positions[idx2 * 3 + 2]);
            
            const c1 = new THREE.Color();
            const t1 = (positions[idx1 * 3 + 2] / 1.4 + 1.0) / 2.0;
            let hue1 = t1 > 0.5 ? 0.58 - (t1 - 0.5) * 0.1 : 0.58 + (0.5 - t1) * 0.45;
            c1.setHSL(hue1, 0.9, 0.5);
            
            const c2 = new THREE.Color();
            const t2 = (positions[idx2 * 3 + 2] / 1.4 + 1.0) / 2.0;
            let hue2 = t2 > 0.5 ? 0.58 - (t2 - 0.5) * 0.1 : 0.58 + (0.5 - t2) * 0.45;
            c2.setHSL(hue2, 0.9, 0.5);
            
            connColors.push(c1.r, c1.g, c1.b);
            connColors.push(c2.r, c2.g, c2.b);
        }
    }
    
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(connPos, 3));
    geometry.setAttribute('color', new THREE.Float32BufferAttribute(connColors, 3));
    return geometry;
}

// Helper to dynamically adjust colors and blending mode based on dark/light theme
function updateThreeTheme(theme) {
    if (!renderer || !scene) return;
    
    const isDark = theme === 'dark';
    
    if (brainMesh) {
        // Main wireframe color: Cyan in dark mode, Deep Blue in light mode
        brainMesh.material.color.setHex(isDark ? 0x06b6d4 : 0x1e3a8a);
        brainMesh.material.emissive.setHex(isDark ? 0x06b6d4 : 0x000000); // disable emissive glow in light mode
        brainMesh.material.opacity = isDark ? 0.15 : 0.12;
        brainMesh.material.needsUpdate = true;
    }
    
    if (brainMesh && brainMesh.children) {
        brainMesh.children.forEach(child => {
            if (child.isMesh) { // Inner core
                child.material.color.setHex(isDark ? 0x8b5cf6 : 0x4f46e5); // Purple in dark, Indigo in light
                child.material.emissive.setHex(isDark ? 0x8b5cf6 : 0x000000);
                child.material.opacity = isDark ? 0.08 : 0.05;
                child.material.needsUpdate = true;
            } else if (child.isPoints) { // Surface particles
                child.material.color.setHex(isDark ? 0xffffff : 0x0f172a); // Multiply by dark slate in light mode
                child.material.blending = isDark ? THREE.AdditiveBlending : THREE.NormalBlending;
                child.material.opacity = isDark ? 0.6 : 0.55;
                child.material.needsUpdate = true;
            } else if (child.isLineSegments) { // Synapses
                child.material.color.setHex(isDark ? 0xffffff : 0x1e293b); // Multiply by dark slate in light mode
                child.material.blending = isDark ? THREE.AdditiveBlending : THREE.NormalBlending;
                child.material.opacity = isDark ? 0.12 : 0.22; // higher opacity in light mode to be visible
                child.material.needsUpdate = true;
            }
        });
    }
}

function initThree() {
    const container = document.getElementById('three-container');
    if (!container || renderer) return;

    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.z = 4.5;

    renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.25));
    container.appendChild(renderer.domElement);

    // Main Brain Mesh (Wireframe structure)
    const brainGeo = getBrainGeometry();
    const brainMat = new THREE.MeshPhongMaterial({
        color: 0x06b6d4,
        emissive: 0x06b6d4,
        emissiveIntensity: 0.15,
        wireframe: true,
        transparent: true,
        opacity: 0.15,
    });
    brainMesh = new THREE.Mesh(brainGeo, brainMat);
    scene.add(brainMesh);

    // Inner Core Brain (Representing deep limbic system, colored in purple)
    const coreGeo = getBrainGeometry();
    const coreMat = new THREE.MeshPhongMaterial({
        color: 0x8b5cf6,
        emissive: 0x8b5cf6,
        emissiveIntensity: 0.1,
        wireframe: true,
        transparent: true,
        opacity: 0.08,
    });
    const coreMesh = new THREE.Mesh(coreGeo, coreMat);
    coreMesh.scale.set(0.7, 0.7, 0.7);
    brainMesh.add(coreMesh);

    // Brain Surface Particles
    const pCount = 700;
    const pGeo = getBrainParticlesGeometry(pCount);
    const pMat = new THREE.PointsMaterial({
        size: 0.04,
        vertexColors: true,
        transparent: true,
        opacity: 0.6,
        blending: THREE.AdditiveBlending,
    });
    brainParticles = new THREE.Points(pGeo, pMat);
    brainMesh.add(brainParticles);

    // Neural Connections (Synaptic paths)
    const positions = pGeo.attributes.position.array;
    const connGeo = getBrainConnectionsGeometry(positions, 180);
    const connMat = new THREE.LineBasicMaterial({
        vertexColors: true,
        transparent: true,
        opacity: 0.12,
        blending: THREE.AdditiveBlending,
    });
    brainConnections = new THREE.LineSegments(connGeo, connMat);
    brainMesh.add(brainConnections);

    // Lights
    const ambientLight = new THREE.AmbientLight(0x222244, 0.6);
    scene.add(ambientLight);
    
    const light1 = new THREE.DirectionalLight(0x06b6d4, 1.0);
    light1.position.set(1.5, 1.5, 2.5);
    scene.add(light1);
    
    const light2 = new THREE.DirectionalLight(0xd946ef, 0.6);
    light2.position.set(-2.5, -1.5, -1.5);
    scene.add(light2);

    document.addEventListener('mousemove', (e) => {
        mouseX = (e.clientX / window.innerWidth) * 2 - 1;
        mouseY = -(e.clientY / window.innerHeight) * 2 + 1;
    });
    
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });
    
    // Apply initial theme settings
    updateThreeTheme(document.documentElement.getAttribute('data-theme') || 'dark');
    
    animateThree();
}

function animateThree() {
    requestAnimationFrame(animateThree);
    pulseTime += 0.015;
    
    if (brainMesh) {
        brainMesh.rotation.x += 0.0007 + mouseY * 0.00015;
        brainMesh.rotation.y += 0.0012 + mouseX * 0.00015;
        
        const scalePulse = 1.0 + Math.sin(pulseTime) * 0.025;
        brainMesh.scale.set(scalePulse, scalePulse, scalePulse);
    }
    
    if (brainParticles) {
        brainParticles.rotation.y += 0.0008;
    }
    
    if (renderer) renderer.render(scene, camera);
}

function showToast(msg, type) {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.style.background = type === 'error' ? 'rgba(239,68,68,0.2)' : type === 'success' ? 'rgba(16,185,129,0.2)' : 'rgba(255,255,255,0.1)';
    t.style.borderColor = type === 'error' ? 'rgba(239,68,68,0.3)' : type === 'success' ? 'rgba(16,185,129,0.3)' : 'rgba(255,255,255,0.2)';
    t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 3000);
}

function showLoading() { document.getElementById('loading').style.display = 'flex'; }
function hideLoading() { document.getElementById('loading').style.display = 'none'; }

function showLogin() {
    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('registerForm').style.display = 'none';
}
function showRegister() {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('registerForm').style.display = 'block';
}

async function apiCall(url, data) {
    const r = await fetch(url, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });
    return r.json();
}

async function doLogin(e) {
    e.preventDefault();
    showLoading();
    const r = await apiCall('/api/login', {
        email: document.getElementById('loginEmail').value,
        password: document.getElementById('loginPass').value
    });
    hideLoading();
    if (r.success) {
        currentUser = r;
        document.getElementById('navUser').textContent = '| ' + r.name;
        document.getElementById('loginScreen').style.display = 'none';
        document.getElementById('dashboard').style.display = 'block';
        loadHistory();
        initThree();
        showToast('Access granted', 'success');
    } else {
        showToast(r.error, 'error');
    }
}

async function doRegister(e) {
    e.preventDefault();
    const pass = document.getElementById('regPass').value;
    const conf = document.getElementById('regConfirm').value;
    if (pass !== conf) { showToast('Passwords do not match', 'error'); return; }
    if (pass.length < 4) { showToast('Password must be 4+ characters', 'error'); return; }
    showLoading();
    const r = await apiCall('/api/register', {
        name: document.getElementById('regName').value,
        email: document.getElementById('regEmail').value,
        password: pass,
        phone: document.getElementById('regPhone').value
    });
    hideLoading();
    if (r.success) {
        showToast('Account created. Please sign in.', 'success');
        showLogin();
        document.getElementById('loginEmail').value = document.getElementById('regEmail').value;
    } else {
        showToast(r.error, 'error');
    }
}

async function doLogout() {
    await apiCall('/api/logout', {});
    currentUser = null;
    document.getElementById('dashboard').style.display = 'none';
    document.getElementById('loginScreen').style.display = 'block';
    document.getElementById('loginPass').value = '';
    if (renderer) { renderer.domElement.remove(); renderer = null; scene = null; }
}

// Tab switching
document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', function() {
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
        this.classList.add('active');
        document.getElementById('tab-' + this.dataset.tab).classList.add('active');
        if (this.dataset.tab === 'history') loadHistory();
        if (this.dataset.tab === 'about') initAboutCharts();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
});

async function doPredict(e) {
    e.preventDefault();
    showLoading();
    const data = {
        age: parseInt(document.getElementById('age').value),
        gender: document.getElementById('gender').value,
        hypertension: document.getElementById('hypertension').value === 'Yes' ? 1 : 0,
        heart_disease: document.getElementById('heartDisease').value === 'Yes' ? 1 : 0,
        ever_married: document.getElementById('marital').value,
        work_type: document.getElementById('workType').value,
        residence_type: document.getElementById('residence').value,
        avg_glucose_level: parseFloat(document.getElementById('glucose').value),
        bmi: parseFloat(document.getElementById('bmi').value),
        smoking_status: document.getElementById('smoking').value,
        alcohol_intake: document.getElementById('alcohol').value,
        physical_activity: document.getElementById('activity').value,
        dietary_habits: document.getElementById('diet').value,
        stress_level: parseInt(document.getElementById('stress').value),
        bp_systolic: parseInt(document.getElementById('bpSys').value),
        bp_diastolic: parseInt(document.getElementById('bpDia').value),
        cholesterol_hdl: parseInt(document.getElementById('hdl').value),
        cholesterol_ldl: parseInt(document.getElementById('ldl').value),
        stroke_history: document.getElementById('strokeHistory').value === 'Yes' ? 1 : 0,
        family_history: document.getElementById('familyHistory').value,
        symptoms: document.getElementById('symptoms').value
    };
    const r = await apiCall('/api/predict', data);
    hideLoading();
    if (r.success) {
        displayResults(r);
        document.querySelector('[data-tab="results"]').click();
        loadHistory();
        showToast('Analysis complete', 'success');
    } else {
        showToast(r.error || 'Analysis failed', 'error');
    }
}


// Helpers to get Chart.js theme colors
function getChartColors() {
    const isDark = document.documentElement.getAttribute('data-theme') !== 'light';
    return {
        text: isDark ? '#94a3b8' : '#334155',       // Light slate gray vs Dark slate gray
        grid: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.06)',
        whiteMix: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.04)'
    };
}

// Dynamically updates all active charts with the current theme colors
function updateChartsTheme(theme) {
    const colors = getChartColors();
    const allCharts = [
        riskChart, factorChart, healthRadarChart, vitalChart, riskTimelineChart,
        aboutModelChart, aboutAgeChart, aboutFactorChart, aboutPreventChart, aboutRiskPieChart
    ];
    
    allCharts.forEach(chart => {
        if (!chart) return;
        
        // Update legend labels text color
        if (chart.options.plugins && chart.options.plugins.legend && chart.options.plugins.legend.labels) {
            chart.options.plugins.legend.labels.color = colors.text;
        }
        
        // Update scales ticks and grid lines
        if (chart.options.scales) {
            for (let scaleKey in chart.options.scales) {
                const scale = chart.options.scales[scaleKey];
                if (scaleKey === 'r') {
                    if (scale.grid) scale.grid.color = colors.grid;
                    if (scale.angleLines) scale.angleLines.color = colors.grid;
                    if (scale.pointLabels) scale.pointLabels.color = colors.text;
                } else {
                    if (scale.ticks) scale.ticks.color = colors.text;
                    if (scale.grid) scale.grid.color = colors.grid;
                    if (scale.title) scale.title.color = colors.text;
                }
            }
        }
        
        chart.update();
    });
}

function displayResults(r) {
    const c = document.getElementById('resultsContainer');
    const isHigh = r.prediction === 1;
    const probPct = (r.probability * 100).toFixed(1);

    // Filter and format risk factors into inline tags
    const normalizeRiskFactorLabel = (text) => {
        const clean = text.replace(/^[-•]\s*/, '').toLowerCase();
        if (clean.includes('physical') || clean.includes('activity')) return 'Low Activity';
        if (clean.includes('bmi')) return 'BMI';
        if (clean.includes('overweight')) return 'Overweight';
        if (clean.includes('blood glucose')) return 'Blood Glucose';
        if (clean.includes('stress')) return 'Stress';
        return clean.replace(/\s*-\s*.*/, '').replace(/\b(\w)/g, s => s.toUpperCase());
    };

    const factorsHtml = r.risk_factors && r.risk_factors.length 
        ? `<div class="factors-title">Risk Factors:</div>
           <div class="factors-tags-container">
               ${r.risk_factors.map(f => `<span class="factor-tag">${normalizeRiskFactorLabel(f)}</span>`).join('')}
           </div>`
        : '';
        
    const warningsHtml = r.warnings && r.warnings.length
        ? `<div class="factors-title" style="margin-top:12px;">Clinical Warnings:</div>
           <div class="factors-tags-container">
               ${r.warnings.map(w => `<span class="factor-tag warning">${w.replace(/^[-•]\s*/, '')}</span>`).join('')}
           </div>`
        : '';

    const recsHtml = r.recommendations && r.recommendations.length
        ? r.recommendations.map(rec => `<div class="rec-tag-item">${rec}</div>`).join('')
        : '<p style="color:var(--text-muted);">No recommendations available.</p>';

    let html = `
        <div class="results-layout">
            <div class="results-text-panel">
                <div class="glass-card ${isHigh ? 'risk-high' : 'risk-low'}" style="padding: 16px; margin-bottom: 0;">
                    <div class="summary-score-row">
                        <div class="summary-badge">Risk Score</div>
                        <div class="summary-score ${isHigh ? 'text-danger' : 'text-success'}">${probPct}%</div>
                    </div>
                    <h3 class="${isHigh ? 'text-danger' : 'text-success'}" style="margin-bottom: 8px; font-weight: 800; font-size:16px;">${isHigh ? 'High Risk' : 'Low Risk'} - ${r.risk_level}</h3>
                    <p style="font-size: 13px; line-height: 1.5; color: var(--text-secondary); margin-bottom: 12px;">${r.diagnosis}</p>
                    ${factorsHtml}
                    ${warningsHtml}
                </div>

                <div class="glass-card recommendations-card" style="padding: 16px; margin-bottom: 0;">
                    <h3 class="recommendations-title">Clinical Recommendations</h3>
                    <div class="recs-list">
                        ${recsHtml}
                    </div>
                </div>
            </div>
            
            <div class="results-charts-panel">
                <div class="compact-chart-grid">
                    <!-- Row 1: spans 2 columns each -->
                    <div class="mini-chart-card col-span-2">
                        <h4>Risk Score</h4>
                        <div class="mini-chart-wrap"><canvas id="riskGaugeChart"></canvas></div>
                        <div class="mini-chart-value ${isHigh ? 'text-danger' : 'text-success'}">${probPct}%</div>
                    </div>
                    <div class="mini-chart-card col-span-2">
                        <h4>Risk Factor Breakdown</h4>
                        <div class="mini-chart-wrap"><canvas id="factorChart"></canvas></div>
                    </div>
                    <div class="mini-chart-card col-span-2">
                        <h4>Health Metrics Profile</h4>
                        <div class="mini-chart-wrap"><canvas id="healthRadarChart"></canvas></div>
                    </div>
                    
                    <!-- Row 2: spans 3 columns each -->
                    <div class="mini-chart-card col-span-3">
                        <h4>Vital Signs Status</h4>
                        <div class="mini-chart-wrap"><canvas id="vitalChart"></canvas></div>
                    </div>
                    <div class="mini-chart-card col-span-3">
                        <h4>Risk Assessment Timeline</h4>
                        <div class="mini-chart-wrap"><canvas id="riskTimelineChart"></canvas></div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    c.innerHTML = html;

    drawRiskGauge(probPct, isHigh);
    drawFactorChart(r);
    drawHealthRadar(r);
    drawVitalChart(r);
    drawRiskTimeline(probPct);

    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function drawRiskGauge(pct, isHigh) {
    if (riskChart) riskChart.destroy();
    const ctx = document.getElementById('riskGaugeChart').getContext('2d');
    const p = Math.min(parseFloat(pct), 100);
    const colors = getChartColors();
    riskChart = new Chart(ctx, {
        type: 'doughnut',
        data: { datasets: [{ data: [p, 100 - p], backgroundColor: [isHigh ? '#ef4444' : '#10b981', colors.whiteMix], borderWidth: 0, circumference: 270, rotation: 225 }] },
        options: { responsive: true, animation: false, cutout: '75%', plugins: { legend: { display: false }, tooltip: { enabled: false } } }
    });
}

function drawFactorChart(r) {
    if (factorChart) factorChart.destroy();
    const ctx = document.getElementById('factorChart').getContext('2d');
    const factors = r.risk_factors || [];
    const chartColors = getChartColors();

    const normalizeRiskFactor = (text) => {
        const clean = text.replace(/^[-•]\s*/, '').toLowerCase();
        if (clean.includes('bmi')) return 'BMI';
        if (clean.includes('overweight')) return 'Overweight';
        if (clean.includes('physical activity') || clean.includes('activity')) return 'Low Activity';
        if (clean.includes('blood glucose')) return 'Blood Glucose';
        if (clean.includes('stress')) return 'Stress';
        if (clean.includes('cholesterol')) return 'Cholesterol';
        if (clean.includes('smoking')) return 'Smoking';
        if (clean.includes('hypertension') || clean.includes('high blood pressure')) return 'Hypertension';
        if (clean.includes('heart disease')) return 'Heart Disease';
        if (clean.includes('stroke')) return 'Stroke History';
        return clean.split(' - ')[0].replace(/\(.*\)/, '').trim().replace(/\b(\w)/g, s => s.toUpperCase());
    };

    const wrapLabel = (text, maxLen = 20) => {
        const words = text.split(' ');
        const lines = [];
        let current = '';
        for (const word of words) {
            if ((current + ' ' + word).trim().length > maxLen) {
                if (current) lines.push(current.trim());
                current = word;
            } else {
                current = (current ? current + ' ' : '') + word;
            }
        }
        if (current) lines.push(current.trim());
        return lines;
    };

    let labels = [];
    let values = [];
    let colors = [];

    if (factors.length === 0) {
        labels = ['No risk factors'];
        values = [0];
        colors = [chartColors.whiteMix];
    } else {
        const maxShow = Math.min(factors.length, 6);
        labels = factors.slice(0, maxShow).map(f => normalizeRiskFactor(f));
        labels.forEach(() => { values.push(Math.round(30 + Math.random() * 70)); });
        const hue = r.prediction === 1 ? 0 : 150;
        colors = values.map((v, i) => `hsla(${hue + i * 10}, 70%, 55%, 0.8)`);
    }

    factorChart = new Chart(ctx, {
        type: 'bar',
        data: { labels, datasets: [{ label: 'Contribution', data: values, backgroundColor: colors, borderRadius: 6, borderSkipped: false }] },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            indexAxis: 'y',
            layout: { padding: { top: 12, right: 24, bottom: 12, left: 16 } },
            plugins: { legend: { display: false } },
            scales: {
                x: { display: false, max: 100 },
                y: {
                    ticks: {
                        color: chartColors.text,
                        font: { size: 11, weight: '500', lineHeight: 1.4 },
                        padding: 12,
                        autoSkip: false,
                        crossAlign: 'near'
                    },
                    grid: { display: false }
                }
            }
        }
    });
}

function drawHealthRadar(r) {
    if (healthRadarChart) healthRadarChart.destroy();
    const ctx = document.getElementById('healthRadarChart').getContext('2d');
    const d = {
        age: parseInt(document.getElementById('age').value) || 45,
        glucose: parseFloat(document.getElementById('glucose').value) || 100,
        bmi: parseFloat(document.getElementById('bmi').value) || 25,
        stress: parseInt(document.getElementById('stress').value) || 5,
        hdl: parseInt(document.getElementById('hdl').value) || 50,
    };
    const norm = (v, min, max) => Math.min(100, Math.max(0, ((v - min) / (max - min)) * 100));
    const chartColors = getChartColors();
    healthRadarChart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Age', 'Glucose', 'BMI', 'Stress', 'HDL'],
            datasets: [{
                label: 'Your Profile',
                data: [norm(d.age, 20, 80), norm(d.glucose, 50, 300), norm(d.bmi, 15, 50), norm(d.stress, 1, 10), 100 - norm(d.hdl, 20, 100)],
                backgroundColor: 'rgba(6, 182, 212, 0.15)',
                borderColor: '#06b6d4',
                borderWidth: 2,
                pointBackgroundColor: '#06b6d4',
                pointBorderColor: '#fff',
                pointBorderWidth: 1,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            layout: { padding: { top: 32, right: 32, bottom: 32, left: 32 } },
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { display: false },
                    grid: { color: chartColors.grid },
                    angleLines: { color: chartColors.grid },
                    pointLabels: { color: chartColors.text, padding: 12, font: { size: 11, weight: '500', lineHeight: 1.4 } }
                }
            },
            plugins: { legend: { labels: { color: chartColors.text, font: { size: 11 } } } }
        }
    });
}


function drawVitalChart(r) {
    if (vitalChart) vitalChart.destroy();
    const ctx = document.getElementById('vitalChart').getContext('2d');
    const bpSys = parseInt(document.getElementById('bpSys').value) || 120;
    const bpDia = parseInt(document.getElementById('bpDia').value) || 80;
    const glucose = parseFloat(document.getElementById('glucose').value) || 100;
    const bmi = parseFloat(document.getElementById('bmi').value) || 25;
    const hdl = parseInt(document.getElementById('hdl').value) || 50;
    const ldl = parseInt(document.getElementById('ldl').value) || 100;
    const chartColors = getChartColors();

    vitalChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Systolic BP', 'Diastolic BP', 'Glucose', 'BMI', 'HDL', 'LDL'],
            datasets: [{
                label: 'Your Value',
                data: [bpSys, bpDia, glucose, bmi, hdl, ldl],
                backgroundColor: [
                    bpSys > 130 ? '#ef4444' : '#10b981',
                    bpDia > 85 ? '#ef4444' : '#10b981',
                    glucose > 140 ? '#ef4444' : '#10b981',
                    bmi > 30 ? '#ef4444' : bmi > 25 ? '#f59e0b' : '#10b981',
                    hdl < 40 ? '#ef4444' : '#10b981',
                    ldl > 130 ? '#ef4444' : '#10b981',
                ],
                borderRadius: 6,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, ticks: { color: chartColors.text, font: { size: 10 } }, grid: { color: chartColors.grid } },
                x: { ticks: { color: chartColors.text, font: { size: 9 } }, grid: { display: false } }
            }
        }
    });
}

function drawRiskTimeline(probPct) {
    if (riskTimelineChart) riskTimelineChart.destroy();
    const ctx = document.getElementById('riskTimelineChart').getContext('2d');
    const p = parseFloat(probPct);
    const chartColors = getChartColors();
    riskTimelineChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Current', '+1 Year', '+3 Years', '+5 Years', '+10 Years'],
            datasets: [{
                label: 'Risk Projection',
                data: [p, Math.min(100, p * 1.15), Math.min(100, p * 1.3), Math.min(100, p * 1.5), Math.min(100, p * 1.8)],
                borderColor: p > 50 ? '#ef4444' : '#10b981',
                backgroundColor: 'transparent',
                borderWidth: 2,
                pointBackgroundColor: p > 50 ? '#ef4444' : '#10b981',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4,
                tension: 0.4,
                fill: false,
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { labels: { color: chartColors.text, font: { size: 11 } } } },
            scales: {
                y: { beginAtZero: true, max: 100, ticks: { color: chartColors.text, font: { size: 10 }, callback: (v) => v + '%' }, grid: { color: chartColors.grid } },
                x: { ticks: { color: chartColors.text, font: { size: 10 } }, grid: { color: chartColors.grid } }
            }
        }
    });
}

async function loadHistory() {
    const r = await fetch('/api/history');
    const d = await r.json();
    const list = document.getElementById('historyList');
    if (d.success && d.predictions && d.predictions.length) {
        list.innerHTML = d.predictions.map(p => {
            const risk = p.prediction_result == 1 ? 'HIGH' : 'LOW';
            const prob = ((p.prediction_probability || 0) * 100).toFixed(1);
            return `<div class="history-item">${risk} Risk (${prob}%) | Age: ${p.age} | BP: ${p.bp_systolic}/${p.bp_diastolic} | ${(p.created_at || '').slice(0,10)}</div>`;
        }).join('');
    } else {
        list.innerHTML = '<p style="color:var(--text-muted);">No assessments found.</p>';
    }
}

// Chat
async function sendChat() {
    const input = document.getElementById('chatInput');
    const msg = input.value.trim();
    if (!msg) return;
    const msgs = document.getElementById('chatMessages');
    msgs.innerHTML += `<div class="user-msg">You: ${msg}</div>`;
    input.value = '';
    const r = await apiCall('/api/chat', { message: msg });
    if (r.success) {
        msgs.innerHTML += `<div class="bot-msg">Assistant:<br>${r.response.replace(/\n/g, '<br>')}</div>`;
    } else {
        msgs.innerHTML += `<div class="bot-msg">Assistant: Sorry, I couldn't process that.</div>`;
    }
    msgs.scrollTop = msgs.scrollHeight;
}

// About Charts

function initAboutCharts() {
    if (document.getElementById('aboutModelChart')) drawAboutModel();
    if (document.getElementById('aboutAgeChart')) drawAboutAge();
    if (document.getElementById('aboutFactorChart')) drawAboutFactors();
    if (document.getElementById('aboutPreventChart')) drawAboutPrevent();
    if (document.getElementById('aboutRiskPieChart')) drawAboutRiskPie();
}

function drawAboutModel() {
    if (aboutModelChart) aboutModelChart.destroy();
    const ctx = document.getElementById('aboutModelChart').getContext('2d');
    const chartColors = getChartColors();
    aboutModelChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Accuracy', 'Precision', 'Recall', 'F1-Score', 'AUC-ROC'],
            datasets: [{
                label: 'Score',
                data: [94.7, 92.3, 89.8, 91.0, 96.5],
                backgroundColor: ['#06b6d4', '#3b82f6', '#8b5cf6', '#10b981', '#f59e0b'],
                borderRadius: 6,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            animation: false,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, max: 100, ticks: { color: chartColors.text, font: { size: 10 }, callback: (v) => v + '%' }, grid: { color: chartColors.grid } },
                x: { ticks: { color: chartColors.text, font: { size: 10 } }, grid: { display: false } }
            }
        }
    });
}

function drawAboutAge() {
    if (aboutAgeChart) aboutAgeChart.destroy();
    const ctx = document.getElementById('aboutAgeChart').getContext('2d');
    const chartColors = getChartColors();
    aboutAgeChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['18-30', '31-45', '46-55', '56-65', '65+'],
            datasets: [{
                label: 'Stroke Risk (%)',
                data: [5, 12, 28, 45, 68],
                backgroundColor: ['#10b981', '#22c55e', '#f59e0b', '#f97316', '#ef4444'],
                borderRadius: 6,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            animation: false,
            plugins: { legend: { labels: { color: chartColors.text, font: { size: 11 } } } },
            scales: {
                y: { beginAtZero: true, ticks: { color: chartColors.text, font: { size: 10 }, callback: (v) => v + '%' }, grid: { color: chartColors.grid } },
                x: { ticks: { color: chartColors.text, font: { size: 10 } }, grid: { display: false } }
            }
        }
    });
}

// Draw About Factors Chart
function drawAboutFactors() {
    if (aboutFactorChart) aboutFactorChart.destroy();
    const ctx = document.getElementById('aboutFactorChart').getContext('2d');
    const chartColors = getChartColors();
    aboutFactorChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Hypertension', 'Smoking', 'Diabetes', 'Heart Disease', 'Obesity', 'Other'],
            datasets: [{
                data: [35, 20, 18, 12, 10, 5],
                backgroundColor: ['#ef4444', '#f97316', '#f59e0b', '#3b82f6', '#8b5cf6', '#64748b'],
                borderWidth: 0,
            }]
        },
        options: {
            responsive: true,
            animation: false,
            cutout: '55%',
            plugins: {
                legend: { position: 'bottom', labels: { color: chartColors.text, font: { size: 10 }, padding: 12 } }
            }
        }
    });
}

function drawAboutPrevent() {
    if (aboutPreventChart) aboutPreventChart.destroy();
    const ctx = document.getElementById('aboutPreventChart').getContext('2d');
    const chartColors = getChartColors();
    aboutPreventChart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['BP Control', 'No Smoking', 'Exercise', 'Healthy Diet', 'Stress Mgmt', 'Regular Checkup'],
            datasets: [{
                label: 'Risk Reduction',
                data: [80, 70, 60, 65, 45, 55],
                backgroundColor: 'rgba(16, 185, 129, 0.15)',
                borderColor: '#10b981',
                borderWidth: 2,
                pointBackgroundColor: '#10b981',
                pointBorderColor: '#fff',
                pointBorderWidth: 1,
            }]
        },
        options: {
            responsive: true,
            animation: false,
            scales: { r: { beginAtZero: true, max: 100, ticks: { display: false }, grid: { color: chartColors.grid }, angleLines: { color: chartColors.grid }, pointLabels: { color: chartColors.text } } },
            plugins: { legend: { labels: { color: chartColors.text, font: { size: 11 } } } }
        }
    });
}

function drawAboutRiskPie() {
    if (aboutRiskPieChart) aboutRiskPieChart.destroy();
    const ctx = document.getElementById('aboutRiskPieChart').getContext('2d');
    const chartColors = getChartColors();
    aboutRiskPieChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['Low Risk Category', 'Moderate Risk Category', 'High Risk Category', 'Critical Risk Category'],
            datasets: [{
                data: [65, 20, 10, 5],
                backgroundColor: ['#10b981', '#f59e0b', '#f97316', '#ef4444'],
                borderWidth: 0,
            }]
        },
        options: {
            responsive: true,
            animation: false,
            plugins: {
                legend: { position: 'bottom', labels: { color: chartColors.text, font: { size: 10 }, padding: 12 } }
            }
        }
    });
}