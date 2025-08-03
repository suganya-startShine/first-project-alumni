document.addEventListener('DOMContentLoaded', () => {
    const jobForm = document.querySelector('.job-portal form');
    if (jobForm) {
        jobForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const location = jobForm.querySelector('select[name="location"]').value;
            const salary = jobForm.querySelector('select[name="salary"]').value;

            try {
                const response = await fetch(`/jobs?location=${location}&salary=${salary}`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const data = await response.json();
                if (data.success) {
                    // Update DOM with job results
                    console.log(data.jobs);
                } else {
                    alert(data.message);
                }
            } catch (error) {
                alert('Failed to fetch jobs');
            }
        });
    }
});