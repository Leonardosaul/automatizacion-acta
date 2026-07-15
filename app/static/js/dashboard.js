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
        logoutButton.disabled = false;
    }
});

const syncButton = document.getElementById("sync-button");
const startDateInput = document.getElementById("start-date");
const endDateInput = document.getElementById("end-date");
const requestsTableBody = document.getElementById("requests-table-body");
const totalRequests = document.getElementById("total-requests");
const completeRequests = document.getElementById("complete-requests");
const incompleteRequests = document.getElementById("incomplete-requests");
const requestCount = document.getElementById("request-count");
const pendingRequestCount = document.getElementById("pending-request-count");
const generateDocumentsButton = document.getElementById("bulk-action-button");

syncButton.addEventListener("click", async () => {
    syncButton.disabled = true;

    try {
        const response = await fetch(
            "/api/dashboard/teamwork/tasklists",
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

    pendingRequestCount.textContent = incomplete;

    generateDocumentsButton.disabled = requests.length == 0;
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

// MODAL DE GENERACIÓN MASIVA
const bulkActionButton = document.getElementById("bulk-action-button");
const bulkModal = document.getElementById("bulk-modal");
const bulkCancelButton = document.getElementById("bulk-cancel-button");
const bulkProcessButton = document.getElementById("bulk-process-button");
const bulkTotal = document.getElementById("bulk-total");
const bulkReady = document.getElementById("bulk-ready");
const bulkPending = document.getElementById("bulk-pending");
const bulkModalLot = document.getElementById("bulk-modal-lot");

function openBulkModal() {
    if (!synchronizedRequests.length) {
        return;
    }

    const total = synchronizedRequests.length;

    const ready = synchronizedRequests.filter(
        request => request.status === 1
    ).length;

    const pending = synchronizedRequests.filter(
        request => request.status === 0
    ).length;


    bulkTotal.textContent = `${total} actas`;

    bulkReady.textContent = ready;

    bulkPending.textContent = pending;


    const selectedDate = new Date(`${startDateInput.value}T00:00:00`);

    const month = selectedDate
        .toLocaleDateString(
            "es-PE",
            {
                month: "long"
            }
        ).toUpperCase();

    const year = selectedDate.getFullYear();

    bulkModalLot.textContent = `Lote: ${month} ${year}`;


    bulkModal.classList.add("active");

    bulkModal.setAttribute(
        "aria-hidden",
        "false"
    );

    document.body.style.overflow = "hidden";
}


function closeBulkModal() {
    bulkModal.classList.remove("active");

    bulkModal.setAttribute(
        "aria-hidden",
        "true"
    );

    document.body.style.overflow = "";
}


bulkActionButton.addEventListener("click", openBulkModal);

bulkCancelButton.addEventListener("click", closeBulkModal);

bulkModal.addEventListener("click", event => {
    if (event.target === bulkModal) {
        closeBulkModal();
    }
});

document.addEventListener("keydown", event => {
    if (
        event.key === "Escape" &&
        bulkModal.classList.contains("active")
    ) {
        closeBulkModal();
    }
});

bulkProcessButton.addEventListener(
    "click",
    processDocuments
);

async function processDocuments(){

    bulkProcessButton.disabled = true;

    try{
        closeBulkModal();

        showProgressModal();

        await connectProgress(
            processCompleted
        );

        const response = await fetch(
            "/api/dashboard/documents",
            {
                method:"POST",
                headers:{
                    "Content-Type":"application/json"
                },
                body:JSON.stringify(
                    synchronizedRequests
                )
            }
        );

        const data = await response.json();

        if(!response.ok){

            console.error(data);

            disconnectProgress();

            return;

        }

    }
    catch(error){

        console.error(error);

        disconnectProgress();

    }
    finally{

        bulkProcessButton.disabled = false;

    }
}

function processCompleted(data){
    hideProgressModal();
    showSuccessModal(data);
}

function showProgressModal(){
    document
        .getElementById("progress-modal")
        .classList.add("show");
}

function hideProgressModal(){
    document
        .getElementById("progress-modal")
        .classList.remove("show");
}

function showSuccessModal(){
    document
        .getElementById("success-modal")
        .classList.add("show");
}

const successCloseButton = document.getElementById("success-close-button");

successCloseButton.addEventListener(
    "click",
    closeSuccessModal
);

function closeSuccessModal(){
    hideSuccessModal();

    hideProgressModal();

    document.getElementById(
        "progress-percent"
    ).textContent = "0%";

    document.getElementById(
        "progress-bar"
    ).style.width = "0%";

    document.getElementById(
        "progress-console"
    ).innerHTML = "";
}

function hideSuccessModal(){
    document
        .getElementById("success-modal")
        .classList.remove("show");
}