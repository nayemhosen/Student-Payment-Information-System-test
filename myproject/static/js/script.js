// Allow search on Enter key
document.getElementById('rollInput').addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        searchStudent();
    }
});

async function searchStudent() {
    const roll = document.getElementById('rollInput').value.trim();

    if (!roll) {
        alert('Please enter a roll number');
        return;
    }

    // Hide previous results
    document.getElementById('resultCard').classList.add('hidden');
    document.getElementById('errorCard').classList.add('hidden');
    document.getElementById('loading').classList.remove('hidden');

    try {
        const response = await fetch(`/api/student/${roll}/`);
        const data = await response.json();

        document.getElementById('loading').classList.add('hidden');

        if (data.success) {
            // Show result
            document.getElementById('resultRoll').textContent = data.data.roll;
            document.getElementById('resultName').textContent = data.data.name;
            document.getElementById('resultDepartment').textContent = data.data.department;
            document.getElementById('resultSubject').textContent = data.data.subject;
            document.getElementById('resultAmount').textContent = '$' + data.data.amount;

            document.getElementById('resultCard').classList.remove('hidden');
        } else {
            // Show error
            document.getElementById('errorCard').classList.remove('hidden');
        }
    } catch (error) {
        document.getElementById('loading').classList.add('hidden');
        document.getElementById('errorCard').classList.remove('hidden');
        console.error('Error:', error);
    }
}