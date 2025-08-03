// Backend API configuration
const API_BASE_URL = 'http://127.0.0.1:5000';

// Global variables
window.currentUser = null;

// Modal functions
function showLoginModal() {
    const modal = document.getElementById('login-modal');
    if (modal) {
        modal.style.display = 'flex';
        clearError('login-error');
        
        // Focus on the first input
        const firstInput = modal.querySelector('input');
        if (firstInput) {
            setTimeout(() => firstInput.focus(), 100);
        }
    }
}

function showRegisterModal() {
    const modal = document.getElementById('register-modal');
    if (modal) {
        modal.style.display = 'flex';
        clearError('register-error');
        clearSuccess('register-success');
        initializePasswordStrengthCheck();
        
        // Focus on the first input
        const firstInput = modal.querySelector('input');
        if (firstInput) {
            setTimeout(() => firstInput.focus(), 100);
        }
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'none';
        clearError(modalId.replace('-modal', '-error'));
        clearSuccess(modalId.replace('-modal', '-success'));
        
        // Clear form inputs
        const inputs = modal.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            if (input.type !== 'submit' && input.type !== 'button') {
                input.value = '';
            }
        });
        
        // Reset password strength indicator
        resetPasswordStrength();
    }
}

function switchModal(fromModalId, toModalId) {
    closeModal(fromModalId);
    setTimeout(() => {
        if (toModalId === 'login-modal') {
            showLoginModal();
        } else if (toModalId === 'register-modal') {
            showRegisterModal();
        }
    }, 150);
}

// Error and success message functions
function clearError(errorId) {
    const errorDiv = document.getElementById(errorId);
    if (errorDiv) {
        errorDiv.style.display = 'none';
        errorDiv.textContent = '';
    }
}

function showError(errorId, message) {
    const errorDiv = document.getElementById(errorId);
    if (errorDiv) {
        errorDiv.textContent = message;
        errorDiv.style.display = 'block';
        errorDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
}

function clearSuccess(successId) {
    const successDiv = document.getElementById(successId);
    if (successDiv) {
        successDiv.style.display = 'none';
        successDiv.textContent = '';
    }
}

function showSuccess(successId, message) {
    const successDiv = document.getElementById(successId);
    if (successDiv) {
        successDiv.textContent = message;
        successDiv.style.display = 'block';
        setTimeout(() => {
            successDiv.style.display = 'none';
        }, 5000);
    }
}

// Password strength functions
function initializePasswordStrengthCheck() {
    const passwordInput = document.getElementById('register-password');
    if (passwordInput) {
        passwordInput.removeEventListener('input', updatePasswordStrength);
        passwordInput.addEventListener('input', updatePasswordStrength);
    }
}

function resetPasswordStrength() {
    const strengthFill = document.getElementById('strength-fill');
    const strengthText = document.getElementById('strength-text');
    
    if (strengthFill) {
        strengthFill.style.width = '0%';
        strengthFill.style.backgroundColor = '#ff4d4d';
    }
    
    if (strengthText) {
        strengthText.textContent = 'Password Strength';
    }
    
    // Reset requirement indicators
    const requirements = ['req-length', 'req-upper', 'req-lower', 'req-number', 'req-special'];
    requirements.forEach(reqId => {
        const element = document.getElementById(reqId);
        if (element) {
            element.classList.remove('met');
        }
    });
}

function updatePasswordStrength() {
    const password = document.getElementById('register-password').value;
    const strengthFill = document.getElementById('strength-fill');
    const strengthText = document.getElementById('strength-text');

    if (!strengthFill || !strengthText) return;

    let strength = 0;
    const requirements = {
        length: { met: password.length >= 8, element: document.getElementById('req-length') },
        upper: { met: /[A-Z]/.test(password), element: document.getElementById('req-upper') },
        lower: { met: /[a-z]/.test(password), element: document.getElementById('req-lower') },
        number: { met: /\d/.test(password), element: document.getElementById('req-number') },
        special: { met: /[^A-Za-z0-9]/.test(password), element: document.getElementById('req-special') }
    };

    Object.entries(requirements).forEach(([key, req]) => {
        if (req.element) {
            req.element.classList.toggle('met', req.met);
            if (req.met) strength++;
        }
    });

    strengthFill.style.width = `${(strength / 5) * 100}%`;
    strengthFill.style.backgroundColor = getStrengthColor(strength);
    strengthText.textContent = getStrengthText(strength);
}

function getStrengthColor(strength) {
    const colors = ['#ff4d4d', '#ff9966', '#ffcc00', '#99cc33', '#33cc33'];
    return colors[strength - 1] || '#ff4d4d';
}

function getStrengthText(strength) {
    const texts = ['Very Weak', 'Weak', 'Moderate', 'Strong', 'Very Strong'];
    return `Strength: ${texts[strength - 1] || 'Very Weak'}`;
}

// Registration handler - UPDATED to collect all form fields
async function handleRegister() {
    console.log('🚀 Registration started...');

    const formData = {
        username: document.getElementById('register-username')?.value?.trim(),
        email: document.getElementById('register-email')?.value?.trim(),
        password: document.getElementById('register-password')?.value,
        confirmPassword: document.getElementById('register-confirm-password')?.value,
        batch: document.getElementById('register-batch')?.value ? parseInt(document.getElementById('register-batch').value) : null,
        chapter: document.getElementById('register-chapter')?.value,
        position: document.getElementById('register-position')?.value?.trim(),
        company: document.getElementById('register-company')?.value?.trim(),
        industry: document.getElementById('register-industry')?.value
    };

    clearError('register-error');
    clearSuccess('register-success');

    // Validation - UPDATED to require chapter
    if (!formData.username || !formData.email || !formData.password || !formData.confirmPassword || !formData.chapter) {
        showError('register-error', 'Please fill in all required fields including chapter selection.');
        return;
    }

    if (formData.password !== formData.confirmPassword) {
        showError('register-error', 'Passwords do not match.');
        return;
    }

    if (formData.password.length < 8) {
        showError('register-error', 'Password must be at least 8 characters long.');
        return;
    }

    if (!formData.email.includes('@')) {
        showError('register-error', 'Please enter a valid email address.');
        return;
    }

    try {
        console.log('📤 Sending registration data...');
        
        // Remove confirmPassword before sending to backend
        const { confirmPassword, ...dataToSend } = formData;
        
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: "POST",
            headers: { 
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            body: JSON.stringify(dataToSend)
        });

        console.log('📥 Response status:', response.status);
        
        const result = await response.json();
        console.log('📋 Response data:', result);

        if (response.ok && result.success) {
            console.log('✅ Registration successful!');
            
            showSuccess('register-success', result.message || 'Registration successful!');
            
            // Clear form - UPDATED to clear all fields
            document.getElementById('register-username').value = '';
            document.getElementById('register-email').value = '';
            document.getElementById('register-password').value = '';
            document.getElementById('register-confirm-password').value = '';
            document.getElementById('register-batch').value = '';
            document.getElementById('register-chapter').value = '';
            document.getElementById('register-position').value = '';
            document.getElementById('register-company').value = '';
            document.getElementById('register-industry').value = '';
            resetPasswordStrength();
            
            // Auto-switch to login modal after 2 seconds
            setTimeout(() => {
                closeModal('register-modal');
                showLoginModal();
                
                // Pre-fill email in login form
                const loginEmailField = document.getElementById('login-username');
                if (loginEmailField) {
                    loginEmailField.value = formData.email;
                }
            }, 2000);
            
        } else {
            console.log('❌ Registration failed:', result.message);
            showError('register-error', result.message || "Registration failed.");
        }

    } catch (error) {
        console.error('💥 Registration error:', error);
        showError('register-error', "Connection failed. Please check if the server is running.");
    }
}

// Login handler - FIXED to support both email and username
async function handleLogin() {
    console.log('🔐 Login started...');

    const emailOrUsername = document.getElementById('login-username')?.value?.trim();
    const password = document.getElementById('login-password')?.value;

    clearError('login-error');

    if (!emailOrUsername || !password) {
        showError('login-error', 'Please fill in all fields.');
        return;
    }

    try {
        console.log('📤 Sending login request...');
        
        // Send as 'email' but backend will handle both email and username
        const loginData = {
            email: emailOrUsername,  // Backend will check both email and username
            password: password
        };
        
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: "POST",
            headers: { 
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            body: JSON.stringify(loginData)
        });

        const result = await response.json();
        console.log('📥 Login response:', result);

        if (response.ok && result.success) {
            console.log('✅ Login successful!');
            
            closeModal('login-modal');
            
            // Store user data for session persistence
            if (result.token) {
                localStorage.setItem("alumni_token", result.token);
            }
            if (result.user) {
                localStorage.setItem("alumni_user", JSON.stringify(result.user));
                window.currentUser = result.user;
            }

            // Show success message
            console.log('🎉 Welcome back!');
            
            // Transition to dashboard
            showDashboard(result.user);
            
        } else {
            console.log('❌ Login failed:', result.message);
            showError('login-error', result.message || "Login failed.");
        }

    } catch (error) {
        console.error('💥 Login error:', error);
        showError('login-error', "Connection failed. Please check if the server is running.");
    }
}

// Function to show dashboard after successful login
function showDashboard(user) {
    console.log('📊 Showing dashboard for user:', user);
    
    // Hide hero section and show dashboard
    const heroSection = document.getElementById('hero-section');
    const dashboardContainer = document.getElementById('dashboard-container');
    
    if (heroSection) {
        heroSection.style.display = 'none';
    }
    if (dashboardContainer) {
        dashboardContainer.style.display = 'flex';
    }
    
    // Update UI with user data
    updateUIForLoggedInUser(user);
    
    // Show welcome message
    setTimeout(() => {
        console.log(`🎊 Welcome to the dashboard, ${user.username}!`);
    }, 500);
}

// Function to update UI after successful login - UPDATED to include new fields
function updateUIForLoggedInUser(user) {
    console.log('🔄 Updating UI for user:', user);
    
    // Update welcome message
    const welcomeText = document.getElementById('dashboard-welcome');
    if (welcomeText) {
        welcomeText.textContent = `Welcome back, ${user.username}!`;
    }
    
    // Update user info in top bar
    const userName = document.getElementById('user-name');
    const userPosition = document.getElementById('user-position');
    const userAvatar = document.getElementById('user-avatar');
    
    if (userName) userName.textContent = user.username;
    if (userPosition) {
        userPosition.textContent = user.batch ? `Batch ${user.batch}` : 'Alumni Member';
    }
    if (userAvatar) {
        const initials = user.username.split(' ').map(n => n[0]).join('').toUpperCase().substring(0, 2);
        userAvatar.textContent = initials;
    }
    
    // Update profile section - UPDATED to include new fields
    const profileName = document.getElementById('profile-name');
    const profileEmail = document.getElementById('profile-email');
    const profileBatch = document.getElementById('profile-batch');
    const profilePosition = document.getElementById('profile-position');
    const profileCompany = document.getElementById('profile-company');
    const profileAvatar = document.getElementById('profile-avatar');
    
    if (profileName) profileName.value = user.username;
    if (profileEmail) profileEmail.value = user.email;
    if (profileBatch) profileBatch.value = user.batch || '';
    if (profilePosition) profilePosition.value = user.position || '';
    if (profileCompany) profileCompany.value = user.company || '';
    if (profileAvatar) {
        const initials = user.username.split(' ').map(n => n[0]).join('').toUpperCase().substring(0, 2);
        profileAvatar.textContent = initials;
    }
    
    console.log('✅ UI updated successfully');
}

// Logout function
function handleLogout() {
    console.log('🚪 Logging out...');
    
    localStorage.removeItem("alumni_token");
    localStorage.removeItem("alumni_user");
    window.currentUser = null;
    
    // Show hero section and hide dashboard
    const heroSection = document.getElementById('hero-section');
    const dashboardContainer = document.getElementById('dashboard-container');
    
    if (heroSection) heroSection.style.display = 'block';
    if (dashboardContainer) dashboardContainer.style.display = 'none';
    
    console.log('✅ Logged out successfully');
}

// Check if user is already logged in on page load
function checkExistingLogin() {
    const token = localStorage.getItem("alumni_token");
    const userData = localStorage.getItem("alumni_user");
    
    if (token && userData) {
        try {
            const user = JSON.parse(userData);
            window.currentUser = user;
            
            console.log('🔍 Found existing login:', user.email);
            
            // Show dashboard immediately
            showDashboard(user);
            
        } catch (error) {
            console.error('❌ Error parsing stored user data:', error);
            localStorage.removeItem("alumni_token");
            localStorage.removeItem("alumni_user");
        }
    } else {
        console.log('👤 No existing login found');
    }
}

// Initialize authentication
function initAuth() {
    console.log('🔧 Initializing authentication system...');
    
    // Check for existing login first
    checkExistingLogin();
    
    // Fix navbar buttons to open modals instead of going to routes
    const navLoginBtn = document.querySelector('a[href="/auth/login"]');
    if (navLoginBtn) {
        navLoginBtn.addEventListener('click', (e) => {
            e.preventDefault();
            showLoginModal();
        });
        console.log('✅ Login button linked to modal');
    }

    const navRegisterBtn = document.querySelector('a[href="/auth/register"]');
    if (navRegisterBtn) {
        navRegisterBtn.addEventListener('click', (e) => {
            e.preventDefault();
            showRegisterModal();
        });
        console.log('✅ Register button linked to modal');
    }
    
    // Close modals when clicking outside
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                closeModal(modal.id);
            }
        });
    });
    
    // Enter key handling for forms
    const loginModal = document.getElementById('login-modal');
    if (loginModal) {
        loginModal.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                handleLogin();
            }
        });
    }
    
    const registerModal = document.getElementById('register-modal');
    if (registerModal) {
        registerModal.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                handleRegister();
            }
        });
    }
    
    console.log('✅ Authentication system initialized');
}

// Make functions available globally
window.showLoginModal = showLoginModal;
window.showRegisterModal = showRegisterModal;
window.closeModal = closeModal;
window.switchModal = switchModal;
window.handleLogin = handleLogin;
window.handleRegister = handleRegister;
window.handleLogout = handleLogout;
window.updateUIForLoggedInUser = updateUIForLoggedInUser;
window.showDashboard = showDashboard;

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    console.log('📄 DOM loaded, initializing auth...');
    initAuth();
});

console.log('✅ Fixed Auth.js loaded successfully');