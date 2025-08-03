document.addEventListener('DOMContentLoaded', () => {
    const alumniForm = document.querySelector('.alumni-network form');
    if (alumniForm) {
        alumniForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const batch = alumniForm.querySelector('select[name="batch"]').value;
            const industry = alumniForm.querySelector('select[name="industry"]').value;

            try {
                const response = await fetch(`/alumni?batch=${batch}&industry=${industry}`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const data = await response.json();
                if (data.success) {
                    // Update DOM with alumni results
                    console.log(data.alumni);
                } else {
                    alert(data.message);
                }
            } catch (error) {
                alert('Failed to fetch alumni');
            }
        });
    }
});