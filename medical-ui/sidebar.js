// function renderSidebar(activePage) {
//     const patient = Session ? Session.get() : null;
//     const name = patient ? patient.name : 'Patient';
//     const pid = patient ? patient.patient_id : '—';
//     const initials = name.split(' ').map(w => w[0]).join('').substring(0, 2).toUpperCase();

//     const nav = [
//         { href: 'dashboard-overview.html', icon: '🏠', label: 'Overview' },
//         { href: 'dashboard-upload.html', icon: '📤', label: 'Upload Report' },
//         { href: 'dashboard-analysis.html', icon: '🧬', label: 'AI Analysis' },
//         { href: 'dashboard-trends.html', icon: '📈', label: 'Trends' },
//         { href: 'dashboard-history.html', icon: '📋', label: 'Medical History' },
//         { href: 'dashboard-export.html', icon: '📄', label: 'Export Report' },
//     ];

//     const links = nav.map(n => `
//     <a href="${n.href}" class="nav-item ${activePage === n.href ? 'active' : ''}">
//       <span>${n.icon}</span> ${n.label}
//     </a>`).join('');

//     document.getElementById('sidebar-root').innerHTML = `
//     <div class="sidebar-brand"><span class="brand-icon">⚕</span> MediVault</div>
//     <div class="patient-mini">
//       <div class="patient-avatar">${initials}</div>
//       <div>
//         <div class="patient-name">${name}</div>
//         <div class="patient-pid">${pid}</div>
//       </div>
//     </div>
//     <nav class="sidebar-nav">${links}</nav>
//     <button class="sidebar-logout" onclick="doLogout()">← Logout</button>
//   `;
// }

// function doLogout() {
//     if (typeof Session !== 'undefined') Session.clear();
//     window.location.href = 'index.html';
// }
function renderSidebar() {

    const sidebar = document.getElementById("sidebar-root");
    if (!sidebar) return;

    const currentPage = window.location.pathname.split("/").pop();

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
    Session.clear();
    window.location.href = "login.html";
}