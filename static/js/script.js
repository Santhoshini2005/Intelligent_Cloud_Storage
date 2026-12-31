/* Login Page - User / Admin Box Click */
function showForm(role) {

    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('role').value = role;

    if (role == 'admin') {
        document.getElementById('formTitle').innerText = '🛡️ Admin Login';
    } else {
        document.getElementById('formTitle').innerText = '👤 User Login';
    }
}

/* Delete Button - Ask for Confirmation */
function confirmDelete() {
    return confirm('Are you sure you want to delete this file?');
}

/* Upload Page - Show File Name */
function showFileName(input) {

    if (input.files.length > 0) {
        document.getElementById('fileName').innerText =
            '📄 ' + input.files[0].name;
    }
}

/* Files Page - Search Filter */
function searchFile() {

    let value = document.getElementById('search').value.toLowerCase();
    let rows = document.querySelectorAll('#fileTable tr');

    rows.forEach((row, index) => {

        if (index == 0) return;

        if (row.innerText.toLowerCase().includes(value)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

/* Chart - White Text */
let white = {
    plugins: {
        legend: { labels: { color: 'white' } }
    },
    scales: {
        x: { ticks: { color: 'white' } },
        y: { ticks: { color: 'white' } }
    }
};

/* Comparison Page - Bar Chart */
function drawComparisonChart(aws, gcp) {

    new Chart(document.getElementById('chart'), {
        type: 'bar',
        data: {
            labels: ['Localhost', 'AWS S3', 'Google Cloud'],
            datasets: [{
                label: 'Cost ₹/Month',
                data: [0, aws, gcp],
                backgroundColor: ['#22c55e', '#f97316', '#3b82f6']
            }]
        },
        options: white
    });
}

/* Comparison Page - Line Chart */
function drawLineChart(aws, gcp) {

    let months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

    let awsData = [];
    let gcpData = [];
    let localData = [];

    for (let i = 1; i <= 12; i++) {
        awsData.push(aws * i);
        gcpData.push(gcp * i);
        localData.push(0);
    }

    new Chart(document.getElementById('lineChart'), {
        type: 'line',
        data: {
            labels: months,
            datasets: [
                {
                    label: 'Localhost',
                    data: localData,
                    borderColor: '#22c55e',
                    backgroundColor: '#22c55e'
                },
                {
                    label: 'AWS S3',
                    data: awsData,
                    borderColor: '#f97316',
                    backgroundColor: '#f97316'
                },
                {
                    label: 'Google Cloud',
                    data: gcpData,
                    borderColor: '#3b82f6',
                    backgroundColor: '#3b82f6'
                }
            ]
        },
        options: white
    });
}

/* Storage Page - Hot Warm Cold Chart */
function drawTierChart(hot, warm, cold) {

    new Chart(document.getElementById('tierChart'), {
        type: 'doughnut',
        data: {
            labels: ['Hot', 'Warm', 'Cold'],
            datasets: [{
                data: [hot, warm, cold],
                backgroundColor: ['#dc2626', '#ea580c', '#2563eb']
            }]
        },
        options: {
            plugins: {
                legend: { labels: { color: 'white' } }
            }
        }
    });
}
function showPanel(id) {
    document.getElementById('files').classList.add('hidden');
    document.getElementById('users').classList.add('hidden');
    document.getElementById(id).classList.remove('hidden');

}