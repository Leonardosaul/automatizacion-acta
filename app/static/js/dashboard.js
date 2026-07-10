let synchronizedRequests = [];

// LOGOUT
const logoutButton = document.getElementById("logout-button");

logoutButton.addEventListener("click", async () => {
    logoutButton.disabled = true;

    try {
        const response = await fetch(
            "/api/auth/logout",
            {
                method: "POST"
            }
        );

        if (!response.ok) {
            throw new Error(
                "No se pudo cerrar la sesión"
            );
        }

        window.location.href = "/";

    } catch (error) {
        console.error(error);

        logoutButton.disabled = false;
    }
});

// SINCRONIZACION DE PEDIDOS
const syncButton = document.getElementById("sync-button");
const startDateInput = document.getElementById("start-date");
const endDateInput = document.getElementById("end-date");
const requestsTableBody = document.getElementById("requests-table-body");
const totalRequests = document.getElementById("total-requests");
const completeRequests = document.getElementById("complete-requests");
const incompleteRequests = document.getElementById("incomplete-requests");
const requestCount = document.getElementById("request-count");


syncButton.addEventListener("click", async () => {
    syncButton.disabled = true;

    try {
        const response = await fetch(
            "/api/teamwork/tasklists",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    start_date: startDateInput.value,
                    end_date: endDateInput.value
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            console.error(data);

            return;
        }

        synchronizedRequests = data;

        renderDashboard(synchronizedRequests);

    } catch (error) {
        console.error(
            "Error al sincronizar Teamwork",
            error
        );

    } finally {
        syncButton.disabled = false;
    }
});

function renderDashboard(requests) {
    renderSummary(requests);
    renderTable(requests);
}


function renderSummary(requests) {
    const groups = new Map();

    requests.forEach(request => {
        if (!groups.has(request.group_id)) {
            groups.set(request.group_id, []);
        }

        groups.get(request.group_id).push(request);
    });


    const total = groups.size;

    let complete = 0;
    let incomplete = 0;


    groups.forEach(groupRequests => {
        const isComplete = groupRequests.every(
            request => request.status == 1
        );

        if (isComplete) {
            complete++;

            return;
        }

        incomplete++;
    });


    totalRequests.textContent = total;

    completeRequests.textContent = complete;

    incompleteRequests.textContent = incomplete;

    requestCount.textContent =`${requests.length} registros`;
}


function renderTable(requests) {
    requestsTableBody.innerHTML = "";

    if (requests.length == 0) {
        requestsTableBody.innerHTML = `
            <tr>
                <td
                    colspan="7"
                    class="empty-table"
                >
                    No se encontraron solicitudes
                </td>
            </tr>
        `;

        return;
    }


    requests.forEach(request => {
        const row = document.createElement("tr");

        row.innerHTML = `
            <td>
                <span class="request-number">
                    ${formatNumber(request.number)}
                </span>
            </td>

            <td>
                <span class="customer-name">
                    ${escapeHtml(request.customer)}
                </span>
            </td>

            <td>
                ${escapeHtml(request.event)}
            </td>

            <td>
                ${escapeHtml(request.equipment)}
            </td>

            <td>
                ${escapeHtml(request.equipment_code)}
            </td>

            <td>
                ${renderStatus(request)}
            </td>

            <td>
                ${renderAction(request)}
            </td>
        `;

        requestsTableBody.appendChild(row);
    });
}


function renderStatus(request) {
    if (request.status == 1) {
        return `
            <span class="status-badge status-complete">
                <i class="mdi mdi-check-circle-outline"></i>

                LISTO
            </span>
        `;
    }

    return `
        <span class="status-badge status-incomplete">
            <i class="mdi mdi-alert-outline"></i>

            INCOMPLETO
        </span>
    `;
}


function renderAction(request) {
    if (request.status == 1) {
        return `
            <span class="action-complete">
                <i class="mdi mdi-check-circle-outline"></i>

                Completo
            </span>
        `;
    }

    return `
        <button
            type="button"
            class="btn-patch"
            data-group-id="${request.group_id}"
            data-number="${request.number}"
        >
            <i class="mdi mdi-pencil-outline"></i>

            Editar
        </button>
    `;
}


function formatNumber(number) {
    return String(number).padStart(2, "0");
}


function escapeHtml(value) {
    if (value == null || value == undefined || value == "") {
        return "-";
    }

    const div = document.createElement("div");
    div.textContent = value;

    return div.innerHTML;
}

const patchPanel = document.getElementById("patch-panel");
const closePatchPanelButton = document.getElementById("close-patch-panel");
const patchForm = document.getElementById("patch-form");
const patchNumberInput = document.getElementById("patch-number");
const patchCustomerInput = document.getElementById("patch-customer");
const patchEventInput = document.getElementById("patch-event");
const patchEquipmentInput = document.getElementById("patch-equipment");
const patchEquipmentCodeInput = document.getElementById("patch-equipment-code");
const patchCustomerTitle = document.getElementById("patch-customer-title");

requestsTableBody.addEventListener("click", event => {
    const patchButton = event.target.closest(
        ".btn-patch"
    );

    if (!patchButton) {
        return;
    }

    const number = Number(
        patchButton.dataset.number
    );

    openPatchPanel(number);
});

function openPatchPanel(number) {
    const request = synchronizedRequests.find(
        request => request.number == number);

    if (!request) {
        return;
    }

    patchNumberInput.value = request.number;

    patchCustomerInput.value = request.customer ?? "";

    patchEventInput.value = request.event ?? "";

    patchEquipmentInput.value = request.equipment ?? "";

    patchEquipmentCodeInput.value = request.equipment_code ?? "";

    patchCustomerTitle.textContent = request.customer ?? "SOLICITUD";

    patchPanel.classList.add("active");
}

closePatchPanelButton.addEventListener("click", () => {
    closePatchPanel();
});

function closePatchPanel() {
    patchPanel.classList.remove("active");

    patchForm.reset();

    patchNumberInput.value = "";
}

patchForm.addEventListener("submit", event => {
    event.preventDefault();

    const number = Number(patchNumberInput.value);

    const request = synchronizedRequests.find(request => request.number == number);

    if (!request) {
        return;
    }

    request.customer = normalizeInputValue(patchCustomerInput.value);

    request.event = normalizeInputValue(patchEventInput.value);

    request.equipment = normalizeInputValue(patchEquipmentInput.value);

    request.equipment_code = normalizeInputValue(patchEquipmentCodeInput.value);

    updateRequestStatus(request);

    renderDashboard(synchronizedRequests);

    closePatchPanel();
});

function normalizeInputValue(value) {
    const normalizedValue = value.trim();

    if (normalizedValue == "") {
        return null;
    }

    return normalizedValue;
}


function updateRequestStatus(request) {
    const isComplete =
        request.customer &&
        request.event &&
        request.equipment &&
        request.equipment_code;

    if (isComplete) {
        request.status_name = "Completo";
        request.status = 1;

        return;
    }

    request.status_name = "Incompleto";
    request.status = 0;
}