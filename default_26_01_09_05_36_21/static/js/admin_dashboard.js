document.addEventListener('DOMContentLoaded', () => {
    const user = JSON.parse(atob(localStorage.getItem('token').split('.')[1])).sub;
    if (user.role !== 'admin') window.location.href = '/';

    loadStats();
    setupTabs();
    loadStudentList();

    // Enrollment Form Submission
    document.getElementById('enrollmentForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        
        // Collect courses
        const courses = [];
        document.querySelectorAll('input[name="courses"]:checked').forEach(cb => courses.push(cb.value));
        formData.append('course_ids', courses.join(','));

        const res = await fetch('/api/admin/students', {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` },
            body: formData
        });

        const data = await res.json();
        if (res.ok) {
            alert('Student Enrolled! ID: ' + data.student_id);
            e.target.reset();
            loadStudentList();
        } else {
            alert('Error: ' + data.msg);
        }
    });

    // Search Logic
    document.getElementById('searchInput').addEventListener('input', (e) => {
        searchStudents(e.target.value);
    });
});

async function loadStats() {
    const stats = await apiFetch('/admin/dashboard-stats');
    if (stats) {
        document.getElementById('stat-total-students').innerText = stats.total_students;
        document.getElementById('stat-pending-payments').innerText = stats.pending_payments;
        document.getElementById('stat-revenue').innerText = '₹' + stats.total_revenue.toLocaleString();
    }
}

async function loadStudentList() {
    const students = await apiFetch('/admin/students/search?q=');
    renderStudentTable(students);
}

async function searchStudents(query) {
    const students = await apiFetch(`/admin/students/search?q=${query}`);
    renderStudentTable(students);
}

function renderStudentTable(students) {
    const tbody = document.querySelector('#studentTable tbody');
    tbody.innerHTML = students.map(s => `
        <tr>
            <td>${s.student_id}</td>
            <td>${s.full_name}</td>
            <td><a href="https://wa.me/${s.mobile_number}" target="_blank">${s.mobile_number}</a></td>
            <td>${s.batch_number}</td>
            <td>
                <button class="btn btn-primary" onclick="window.location.href='/student/${s.student_id}'">View</button>
            </td>
        </tr>
    `).join('');
}

function setupTabs() {
    document.querySelectorAll('.tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.add('hidden'));
            
            tab.classList.add('active');
            document.getElementById(tab.dataset.target).classList.remove('hidden');
        });
    });
}
