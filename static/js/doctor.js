const socket = io();
socket.on('emergency_update', function(data) {
    const emergenciesDiv = document.getElementById('emergencies');
    emergenciesDiv.innerHTML += `<div>
        <b>Patient ID:</b> ${data.patient_id}<br>
        <b>Predictions:</b> ${JSON.stringify(data.predictions)}
    </div>`;
});
