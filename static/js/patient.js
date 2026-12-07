const socket = io();

function showPredictions(predictions, confidence) {
    if (!predictions || !predictions.conditions || predictions.conditions.length === 0) {
        document.getElementById('predictions').innerHTML = '';
        return;
    }

    let html = `<div class="prediction-results">
            <h3>🏥 AI Health Analysis</h3>
            <h4>Predicted Conditions:</h4>
            <ul>`;

    predictions.conditions.forEach((condition, i) => {
        const conf = predictions.confidences && predictions.confidences[i]
            ? Math.round(predictions.confidences[i] * 100)
            : 90;
        html += `<li>${condition} (Confidence: ${conf}%)</li>`;
    });

    html += `</ul>`;

    if (predictions.recommendations && predictions.recommendations.length > 0) {
        html += `<h4>Medical Recommendations:</h4><ul>`;
        predictions.recommendations.forEach(rec => html += `<li>${rec}</li>`);
        html += `</ul>`;
    }

    html += `</div>`;
    document.getElementById('predictions').innerHTML = html;
}




socket.on('emergency_update', (data) => {
    document.getElementById('predictions').innerHTML =
        `Predictions: ${data.predictions.join(', ')}`;
});
