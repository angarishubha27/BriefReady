
async function analyseRequest() {

    const input = document.getElementById("projectRequest");
    const error = document.getElementById("errorMessage");
    const button = document.getElementById("analyzeBtn");

    const requestText = input.value.trim();

    error.textContent = "";

    if (!requestText) {
        error.textContent = "Please enter a project request.";
        return;
    }

    button.disabled = true;
    button.textContent = "Analysing...";

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                request: requestText
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Analysis failed.");
        }

        showList("confirmedList", data.confirmed);
        showList("unclearList", data.unclear);

        showList(
            "missingList",
            data.missing.map(item => item.field)
        );

        showList("questionsList", data.questions);

        document.getElementById("briefOutput").value =
            data.brief;

        document.getElementById("results")
            .classList.remove("hidden");

        document.getElementById("results")
            .scrollIntoView({ behavior: "smooth" });

    } catch (error) {
        error.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Analyse Request →";
    }
}


function showList(elementId, items) {

    const list = document.getElementById(elementId);
    list.innerHTML = "";

    if (!items.length) {
        list.innerHTML = "<li>No items identified.</li>";
        return;
    }

    items.forEach(item => {
        const li = document.createElement("li");
        li.textContent = item;
        list.appendChild(li);
    });
}


async function copyBrief() {

    const brief = document.getElementById("briefOutput");

    try {
        await navigator.clipboard.writeText(brief.value);
        alert("Project brief copied successfully!");
    } catch (error) {
        brief.select();
        document.execCommand("copy");
        alert("Project brief copied!");
    }
}
