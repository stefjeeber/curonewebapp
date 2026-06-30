// Main JavaScript for CyberLearn

document.addEventListener('DOMContentLoaded', function() {
    // Handle course card clicks
    const courseCards = document.querySelectorAll('.course-card');
    
    courseCards.forEach(card => {
        card.addEventListener('click', function() {
            const courseId = parseInt(this.getAttribute('data-id'));
            const cardType = this.getAttribute('data-type');
            
            // Check if it's a quiz
            if (cardType === 'quiz') {
                window.location.href = `/quiz/${courseId}?q=1`;
                return;
            }
            
            // Navigate to appropriate page based on course ID
            if (courseId >= 11) {
                // Video courses (IDs 11-20)
                window.location.href = `/videos/${courseId}`;
            } else {
                // Card-based courses (IDs 1-10)
                window.location.href = `/courses/${courseId}`;
            }
        });
        
        // Add keyboard accessibility
        card.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                this.click();
            }
        });
        
        // Make cards focusable
        card.setAttribute('tabindex', '0');
        card.setAttribute('role', 'button');
        card.setAttribute('aria-label', `View course: ${card.querySelector('.course-title').textContent}`);
    });
    
    // Add smooth scrolling for any anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Add loading animation for course cards
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    // Initially hide cards and animate them in
    courseCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = `opacity 0.6s ease ${index * 0.1}s, transform 0.6s ease ${index * 0.1}s`;
        observer.observe(card);
    });
});
