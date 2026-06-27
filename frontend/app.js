document.addEventListener('DOMContentLoaded', () => {
    const loginSection = document.getElementById('loginSection');
    const searchSection = document.getElementById('searchSection');
    const logoutBtn = document.getElementById('logoutBtn');
    const loginBtn = document.getElementById('loginBtn');
    const usernameInput = document.getElementById('usernameInput');
    const passwordInput = document.getElementById('passwordInput');
    const loginStatusMessage = document.getElementById('loginStatusMessage');

    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const resultsGrid = document.getElementById('resultsGrid');
    const statusMessage = document.getElementById('statusMessage');
    const template = document.getElementById('productTemplate');

    let jwtToken = localStorage.getItem('token');

    const checkAuth = () => {
        if (jwtToken) {
            loginSection.style.display = 'none';
            searchSection.style.display = 'block';
            logoutBtn.style.display = 'inline-block';
        } else {
            loginSection.style.display = 'block';
            searchSection.style.display = 'none';
            logoutBtn.style.display = 'none';
            resultsGrid.innerHTML = '';
            statusMessage.textContent = '';
        }
    };

    checkAuth();

    loginBtn.addEventListener('click', async () => {
        const username = usernameInput.value.trim();
        const password = passwordInput.value;
        if (!username || !password) {
            loginStatusMessage.textContent = 'Please enter username and password.';
            return;
        }

        loginStatusMessage.textContent = 'Logging in...';

        try {
            const response = await fetch('http://localhost:8000/api/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });

            const data = await response.json();
            if (response.ok) {
                jwtToken = data.token;
                localStorage.setItem('token', jwtToken);
                loginStatusMessage.textContent = '';
                usernameInput.value = '';
                passwordInput.value = '';
                checkAuth();
            } else {
                loginStatusMessage.textContent = 'Login failed. Check credentials.';
            }
        } catch (err) {
            loginStatusMessage.textContent = 'Connection error.';
        }
    });

    logoutBtn.addEventListener('click', async () => {
        if (jwtToken) {
            try {
                await fetch('http://localhost:8000/api/auth/logout', {
                    method: 'POST',
                    headers: { 'Authorization': `Bearer ${jwtToken}` }
                });
            } catch(e) {}
        }
        jwtToken = null;
        localStorage.removeItem('token');
        checkAuth();
    });

    const search = async () => {
        const query = searchInput.value.trim();
        if (!query) {
            resultsGrid.innerHTML = '';
            statusMessage.textContent = 'Please enter a search term.';
            return;
        }

        statusMessage.textContent = 'Searching intelligently...';
        resultsGrid.innerHTML = '';

        try {
            const response = await fetch(`http://localhost:8000/api/products/search?q=${encodeURIComponent(query)}`, {
                headers: {
                    'Authorization': `Bearer ${jwtToken}`
                }
            });
            
            if (!response.ok) {
                if (response.status === 401) {
                    statusMessage.textContent = 'Error: Unauthorized. Please log in again.';
                    logoutBtn.click();
                } else {
                    statusMessage.textContent = 'An error occurred while searching.';
                }
                return;
            }

            const data = await response.json();
            
            if (data.results.length === 0) {
                statusMessage.textContent = `No results found for "${query}"`;
                return;
            }

            statusMessage.textContent = `Showing top ${data.results.length} results of ${data.total_results}`;
            
            data.results.forEach(product => {
                const clone = template.content.cloneNode(true);
                const card = clone.querySelector('.product-card');
                
                let tier = 3;
                if (product.relevance_score >= 0.8) tier = 1;
                else if (product.relevance_score >= 0.4) tier = 2;
                
                card.dataset.tier = tier;
                
                let tierLabel = 'Tier 3';
                if (tier === 1) tierLabel = 'Tier 1 - High Match';
                if (tier === 2) tierLabel = 'Tier 2 - Good Match';
                
                clone.querySelector('.tier-badge').textContent = tierLabel;
                clone.querySelector('.product-name').textContent = product.product_name;
                clone.querySelector('.product-category').textContent = product.category;
                clone.querySelector('.product-desc').textContent = product.product_description;
                
                const tagsContainer = clone.querySelector('.product-tags');
                const qLower = query.toLowerCase();
                
                product.tags.forEach(tag => {
                    const t = document.createElement('span');
                    t.className = 'tag';
                    if (tag.toLowerCase().includes(qLower)) {
                        t.classList.add('match');
                    }
                    t.textContent = tag;
                    tagsContainer.appendChild(t);
                });
                
                clone.querySelector('.reason').textContent = product.rank_reason + ` (Score: ${product.relevance_score})`;
                
                resultsGrid.appendChild(clone);
            });
        } catch (err) {
            console.error(err);
            statusMessage.textContent = 'Failed to connect to the server.';
        }
    };

    searchBtn.addEventListener('click', search);
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') search();
    });
});
