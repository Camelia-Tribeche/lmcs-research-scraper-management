document.addEventListener("DOMContentLoaded", () => {

 // Initialize Lucide icons when the page loads
 document.addEventListener('DOMContentLoaded', function() {
    lucide.createIcons();
    
    // Mobile menu toggle functionality
    const menuToggle = document.querySelector('.mobile-menu-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (menuToggle && navMenu) {
        menuToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
        });
    }
    
    // FAQ accordion functionality
    const faqItems = document.querySelectorAll('.faq-item');
    
    faqItems.forEach(item => {
        const toggle = item.querySelector('.faq-toggle');
        
        toggle.addEventListener('click', () => {
            // Close all other items
            faqItems.forEach(otherItem => {
                if (otherItem !== item && otherItem.classList.contains('active')) {
                    otherItem.classList.remove('active');
                }
            });
            
            // Toggle current item
            item.classList.toggle('active');
        });
    });
});

    // Initialize Lucide icons
    if (window.lucide) {
        window.lucide.createIcons();
    }

    // Mobile menu toggle functionality
    const menuToggle = document.querySelector('.mobile-menu-toggle');
    const navMenu = document.querySelector('.nav-menu');

    if (menuToggle && navMenu) {
        menuToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
        });
    }

    // Sélectionner les liens de navigation et ajouter la logique de redirection
    const accueilLink = document.querySelector('.nav-menu ul li:nth-child(1) a.nav-link');
    const statistiquesLink = document.querySelector('.nav-menu ul li:nth-child(2) a.nav-link');
    const articlesLink = document.querySelector('.nav-menu ul li:nth-child(3) a.nav-link');
    const aideLink = document.querySelector('.nav-menu ul li:nth-child(4) a.nav-link');
    const chercheursLink = document.querySelector('.nav-menu ul li:nth-child(5) a.nav-link');

    

    // FAQ accordion functionality (conservé de votre code)
    const faqItems = document.querySelectorAll('.faq-item');

    faqItems.forEach(item => {
        const toggle = item.querySelector('.faq-toggle');

        toggle.addEventListener('click', () => {
            faqItems.forEach(otherItem => {
                if (otherItem !== item && otherItem.classList.contains('active')) {
                    otherItem.classList.remove('active');
                }
            });
            item.classList.toggle('active');
        });
    });

    // Initialize Lucide icons (conservé de votre code)
    lucide.createIcons();
});