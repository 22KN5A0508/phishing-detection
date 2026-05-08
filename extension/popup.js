document.addEventListener("DOMContentLoaded", function () {
    let checkButton = document.getElementById("checkButton");  
    let urlInput = document.getElementById("urlInput");

    if (checkButton) {
        checkButton.addEventListener("click", checkURL);
    }
});

function checkURL() {
    let urlInput = document.getElementById("urlInput").value.trim();
    let resultDiv = document.getElementById("result");
    let featureListDiv = document.getElementById("featureList");
    featureListDiv.innerHTML = ""; // Clear previous features

    if (!urlInput) {
        resultDiv.innerHTML = "❌ Please enter a valid URL.";
        resultDiv.className = "result";
        return;
    }

    fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ url: urlInput })
    })
    .then(response => {
        if (!response.ok) throw new Error("Server Error");
        return response.json();
    })
    .then(data => {
        resultDiv.style.display = "block";
        if (data.prediction === "Legitimate") {
            resultDiv.innerHTML = "✔ Safe URL";
            resultDiv.className = "result safe";
        } else {
            resultDiv.innerHTML = "❌ Phishing URL!";
            resultDiv.className = "result phishing";
        }
        
        // Display extracted features with color coding
        let features = data.features;
        if (features && Object.keys(features).length > 0) {
            for (let feature in features) {
                let value = features[feature];
                let colorClass = value > 0.7 ? 'high-risk' : value > 0.4 ? 'medium-risk' : 'low-risk';
                let featureItem = `<p class="feature ${colorClass}">${feature}: ${value}</p>`;
                featureListDiv.innerHTML += featureItem;
            }
        } else {
            featureListDiv.innerHTML = "<p>No features extracted.</p>";
        }
    })
    .catch(error => {
        console.error("Fetch error:", error);
        resultDiv.innerHTML = "⚠ Error: Server not reachable.";
        resultDiv.className = "result error";
    });
}
