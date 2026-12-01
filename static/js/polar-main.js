/**
 * Integrated Polar Science Outreach & Knowledge Repository
 * Frontend Interactivity, Counter Animations, AJAX Bookmarks & Citations
 */

document.addEventListener('DOMContentLoaded', function () {
    // 1. Initialize Bootstrap Tooltips & Popovers
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // 2. Animated Counter Numbers
    const counters = document.querySelectorAll('.counter-value');
    if (counters.length > 0) {
        const observerOptions = {
            threshold: 0.25
        };

        const counterObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const counter = entry.target;
                    const targetText = counter.getAttribute('data-target');
                    const targetNum = parseFloat(targetText.replace(/[^0-9.]/g, ''));
                    
                    if (!isNaN(targetNum)) {
                        let current = 0;
                        const duration = 1800; // ms
                        const stepTime = 20;
                        const steps = duration / stepTime;
                        const increment = targetNum / steps;

                        const timer = setInterval(() => {
                            current += increment;
                            if (current >= targetNum) {
                                counter.textContent = targetText;
                                clearInterval(timer);
                            } else {
                                if (Number.isInteger(targetNum)) {
                                    counter.textContent = Math.floor(current).toLocaleString();
                                } else {
                                    counter.textContent = current.toFixed(1);
                                }
                            }
                        }, stepTime);
                    }
                    observer.unobserve(counter);
                }
            });
        }, observerOptions);

        counters.forEach(counter => counterObserver.observe(counter));
    }

    // 3. AJAX Bookmark Toggle Helper
    document.querySelectorAll('.btn-bookmark-toggle').forEach(button => {
        button.addEventListener('click', function (e) {
            e.preventDefault();
            const url = this.getAttribute('data-url');
            if (!url) return;

            fetch(url, {
                method: 'GET',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(res => {
                if (res.redirected) {
                    window.location.href = res.url;
                    return null;
                }
                return res.json();
            })
            .then(data => {
                if (data && data.status === 'success') {
                    const icon = this.querySelector('i');
                    if (data.bookmarked) {
                        this.classList.add('bookmarked');
                        if (icon) {
                            icon.classList.remove('bi-bookmark');
                            icon.classList.add('bi-bookmark-check-fill');
                        }
                        showToast('Research Saved', 'Added to your bookmarked research papers.', 'success');
                    } else {
                        this.classList.remove('bookmarked');
                        if (icon) {
                            icon.classList.remove('bi-bookmark-check-fill');
                            icon.classList.add('bi-bookmark');
                        }
                        showToast('Bookmark Removed', 'Removed from your bookmarked items.', 'info');
                    }
                }
            })
            .catch(err => console.error('Bookmark error:', err));
        });
    });

    // 4. Copy to Clipboard Functionality
    window.copyTextToClipboard = function (text, successMessage) {
        if (!navigator.clipboard) {
            const textarea = document.createElement('textarea');
            textarea.value = text;
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand('copy');
            document.body.removeChild(textarea);
            showToast('Copied!', successMessage || 'Text copied to clipboard.', 'success');
            return;
        }
        navigator.clipboard.writeText(text).then(() => {
            showToast('Copied!', successMessage || 'Citation copied to clipboard.', 'success');
        }).catch(err => {
            console.error('Failed to copy: ', err);
        });
    };

    // 5. Lightweight Dynamic Toast Notification
    window.showToast = function (title, message, type = 'info') {
        let container = document.getElementById('polar-toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'polar-toast-container';
            container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
            container.style.zIndex = '1100';
            document.body.appendChild(container);
        }

        const bgClass = type === 'success' ? 'bg-success' : (type === 'danger' ? 'bg-danger' : 'bg-primary');
        const toastEl = document.createElement('div');
        toastEl.className = `toast align-items-center text-white ${bgClass} border-0 shadow-lg`;
        toastEl.setAttribute('role', 'alert');
        toastEl.setAttribute('aria-live', 'assertive');
        toastEl.setAttribute('aria-atomic', 'true');
        toastEl.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">
                    <strong>${title}</strong>: ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        `;
        container.appendChild(toastEl);
        const bsToast = new bootstrap.Toast(toastEl, { delay: 3500 });
        bsToast.show();
        toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
    };
});
