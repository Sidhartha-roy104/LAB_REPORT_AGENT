function renderSidebar() {

    const sidebar = document.getElementById("sidebar-root");
    if (!sidebar) return;

    // Safely detect current page
    const path = window.location.pathname;
    const currentPage = path ? path.split("/").pop() : "";

    sidebar.innerHTML = `
        <div class="sidebar-header">
            <h2>Health AI</h2>
        </div>

        <ul class="sidebar-menu">
            <li class="${currentPage === 'dashboard-overview.html' ? 'active' : ''}">
                <a href="dashboard-overview.html">Overview</a>
            </li>

            <li class="${currentPage === 'dashboard-upload.html' ? 'active' : ''}">
                <a href="dashboard-upload.html">Upload</a>
            </li>

            <li class="${currentPage === 'dashboard-analysis.html' ? 'active' : ''}">
                <a href="dashboard-analysis.html">Analysis</a>
            </li>

            <li class="${currentPage === 'dashboard-trends.html' ? 'active' : ''}">
                <a href="dashboard-trends.html">Trends</a>
            </li>

            <li class="${currentPage === 'dashboard-history.html' ? 'active' : ''}">
                <a href="dashboard-history.html">History</a>
            </li>

            <li>
                <a href="#" onclick="logout()">Logout</a>
            </li>
        </ul>
    `;
}

function logout() {
    if (typeof Session !== "undefined") {
        Session.clear();
    }
    window.location.href = "login.html";
}