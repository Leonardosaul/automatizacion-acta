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

        console.log(data);

    } catch (error) {
        console.error(
            "Error al sincronizar Teamwork",
            error
        );

    } finally {
        syncButton.disabled = false;
    }
});