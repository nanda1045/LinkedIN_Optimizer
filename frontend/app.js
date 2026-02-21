/**
 * LinkedIn Profile Optimizer — Frontend Application Logic
 * Handles form submission, API calls, and result rendering.
 */

const API_BASE = window.location.origin;

// ─── Initialize ───────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    initForm();
});

// ─── Particle Background ──────────────────────────
function initParticles() {
    const container = document.getElementById('particles');
    for (let i = 0; i < 30; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.left = Math.random() * 100 + '%';
        particle.style.animationDelay = Math.random() * 8 + 's';
        particle.style.animationDuration = (6 + Math.random() * 6) + 's';
        container.appendChild(particle);
    }
}

// ─── Form Handling ────────────────────────────────
function initForm() {
    const form = document.getElementById('profileForm');
    const addExpBtn = document.getElementById('addExpBtn');

    form.addEventListener('submit', handleSubmit);
    addExpBtn.addEventListener('click', addExperience);
    initPdfUpload();
}

// ─── PDF Upload ───────────────────────────────────
function initPdfUpload() {
    const uploadZone = document.getElementById('uploadZone');
    const pdfInput = document.getElementById('pdfInput');

    // Click to browse
    uploadZone.addEventListener('click', (e) => {
        if (e.target === pdfInput) return;
        pdfInput.click();
    });

    // File selected
    pdfInput.addEventListener('change', () => {
        if (pdfInput.files.length > 0) {
            handlePdfUpload(pdfInput.files[0]);
        }
    });

    // Drag and drop
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('drag-over');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('drag-over');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('drag-over');
        const file = e.dataTransfer.files[0];
        if (file && file.type === 'application/pdf') {
            handlePdfUpload(file);
        } else {
            showToast('❌ Please drop a PDF file', 'error');
        }
    });
}

async function handlePdfUpload(file) {
    const uploadProgress = document.getElementById('uploadProgress');
    const uploadSuccess = document.getElementById('uploadSuccess');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const uploadFileName = document.getElementById('uploadFileName');

    // Reset state
    uploadSuccess.style.display = 'none';
    uploadProgress.style.display = 'block';
    progressFill.style.width = '20%';
    progressText.textContent = 'Uploading PDF...';

    try {
        const formData = new FormData();
        formData.append('file', file);

        progressFill.style.width = '50%';
        progressText.textContent = 'Parsing profile data...';

        const response = await fetch(`${API_BASE}/api/upload-pdf`, {
            method: 'POST',
            body: formData,
        });

        progressFill.style.width = '80%';

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || 'Failed to parse PDF');
        }

        const result = await response.json();

        progressFill.style.width = '100%';
        progressText.textContent = 'Extracting fields...';

        // Auto-fill the form with parsed data
        fillFormFromProfile(result.profile);

        // Show success
        setTimeout(() => {
            uploadProgress.style.display = 'none';
            uploadSuccess.style.display = 'flex';
            uploadFileName.textContent = `✓ Extracted from ${file.name}`;
            showToast('✅ Profile data extracted from PDF!');
        }, 400);
    } catch (error) {
        uploadProgress.style.display = 'none';
        showToast(`❌ ${error.message}`, 'error');
        console.error('PDF upload error:', error);
    }
}

function fillFormFromProfile(profile) {
    // Fill headline
    if (profile.headline) {
        document.getElementById('headline').value = profile.headline;
    }

    // Fill summary
    if (profile.summary) {
        document.getElementById('summary').value = profile.summary;
    }

    // Fill skills
    if (profile.skills && profile.skills.length > 0) {
        document.getElementById('skills').value = profile.skills.join(', ');
    }

    // Fill experiences
    if (profile.experiences && profile.experiences.length > 0) {
        const container = document.getElementById('experienceContainer');

        profile.experiences.forEach((exp, index) => {
            let entry;
            if (index === 0) {
                // Use the existing first entry
                entry = container.querySelector('.experience-entry');
            } else {
                // Add new entries
                addExperience();
                const entries = container.querySelectorAll('.experience-entry');
                entry = entries[entries.length - 1];
            }

            if (entry) {
                const titleInput = entry.querySelector('.exp-title');
                const companyInput = entry.querySelector('.exp-company');
                const durationInput = entry.querySelector('.exp-duration');
                const descInput = entry.querySelector('.exp-description');

                if (titleInput && exp.title) titleInput.value = exp.title;
                if (companyInput && exp.company) companyInput.value = exp.company;
                if (durationInput && exp.duration) durationInput.value = exp.duration;
                if (descInput && exp.description) descInput.value = exp.description;
            }
        });
    }

    // Highlight filled fields with a brief glow animation
    document.querySelectorAll('#profileForm input, #profileForm textarea').forEach(el => {
        if (el.value.trim()) {
            el.style.borderColor = 'var(--accent-green)';
            el.style.boxShadow = '0 0 8px rgba(16, 185, 129, 0.2)';
            setTimeout(() => {
                el.style.borderColor = '';
                el.style.boxShadow = '';
            }, 2000);
        }
    });
}

let experienceCount = 1;

function addExperience() {
    const container = document.getElementById('experienceContainer');
    const entry = document.createElement('div');
    entry.className = 'experience-entry';
    entry.dataset.index = experienceCount;
    entry.innerHTML = `
        <div class="experience-row">
            <input type="text" class="exp-title" placeholder="Job Title">
            <input type="text" class="exp-company" placeholder="Company">
        </div>
        <input type="text" class="exp-duration" placeholder="Duration (e.g. Jan 2023 - Present)">
        <textarea class="exp-description" rows="3" placeholder="Role description (paste your bullet points)"></textarea>
    `;
    container.appendChild(entry);
    experienceCount++;

    // Scroll to the new entry
    entry.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function collectFormData() {
    const experiences = [];
    document.querySelectorAll('.experience-entry').forEach(entry => {
        const title = entry.querySelector('.exp-title').value.trim();
        const company = entry.querySelector('.exp-company').value.trim();
        const duration = entry.querySelector('.exp-duration').value.trim();
        const description = entry.querySelector('.exp-description').value.trim();

        if (title || company || description) {
            experiences.push({ title, company, duration, description });
        }
    });

    const skillsRaw = document.getElementById('skills').value.trim();
    const skills = skillsRaw
        ? skillsRaw.split(',').map(s => s.trim()).filter(Boolean)
        : [];

    return {
        profile: {
            headline: document.getElementById('headline').value.trim(),
            summary: document.getElementById('summary').value.trim(),
            experiences,
            skills,
            target_role: document.getElementById('targetRole').value.trim(),
            industry: document.getElementById('industry').value.trim(),
        },
        job_description: document.getElementById('jobDescription').value.trim() || null,
    };
}

async function handleSubmit(e) {
    e.preventDefault();

    const btn = document.getElementById('optimizeBtn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoading = btn.querySelector('.btn-loading');

    // Show loading state
    btn.disabled = true;
    btnText.style.display = 'none';
    btnLoading.style.display = 'flex';

    try {
        const data = collectFormData();
        const response = await fetch(`${API_BASE}/api/optimize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || 'Optimization failed');
        }

        const result = await response.json();
        renderResults(result);
    } catch (error) {
        showToast(`❌ Error: ${error.message}`, 'error');
        console.error('Optimization error:', error);
    } finally {
        btn.disabled = false;
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
    }
}

// ─── Render Results ───────────────────────────────
function renderResults(result) {
    const panel = document.getElementById('resultsPanel');
    panel.style.display = 'block';

    renderScore(result.profile_score);
    renderHeadline(result.headline);
    renderSummary(result.summary);
    renderExperiences(result.experiences);
    renderSkills(result.skills);

    if (result.job_match) {
        renderJobMatch(result.job_match);
    }

    // Scroll to results
    panel.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderScore(score) {
    // Animate overall score circle
    const scoreValue = document.getElementById('scoreValue');
    const scoreFill = document.getElementById('scoreFill');

    // Add SVG gradient definition if not exists
    const svg = scoreFill.closest('svg');
    if (!svg.querySelector('#scoreGradient')) {
        const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
        defs.innerHTML = `
            <linearGradient id="scoreGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#0077b5"/>
                <stop offset="100%" style="stop-color:#00d4ff"/>
            </linearGradient>
        `;
        svg.prepend(defs);
    }

    // Animate score number
    animateNumber(scoreValue, score.overall_score);

    // Animate circle
    const circumference = 2 * Math.PI * 54; // r=54
    const offset = circumference - (score.overall_score / 100) * circumference;
    setTimeout(() => {
        scoreFill.style.strokeDashoffset = offset;
    }, 100);

    // Score breakdown
    const breakdown = document.getElementById('scoreBreakdown');
    const sections = [
        { label: 'Headline', score: score.headline_score.score },
        { label: 'Summary', score: score.summary_score.score },
        { label: 'Experience', score: score.experience_score.score },
        { label: 'Skills', score: score.skills_score.score },
        { label: 'ATS Score', score: score.ats_compatibility },
    ];

    breakdown.innerHTML = sections.map(s => {
        const barClass = s.score < 40 ? 'low' : s.score < 70 ? 'medium' : 'high';
        return `
            <div class="score-item">
                <div class="score-item-label">
                    <span>${s.label}</span>
                    <span class="score-item-value">${s.score}</span>
                </div>
                <div class="score-bar">
                    <div class="score-bar-fill ${barClass}" style="width: 0%"></div>
                </div>
            </div>
        `;
    }).join('');

    // Animate bars
    setTimeout(() => {
        breakdown.querySelectorAll('.score-bar-fill').forEach((bar, i) => {
            bar.style.width = sections[i].score + '%';
        });
    }, 200);

    // Recommendations
    const recs = document.getElementById('recommendations');
    if (score.top_recommendations && score.top_recommendations.length > 0) {
        recs.innerHTML = `
            <h4>🎯 Top Recommendations</h4>
            <ul>${score.top_recommendations.map(r => `<li>${r}</li>`).join('')}</ul>
        `;
    }
}

function renderHeadline(headline) {
    const content = document.getElementById('headlineContent');
    content.innerHTML = `
        <div class="result-section">
            ${headline.variants.map(v => {
        const isRecommended = v === headline.recommended;
        return `<div class="headline-variant ${isRecommended ? 'recommended' : ''}">${v}</div>`;
    }).join('')}
        </div>
        <div class="result-section">
            <h4>Why These Work</h4>
            <p style="color: var(--text-secondary); font-size: 0.85rem;">${headline.explanation}</p>
        </div>
    `;
}

function renderSummary(summary) {
    const content = document.getElementById('summaryContent');
    content.innerHTML = `
        <div class="result-section">
            <h4>Optimized About Section</h4>
            <div class="optimized-text">${summary.optimized_text}</div>
        </div>
        ${summary.key_changes.length > 0 ? `
        <div class="result-section">
            <h4>Key Changes Made</h4>
            <ul style="list-style: none; padding: 0;">
                ${summary.key_changes.map(c => `<li style="padding: 4px 0; color: var(--text-secondary); font-size: 0.85rem;">✅ ${c}</li>`).join('')}
            </ul>
        </div>` : ''}
        ${summary.keywords_added.length > 0 ? `
        <div class="result-section">
            <h4>Keywords Added</h4>
            <div class="tag-list">
                ${summary.keywords_added.map(k => `<span class="tag add">+ ${k}</span>`).join('')}
            </div>
        </div>` : ''}
    `;
}

function renderExperiences(experiences) {
    const content = document.getElementById('experienceContent');
    if (!experiences || experiences.length === 0) {
        content.innerHTML = '<p style="color: var(--text-muted);">No experience entries to optimize.</p>';
        return;
    }

    content.innerHTML = experiences.map(exp => `
        <div class="experience-result">
            <h5>${exp.title}</h5>
            <div class="company">${exp.company}</div>
            <p>${exp.optimized_description}</p>
            ${exp.changes_made && exp.changes_made.length > 0 ? `
            <div class="changes-list">
                <ul style="list-style: none; padding: 0;">
                    ${exp.changes_made.map(c => `<li>✨ ${c}</li>`).join('')}
                </ul>
            </div>` : ''}
        </div>
    `).join('');
}

function renderSkills(skills) {
    const content = document.getElementById('skillsContent');
    content.innerHTML = `
        <div class="result-section">
            <h4>Recommended Skills (Priority Order)</h4>
            <div class="tag-list">
                ${skills.recommended_skills.map((s, i) => `<span class="tag${i < 3 ? ' add' : ''}">${i < 3 ? '⭐ ' : ''}${s}</span>`).join('')}
            </div>
        </div>
        ${skills.skills_to_add.length > 0 ? `
        <div class="result-section">
            <h4>Skills to Add</h4>
            <div class="tag-list">
                ${skills.skills_to_add.map(s => `<span class="tag add">+ ${s}</span>`).join('')}
            </div>
        </div>` : ''}
        ${skills.skills_to_remove.length > 0 ? `
        <div class="result-section">
            <h4>Consider Removing</h4>
            <div class="tag-list">
                ${skills.skills_to_remove.map(s => `<span class="tag remove">− ${s}</span>`).join('')}
            </div>
        </div>` : ''}
        <div class="result-section">
            <h4>Strategy</h4>
            <p style="color: var(--text-secondary); font-size: 0.85rem;">${skills.explanation}</p>
        </div>
    `;
}

function renderJobMatch(match) {
    const container = document.getElementById('jobMatchResults');
    const content = document.getElementById('jobMatchContent');
    container.style.display = 'block';

    const barColor = match.match_score < 40 ? 'var(--gradient-warm)' :
        match.match_score < 70 ? 'linear-gradient(135deg, var(--accent-orange), var(--accent-cyan))' :
            'var(--gradient-cool)';

    content.innerHTML = `
        <div class="result-section">
            <h4>Match Score: ${match.match_score}%</h4>
            <div class="match-score-bar">
                <div class="match-score-fill" style="width: ${match.match_score}%; background: ${barColor};"></div>
            </div>
        </div>
        ${match.matching_keywords.length > 0 ? `
        <div class="result-section">
            <h4>✅ Matching Keywords</h4>
            <div class="tag-list">
                ${match.matching_keywords.map(k => `<span class="tag add">${k}</span>`).join('')}
            </div>
        </div>` : ''}
        ${match.missing_keywords.length > 0 ? `
        <div class="result-section">
            <h4>❌ Missing Keywords</h4>
            <div class="tag-list">
                ${match.missing_keywords.map(k => `<span class="tag remove">${k}</span>`).join('')}
            </div>
        </div>` : ''}
        ${match.recommendations.length > 0 ? `
        <div class="result-section">
            <h4>💡 Recommendations</h4>
            <ul style="list-style: none; padding: 0;">
                ${match.recommendations.map(r => `<li style="padding: 4px 0; color: var(--text-secondary); font-size: 0.85rem;">▸ ${r}</li>`).join('')}
            </ul>
        </div>` : ''}
    `;
}

// ─── Utilities ────────────────────────────────────
function animateNumber(el, target) {
    let current = 0;
    const increment = Math.ceil(target / 40);
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            current = target;
            clearInterval(timer);
        }
        el.textContent = current;
    }, 30);
}

function copySection(elementId) {
    const el = document.getElementById(elementId);
    const text = el.innerText;
    navigator.clipboard.writeText(text).then(() => {
        showToast('✅ Copied to clipboard!');
    }).catch(() => {
        showToast('❌ Failed to copy');
    });
}

function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = 'toast';
    if (type === 'error') {
        toast.style.borderColor = 'var(--accent-red)';
        toast.style.color = 'var(--accent-red)';
    }
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 2500);
}
