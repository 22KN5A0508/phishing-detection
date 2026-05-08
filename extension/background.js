chrome.runtime.onInstalled.addListener(() => {
    console.log("URL Legitimacy Checker Extension Installed.");
});

chrome.runtime.onStartup.addListener(() => {
    console.log("Service Worker Active");
});

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    if (changeInfo.status === "complete" && tab.url) {
        checkURL(tab.url, tabId);
    }
});

function checkURL(url, tabId) {
    fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ url: url })
    })
    .then(response => {
        if (!response.ok) throw new Error("Server Error");
        return response.json();
    })
    .then(data => {
        if (data.prediction === "Phishing") {
            chrome.notifications.create({
                type: "basic",
                iconUrl: "icons/icon128.png",
                title: "Warning!",
                message: "The site you are visiting may be a phishing website. Be cautious!"
            });
        }
    })
    .catch(error => {
        console.error("Fetch error:", error);
    });
}
