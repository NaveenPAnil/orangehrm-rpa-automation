
const form = document.getElementById("automation-form");
const button = document.getElementById("run-button");
const buttonText = document.getElementById("button-text");
const spinner = document.getElementById("spinner");
const runningMessage = document.getElementById("running-message");
const statusBadge = document.getElementById("run-status");
const statusMessage = document.getElementById("status-message");

form.addEventListener("submit", (event) => {
    if (button.disabled) {
        event.preventDefault();
        return;
    }

    button.disabled = true;
    buttonText.textContent = "Running Automation...";
    spinner.hidden = false;
    runningMessage.hidden = false;

    statusBadge.className = "badge running";
    statusBadge.textContent = "Running";

    statusMessage.textContent =
        "Automation is in progress. Results will appear when completed.";
});

window.addEventListener("pageshow", (event) => {
    if (event.persisted) {
        window.location.replace("/");
    }
});
