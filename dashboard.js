// ==============================================================================
// Alumni Meet 2025 - Dashboard Management System
// ==============================================================================

// Global variables
let currentSection = 'dashboard';
let currentUser = null;

// ==============================================================================
// SECTION MANAGEMENT
// ==============================================================================

function showSection(sectionName) {
    console.log(`🔄 Switching to section: ${sectionName}`);
    
    // Hide all sections
    const sections = [
        'dashboard-section', 'jobs-section', 'alumni-section', 
        'business-section', 'chapters-section', 'batches-section', 
        'events-section', 'profile-section', 'messages-section'
    ];
    
    sections.forEach(section => {
        const element = document.getElementById(section);
        if (element) {
            element.classList.add('hidden');
        }
    });
    
    // Show selected section
    const targetSection = document.getElementById(`${sectionName}-section`);
    if (targetSection) {
        targetSection.classList.remove('hidden');
        currentSection = sectionName;
    }
    
    // Update sidebar active state
    updateSidebarActiveState(sectionName);
    
    // Load section-specific data
    loadSectionData(sectionName);
}

function updateSidebarActiveState(activeSection) {
    // Remove active class from all sidebar links
    const sidebarLinks = document.querySelectorAll('.sidebar-menu a');
    sidebarLinks.forEach(link => {
        link.classList.remove('active');
    });
    
    // Add active class to current section
    const activeLink = document.querySelector(`[onclick="showSection('${activeSection}')"]`);
    if (activeLink) {
        activeLink.classList.add('active');
    }
}

function loadSectionData(sectionName) {
    switch(sectionName) {
        case 'jobs':
            loadJobs();
            break;
        case 'alumni':
            loadAlumni();
            break;
        case 'business':
            loadBusinesses();
            break;
        case 'chapters':
            loadChapters();
            break;
        case 'events':
            loadEvents();
            break;
        case 'profile':
            loadProfile();
            break;
        case 'dashboard':
            loadDashboardStats();
            break;
        default:
            console.log(`No specific loader for section: ${sectionName}`);
    }
}

// ==============================================================================
// PROFILE MANAGEMENT
// ==============================================================================

async function loadProfile() {
    console.log('📋 Loading user profile...');
    
    const token = localStorage.getItem('alumni_token');
    if (!token) {
        console.error('No token found');
        return;
    }
    
    try {
        const response = await fetch('/profile', {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success && result.user) {
            populateProfileForm(result.user);
            console.log('✅ Profile loaded successfully');
        } else {
            console.error('Failed to load profile:', result.message);
        }
    } catch (error) {
        console.error('Profile loading error:', error);
    }
}

function populateProfileForm(user) {
    // Populate form fields with user data
    const fields = {
        'profile-name': user.username,
        'profile-email': user.email,
        'profile-position': user.position,
        'profile-company': user.company,
        'profile-batch': user.batch,
        'profile-location': user.location,
        'profile-phone': user.phone,
        'profile-industry': user.industry,
        'profile-bio': user.bio
    };
    
    Object.entries(fields).forEach(([fieldId, value]) => {
        const field = document.getElementById(fieldId);
        if (field && value) {
            field.value = value;
        }
    });
    
    // Update profile avatar
    const profileAvatar = document.getElementById('profile-avatar');
    if (profileAvatar && user.username) {
        const initials = user.username.split(' ').map(n => n[0]).join('').toUpperCase().substring(0, 2);
        profileAvatar.textContent = initials;
    }
}

async function updateProfile() {
    console.log('💾 Updating profile...');
    
    const token = localStorage.getItem('alumni_token');
    if (!token) {
        showNotification('Please login first', 'error');
        return;
    }
    
    // Collect form data
    const profileData = {
        username: document.getElementById('profile-name')?.value?.trim(),
        position: document.getElementById('profile-position')?.value?.trim(),
        company: document.getElementById('profile-company')?.value?.trim(),
        location: document.getElementById('profile-location')?.value?.trim(),
        phone: document.getElementById('profile-phone')?.value?.trim(),
        industry: document.getElementById('profile-industry')?.value,
        bio: document.getElementById('profile-bio')?.value?.trim()
    };
    
    // Validate required fields
    if (!profileData.username) {
        showNotification('Username is required', 'error');
        return;
    }
    
    try {
        const response = await fetch('/profile', {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(profileData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('Profile updated successfully!', 'success');
            
            // Update stored user data
            const storedUser = JSON.parse(localStorage.getItem('alumni_user') || '{}');
            const updatedUser = { ...storedUser, ...profileData };
            localStorage.setItem('alumni_user', JSON.stringify(updatedUser));
            
            // Update UI elements
            updateUIForLoggedInUser(updatedUser);
            
        } else {
            showNotification(result.message || 'Failed to update profile', 'error');
        }
    } catch (error) {
        console.error('Profile update error:', error);
        showNotification('Failed to update profile. Please try again.', 'error');
    }
}

// ==============================================================================
// JOB PORTAL FUNCTIONS
// ==============================================================================

async function loadJobs() {
    console.log('💼 Loading jobs...');
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const response = await fetch('/jobs', {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayJobs(result.jobs);
        } else {
            console.error('Failed to load jobs:', result.message);
        }
    } catch (error) {
        console.error('Jobs loading error:', error);
    }
}

function displayJobs(jobs) {
    const jobListings = document.getElementById('job-listings');
    if (!jobListings) return;
    
    if (!jobs || jobs.length === 0) {
        jobListings.innerHTML = `
            <div style="text-align: center; padding: 50px; color: #7f8c8d;">
                <div style="font-size: 4rem; margin-bottom: 20px;">💼</div>
                <h3>No jobs found</h3>
                <p>Check back later for new opportunities!</p>
            </div>
        `;
        return;
    }
    
    jobListings.innerHTML = jobs.map(job => `
        <div class="job-card">
            <div class="job-header">
                <div>
                    <div class="job-title">${job.title}</div>
                    <div class="company-name">${job.company}</div>
                </div>
                <div class="job-salary" style="font-weight: 600; color: #4fc3f7;">${job.salary}</div>
            </div>
            <div class="job-meta">
                <span>📍 ${job.location}</span>
                <span>⏰ Posted ${formatDate(job.posted_at)}</span>
                <span>👤 By ${job.posted_by}</span>
            </div>
            <div class="job-description" style="margin: 15px 0;">
                ${job.description}
            </div>
            <div class="job-skills">
                ${job.skills.map(skill => `<span class="skill-tag">${skill}</span>`).join('')}
            </div>
            <div class="job-actions">
                <button class="apply-btn" onclick="applyToJob('${job.id}')">Apply Now</button>
                <button class="save-btn" onclick="saveJob('${job.id}')">Save Job</button>
            </div>
        </div>
    `).join('');
}

async function searchJobs() {
    const searchTerm = document.getElementById('job-search')?.value?.trim();
    const location = document.getElementById('location-filter')?.value;
    const salary = document.getElementById('salary-filter')?.value;
    
    console.log('🔍 Searching jobs:', { searchTerm, location, salary });
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const params = new URLSearchParams();
        if (searchTerm) params.append('search', searchTerm);
        if (location) params.append('location', location);
        if (salary) params.append('salary', salary);
        
        const response = await fetch(`/jobs?${params.toString()}`, {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayJobs(result.jobs);
        }
    } catch (error) {
        console.error('Job search error:', error);
    }
}

function applyToJob(jobId) {
    showNotification('Application submitted successfully!', 'success');
    console.log('📝 Applied to job:', jobId);
}

function saveJob(jobId) {
    showNotification('Job saved to your list!', 'success');
    console.log('💾 Saved job:', jobId);
}

// ==============================================================================
// ALUMNI NETWORK FUNCTIONS
// ==============================================================================

async function loadAlumni() {
    console.log('👥 Loading alumni...');
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const response = await fetch('/alumni', {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayAlumni(result.alumni);
        } else {
            console.error('Failed to load alumni:', result.message);
        }
    } catch (error) {
        console.error('Alumni loading error:', error);
    }
}

function displayAlumni(alumni) {
    const alumniGrid = document.getElementById('alumni-grid');
    if (!alumniGrid) return;
    
    if (!alumni || alumni.length === 0) {
        alumniGrid.innerHTML = `
            <div style="text-align: center; padding: 50px; color: #7f8c8d; grid-column: 1 / -1;">
                <div style="font-size: 4rem; margin-bottom: 20px;">👥</div>
                <h3>No alumni found</h3>
                <p>Try adjusting your search filters!</p>
            </div>
        `;
        return;
    }
    
    alumniGrid.innerHTML = alumni.map(alumnus => `
        <div class="alumni-card">
            <div class="alumni-avatar">${getInitials(alumnus.username)}</div>
            <div class="alumni-name">${alumnus.username}</div>
            <div class="alumni-position">${alumnus.position || 'Alumni Member'}</div>
            <div class="alumni-company" style="color: #7f8c8d; font-size: 0.9rem; margin-bottom: 5px;">
                ${alumnus.company || 'No company listed'}
            </div>
            <div class="alumni-batch" style="color: #4fc3f7; font-size: 0.9rem; margin-bottom: 15px;">
                ${alumnus.batch ? `Batch ${alumnus.batch}` : 'Batch not specified'}
            </div>
            <div class="alumni-location" style="color: #7f8c8d; font-size: 0.8rem; margin-bottom: 15px;">
                📍 ${alumnus.location || alumnus.chapter || 'Location not specified'}
            </div>
            <button class="connect-btn" onclick="connectWithAlumni('${alumnus.id}')">Connect</button>
        </div>
    `).join('');
}

async function searchAlumni() {
    const searchTerm = document.getElementById('alumni-search')?.value?.trim();
    const batch = document.getElementById('batch-filter')?.value;
    const industry = document.getElementById('industry-filter')?.value;
    
    console.log('🔍 Searching alumni:', { searchTerm, batch, industry });
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const params = new URLSearchParams();
        if (searchTerm) params.append('search', searchTerm);
        if (batch) params.append('batch', batch);
        if (industry) params.append('industry', industry);
        
        const response = await fetch(`/alumni?${params.toString()}`, {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayAlumni(result.alumni);
        }
    } catch (error) {
        console.error('Alumni search error:', error);
    }
}

function connectWithAlumni(alumniId) {
    showNotification('Connection request sent!', 'success');
    console.log('🤝 Connected with alumni:', alumniId);
}

// ==============================================================================
// BUSINESS DIRECTORY FUNCTIONS
// ==============================================================================

async function loadBusinesses() {
    console.log('🏢 Loading businesses...');
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const response = await fetch('/businesses', {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayBusinesses(result.businesses);
        } else {
            console.error('Failed to load businesses:', result.message);
        }
    } catch (error) {
        console.error('Businesses loading error:', error);
    }
}

function displayBusinesses(businesses) {
    const businessGrid = document.getElementById('business-grid');
    if (!businessGrid) return;
    
    if (!businesses || businesses.length === 0) {
        businessGrid.innerHTML = `
            <div style="text-align: center; padding: 50px; color: #7f8c8d; grid-column: 1 / -1;">
                <div style="font-size: 4rem; margin-bottom: 20px;">🏢</div>
                <h3>No businesses found</h3>
                <p>Be the first to list your business!</p>
            </div>
        `;
        return;
    }
    
    businessGrid.innerHTML = businesses.map(business => `
        <div class="business-card">
            <div class="business-header">
                <div class="business-logo">${getInitials(business.name)}</div>
                <div>
                    <div class="business-name">${business.name}</div>
                    <div class="business-industry">${business.industry}</div>
                </div>
            </div>
            <div class="business-details">
                <div class="business-detail">
                    <span class="icon">👤</span>
                    <span>${business.owner_name} (Batch ${business.batch_year})</span>
                </div>
                <div class="business-detail">
                    <span class="icon">📍</span>
                    <span>${business.location}</span>
                </div>
                ${business.website ? `
                <div class="business-detail">
                    <span class="icon">🌐</span>
                    <span>${business.website}</span>
                </div>
                ` : ''}
            </div>
            <div class="business-description" style="margin: 15px 0; color: #5a6c7d; font-size: 0.9rem;">
                ${business.description}
            </div>
            <div class="business-actions">
                <button class="contact-btn" onclick="contactBusiness('${business.id}')">Contact</button>
                ${business.website ? `<button class="visit-btn" onclick="visitWebsite('${business.website}')">Visit Website</button>` : ''}
            </div>
        </div>
    `).join('');
}

async function searchBusinesses() {
    const searchTerm = document.getElementById('business-search')?.value?.trim();
    const industry = document.getElementById('business-industry-filter')?.value;
    const location = document.getElementById('business-location-filter')?.value;
    
    console.log('🔍 Searching businesses:', { searchTerm, industry, location });
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const params = new URLSearchParams();
        if (searchTerm) params.append('search', searchTerm);
        if (industry) params.append('industry', industry);
        if (location) params.append('location', location);
        
        const response = await fetch(`/businesses?${params.toString()}`, {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayBusinesses(result.businesses);
        }
    } catch (error) {
        console.error('Business search error:', error);
    }
}

function contactBusiness(businessId) {
    showNotification('Contact information sent!', 'success');
    console.log('📞 Contacted business:', businessId);
}

function visitWebsite(url) {
    window.open(url, '_blank');
}

// ==============================================================================
// CHAPTERS FUNCTIONS
// ==============================================================================

async function loadChapters() {
    console.log('🏛️ Loading chapters...');
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const response = await fetch('/chapters', {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayChapters(result.chapters);
        } else {
            console.error('Failed to load chapters:', result.message);
        }
    } catch (error) {
        console.error('Chapters loading error:', error);
    }
}

function displayChapters(chapters) {
    const chapterGrid = document.getElementById('chapter-grid');
    if (!chapterGrid) return;
    
    if (!chapters || chapters.length === 0) {
        chapterGrid.innerHTML = `
            <div style="text-align: center; padding: 50px; color: #7f8c8d; grid-column: 1 / -1;">
                <div style="font-size: 4rem; margin-bottom: 20px;">🏛️</div>
                <h3>No chapters found</h3>
                <p>Chapters are being organized in your area!</p>
            </div>
        `;
        return;
    }
    
    chapterGrid.innerHTML = chapters.map(chapter => `
        <div class="chapter-card">
            <div class="chapter-flag">🏛️</div>
            <div class="chapter-name">${chapter.name}</div>
            <div class="chapter-location" style="color: #7f8c8d; margin-bottom: 20px;">${chapter.location}</div>
            <div class="chapter-stats">
                <div class="chapter-stat">
                    <span class="chapter-stat-number">${chapter.members}</span>
                    <span class="chapter-stat-label">Members</span>
                </div>
                <div class="chapter-stat">
                    <span class="chapter-stat-number">${chapter.events}</span>
                    <span class="chapter-stat-label">Events</span>
                </div>
                <div class="chapter-stat">
                    <span class="chapter-stat-number">${chapter.businesses}</span>
                    <span class="chapter-stat-label">Businesses</span>
                </div>
            </div>
            <div class="chapter-description" style="margin: 15px 0; color: #5a6c7d; font-size: 0.9rem;">
                ${chapter.description}
            </div>
            <button class="join-chapter-btn" onclick="joinChapter('${chapter.id}')">Join Chapter</button>
        </div>
    `).join('');
}

function joinChapter(chapterId) {
    showNotification('Joined chapter successfully!', 'success');
    console.log('🏛️ Joined chapter:', chapterId);
}

// ==============================================================================
// EVENTS FUNCTIONS
// ==============================================================================

async function loadEvents() {
    console.log('📅 Loading events...');
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const response = await fetch('/events', {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayEvents(result.events);
        } else {
            console.error('Failed to load events:', result.message);
        }
    } catch (error) {
        console.error('Events loading error:', error);
    }
}

function displayEvents(events) {
    const eventsList = document.getElementById('events-list');
    if (!eventsList) return;
    
    if (!events || events.length === 0) {
        eventsList.innerHTML = `
            <div style="text-align: center; padding: 50px; color: #7f8c8d;">
                <div style="font-size: 4rem; margin-bottom: 20px;">📅</div>
                <h3>No events scheduled</h3>
                <p>Check back later for upcoming events!</p>
            </div>
        `;
        return;
    }
    
    eventsList.innerHTML = events.map(event => `
        <div class="event-item">
            <div class="event-date">
                <span class="day">${formatEventDay(event.date)}</span>
                <span class="month">${formatEventMonth(event.date)}</span>
            </div>
            <div class="event-details">
                <h4>${event.title}</h4>
                <p>${event.description}</p>
                <div style="color: #7f8c8d; font-size: 0.9rem; margin-top: 5px;">
                    📍 ${event.location}
                </div>
            </div>
            <div class="event-actions" style="margin-left: auto;">
                <button class="search-btn" onclick="registerForEvent('${event.id}')" style="padding: 8px 15px;">Register</button>
            </div>
        </div>
    `).join('');
}

function registerForEvent(eventId) {
    showNotification('Registered for event successfully!', 'success');
    console.log('📅 Registered for event:', eventId);
}

// ==============================================================================
// DASHBOARD STATS
// ==============================================================================

async function loadDashboardStats() {
    console.log('📊 Loading dashboard stats...');
    
    const token = localStorage.getItem('alumni_token');
    if (!token) return;
    
    try {
        const response = await fetch('/dashboard/stats', {
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            updateDashboardStats(result.stats);
        } else {
            console.error('Failed to load dashboard stats:', result.message);
        }
    } catch (error) {
        console.error('Dashboard stats loading error:', error);
    }
}

function updateDashboardStats(stats) {
    // Update stats if elements exist
    const statElements = {
        'total-alumni': stats.total_alumni,
        'total-jobs': stats.total_jobs,
        'total-businesses': stats.total_businesses,
        'total-events': stats.total_events,
        'user-connections': stats.user_connections,
        'job-matches': stats.job_matches,
        'applications': stats.applications
    };
    
    Object.entries(statElements).forEach(([elementId, value]) => {
        const element = document.getElementById(elementId);
        if (element && value !== undefined) {
            element.textContent = value;
        }
    });
    
    console.log('✅ Dashboard stats updated');
}

// ==============================================================================
// BATCH DIRECTORY FUNCTIONS
// ==============================================================================

function loadBatchAlumni() {
    const selectedBatch = document.getElementById('batch-year-filter')?.value;
    if (!selectedBatch) {
        showNotification('Please select a batch year', 'error');
        return;
    }
    
    console.log('🎓 Loading batch alumni for:', selectedBatch);
    
    const batchContent = document.getElementById('batch-content');
    if (!batchContent) return;
    
    // Mock data for batch alumni
    const batchAlumni = [
        {
            id: '1',
            username: 'John Doe',
            position: 'Software Engineer',
            company: 'Google',
            location: 'San Francisco, CA'
        },
        {
            id: '2',
            username: 'Jane Smith',
            position: 'Product Manager',
            company: 'Microsoft',
            location: 'Seattle, WA'
        }
    ];
    
    batchContent.innerHTML = `
        <div class="batch-header">
            <div class="batch-year">Batch ${selectedBatch}</div>
            <div class="batch-count">${batchAlumni.length} alumni found</div>
        </div>
        <div class="alumni-grid">
            ${batchAlumni.map(alumnus => `
                <div class="alumni-card">
                    <div class="alumni-avatar">${getInitials(alumnus.username)}</div>
                    <div class="alumni-name">${alumnus.username}</div>
                    <div class="alumni-position">${alumnus.position}</div>
                    <div class="alumni-company" style="color: #7f8c8d; font-size: 0.9rem; margin-bottom: 5px;">
                        ${alumnus.company}
                    </div>
                    <div class="alumni-location" style="color: #7f8c8d; font-size: 0.8rem; margin-bottom: 15px;">
                        📍 ${alumnus.location}
                    </div>
                    <button class="connect-btn" onclick="connectWithAlumni('${alumnus.id}')">Connect</button>
                </div>
            `).join('')}
        </div>
    `;
}

// ==============================================================================
// UTILITY FUNCTIONS
// ==============================================================================

function getInitials(name) {
    if (!name) return 'AN';
    return name.split(' ').map(n => n[0]).join('').toUpperCase().substring(0, 2);
}

function formatDate(dateString) {
    try {
        const date = new Date(dateString);
        const now = new Date();
        const diffTime = Math.abs(now - date);
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
        
        if (diffDays === 1) return 'yesterday';
        if (diffDays < 7) return `${diffDays} days ago`;
        if (diffDays < 30) return `${Math.ceil(diffDays / 7)} weeks ago`;
        return `${Math.ceil(diffDays / 30)} months ago`;
    } catch (error) {
        return 'recently';
    }
}

function formatEventDay(dateString) {
    try {
        const date = new Date(dateString);
        return date.getDate().toString().padStart(2, '0');
    } catch (error) {
        return '15';
    }
}

function formatEventMonth(dateString) {
    try {
        const date = new Date(dateString);
        const months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 
                       'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
        return months[date.getMonth()];
    } catch (error) {
        return 'AUG';
    }
}

function showNotification(message, type = 'success') {
    // Remove existing notifications
    const existingNotifications = document.querySelectorAll('.notification');
    existingNotifications.forEach(notification => notification.remove());
    
    // Create new notification
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// ==============================================================================
// INITIALIZATION
// ==============================================================================

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    console.log('📊 Dashboard system initialized');
    
    // Load initial dashboard data
    if (currentSection === 'dashboard') {
        loadDashboardStats();
    }
});

// Make functions globally available
window.showSection = showSection;
window.updateProfile = updateProfile;
window.searchJobs = searchJobs;
window.searchAlumni = searchAlumni;
window.searchBusinesses = searchBusinesses;
window.loadBatchAlumni = loadBatchAlumni;
window.applyToJob = applyToJob;
window.saveJob = saveJob;
window.connectWithAlumni = connectWithAlumni;
window.contactBusiness = contactBusiness;
window.visitWebsite = visitWebsite;
window.joinChapter = joinChapter;
window.registerForEvent = registerForEvent;

console.log('✅ Dashboard.js loaded successfully');