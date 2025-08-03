document.addEventListener('DOMContentLoaded', () => {
    // Modal handling
    const loginModal = document.getElementById('login-modal');
    const registerModal = document.getElementById('register-modal');
    const loginLink = document.querySelector('a[href="#login-modal"]');
    const registerLink = document.querySelector('a[href="#register-modal"]');
    const closes = document.querySelectorAll('.close');

    loginLink.addEventListener('click', () => {
        loginModal.style.display = 'block';
    });

    registerLink.addEventListener('click', () => {
        registerModal.style.display = 'block';
    });

    closes.forEach(close => {
        close.addEventListener('click', () => {
            loginModal.style.display = 'none';
            registerModal.style.display = 'none';
        });
    });

    window.addEventListener('click', (e) => {
        if (e.target === loginModal) loginModal.style.display = 'none';
        if (e.target === registerModal) registerModal.style.display = 'none';
    });
});