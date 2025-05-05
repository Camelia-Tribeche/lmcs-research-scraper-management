document.addEventListener('DOMContentLoaded', function() {
    // Initialize Lucide icons
    lucide.createIcons();
    
    // Mobile menu toggle (for responsive design)
    const setupMobileMenu = () => {
        const mobileMenuButton = document.createElement('button');
        mobileMenuButton.className = 'mobile-menu-button';
        mobileMenuButton.innerHTML = '<i data-lucide="menu"></i>';
        document.querySelector('.header').prepend(mobileMenuButton);
        
        mobileMenuButton.addEventListener('click', () => {
            document.querySelector('.sidebar').classList.toggle('active');
        });
        
        lucide.createIcons();
    };
    
    // Check if mobile view and setup menu
    if (window.innerWidth <= 480) {
        setupMobileMenu();
    }
    
    // Window resize listener
    window.addEventListener('resize', () => {
        if (window.innerWidth <= 480) {
            setupMobileMenu();
        } else {
            const mobileBtn = document.querySelector('.mobile-menu-button');
            if (mobileBtn) mobileBtn.remove();
            document.querySelector('.sidebar').classList.remove('active');
        }
    });
    
    // Active nav item handling
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', function(e) {
            navItems.forEach(i => i.classList.remove('active'));
            this.classList.add('active');
        });
    });
    
    // Notification badge animation
    const notification = document.querySelector('.notification');
    if (notification) {
        notification.addEventListener('click', function() {
            this.querySelector('.notification-badge').style.transform = 'scale(1.1)';
            setTimeout(() => {
                this.querySelector('.notification-badge').style.transform = 'scale(1)';
            }, 300);
        });
    }
    
    // Task button interactions
    const taskButtons = document.querySelectorAll('.task-button');
    taskButtons.forEach(button => {
        button.addEventListener('click', function() {
            const taskItem = this.closest('.task-item');
            taskItem.style.opacity = '0.5';
            setTimeout(() => {
                taskItem.remove();
            }, 300);
        });
    });
    
    // Simulate chart loading
    const chartPlaceholder = document.querySelector('.chart-placeholder');
    if (chartPlaceholder) {
        setTimeout(() => {
            chartPlaceholder.innerHTML = '<p>Graphique chargé</p>';
        }, 1500);
    }
});
